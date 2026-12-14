# 03. CMake、文件系统与对象持久化

执行 `gitlet add hello.txt` 后，程序就退出了。下一次执行 `gitlet status` 时，连 `main` 都要重新运行。它从哪里知道你刚才暂存了什么？

Lab 1 的比赛结束后，下次启动可以重新创建角色。Gitlet 却必须把暂存的版本留给下一次运行。把数据保存下来，让以后的进程还能读到，这叫**持久化**。在这个项目里，我们把数据存在当前目录的 `.gitlet/` 中。

## 1. 命令行参数与错误处理约定

试着数一数，这条命令会给 `main(int argc, char* argv[])` 传几个参数？

```console
$ ./gitlet commit "Fix parser bug"
```

Bash 会把引号内的提交信息当作一个参数。连同程序名和命令名，一共是三个。

```text
argc    = 3
argv[0] = "./gitlet"
argv[1] = "commit"
argv[2] = "Fix parser bug"
```

[main.cpp](../proj-gitlet/src/main.cpp) 把 `argv[1]` 转成 `std::string` 再比较命令名。直接用 `==` 比较两个 `char*` 比较的是地址。

命令成功时，把输出写入 `std::cout`，返回 `0`。如果用户要添加的文件不存在，就让 `main` 里的异常处理代码向 `std::cerr` 说明原因并返回 `1`。测试会检查错误信息和退出码，程序崩溃不算正常报错。

在 `Repository` 中发现错误时，可以包含 `<stdexcept>`，抛出 `std::runtime_error("File does not exist.")`。异常传到 `main` 的 `catch` 之前，沿途退出作用域的局部对象会正常析构。直接调用 `std::exit` 会跳过这些局部对象的析构。

```cpp
try {
    // 分发并执行命令
} catch (const std::exception& e) {
    std::cerr << e.what() << "\n";
    return 1;
}
```

这段异常处理已经写在 `main.cpp` 里了。抛出异常能停止后续操作，但撤销不了已经写入的文件。所以在覆盖文件之前，要先做完所有必要的检查。

## 2. 加了一个源文件，为什么还报错

假设你在 `Commit.hpp` 中声明了一个方法，又在 `Commit.cpp` 中写了实现。如果构建时仍然报 `undefined reference to ...`，先分清报错发生在哪一步。

1. **编译**把每个 `.cpp` 分别翻译成目标文件（`.o` 或 `.obj`）。缺少头文件、语法错误通常在这里报出来。
2. **链接**把目标文件和公共工具库 `course_utils` 组合成可执行程序。如果声明能找到，但实现没有参与构建，链接器就找不到被调用的方法。

打开 `proj-gitlet/CMakeLists.txt`：

```cmake
add_executable(gitlet
    src/main.cpp
    src/Repository.cpp
)

target_include_directories(gitlet PRIVATE
    ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_link_libraries(gitlet PRIVATE
    course_utils
)

target_compile_features(gitlet PRIVATE cxx_std_17)
```

如果后面你决定把 `Commit`、`StagingArea` 等类拆成 `src/Commit.cpp` 等独立源文件，只要把新文件名加进 `add_executable(gitlet ...)` 列表里，重新构建即可。

Lab 1 的测试可以在一个进程里连续调用多个方法。Gitlet 的 Python 测试则会等 `init` 进程退出后，再启动一个新进程执行 `log`。把提交存在全局变量或 `static` 变量里过不了这项测试。

## 3. `.gitlet/` 应该建在哪里

假设可执行文件在 `/home/student/bin/gitlet`，你却在 `/tmp/myrepo` 运行它。`init` 应当创建 `/tmp/myrepo/.gitlet/`。程序启动时的工作目录取决于你在哪儿运行命令，和程序本身放在哪儿无关。

C++17 标准库 `<filesystem>`（常简写为 `namespace fs = std::filesystem;`）能自动处理 Linux 的 `/` 与 Windows 的 `\`。拼接路径直接用 `fs::path` 重载的 `/` 运算符即可：

```cpp
namespace fs = std::filesystem;

fs::path cwd = fs::current_path();
fs::path gitletDir = cwd / ".gitlet";
fs::path headsDir = gitletDir / "refs" / "heads";
fs::create_directories(headsDir);   // 类似 mkdir -p，目录已存在时不报错
```

判断某个路径能不能当文件读取时，建议传入 `std::error_code` 调用 `fs::is_regular_file`（出错时把错误码填进 `ec` 而不抛异常，还能避免把同名子目录当文件打开）：

```cpp
std::error_code ec;
if (fs::is_regular_file(gitletDir / "HEAD", ec)) {
    // 确认是普通文件后再读取
}
```

课程在 `common/include/Utils.hpp` 里封装了一套零依赖的文件系统与哈希工具：

- `utils::readContents(path)`：以二进制模式把整个普通文件读成一个 `std::string`（否则抛出 `std::runtime_error`）。
- `utils::writeContents(path, content)`：以二进制模式覆盖写入文件（父目录不存在时会自动创建）。
- `utils::plainFilenamesIn(dir)`：返回 `dir` 下全部普通文件名（忽略子目录），按标准 ASCII 字典序升序排列。
- `utils::removeRegularFile(path)`：若 `path` 是普通文件则安全删除并返回 `true`，否则返回 `false`。
- `utils::sha1(data)`：计算原始字节串的 40 位小写十六进制 SHA-1 字符串。
- `utils::formatUtcTimestamp(ts)` / `utils::currentUtcTimestamp()`：生成统一格式的 UTC 时间字符串（如 `Thu Jan 01 00:00:00 1970 +0000`），避开各系统的时区差异。

---

## 4. 二进制 I/O、纯文本序列化与 SHA-1

### 为什么文件读写要开二进制模式

如果不带 `std::ios::binary` 打开文件流，Windows 运行库会在写出时把 `\n` 转成 `\r\n`、读入时再转回来，导致同一个文件在不同系统算出不同的内容哈希。`utils::readContents` 和 `utils::writeContents` 内部都已统一开启 `std::ios::binary`，而 `std::string` 本身记录了精确长度，可以完整保存含 `\0` 或 `\r\n` 的任意字节。直接复用它们即可。

### 纯文本序列化与反序列化

把含有 `std::string` 的对象直接用 `fwrite(&obj, sizeof(obj), 1, fp)` 写到磁盘，会有什么问题？字符串的一部分数据可能在对象外面。即使保存了指向那段内存的地址，下一个进程也不能靠这个地址找回文本。

我们需要约定一种格式，把各字段的值写成字节串，这一步叫**序列化**。下次运行时按同一格式读出各字段、还原对象，叫**反序列化**。项目要求提交和暂存记录用纯文本表示。文件本身的内容仍按原始字节保存。

![一个进程写入对象，另一个进程读回对象](images/persistence-lifecycle.svg)

先试一个有局限的格式。下面的笔记每行保存一个字段。`std::ostringstream` 负责写，`std::istringstream` 和 `std::getline` 负责逐行读。每行只在第一个等号处分开，这样正文中的其他等号和空格就能留下来。

```cpp
struct Note {
    std::string title;
    std::string body;

    std::string serialize() const {
        std::ostringstream oss;
        oss << "title=" << title << "\n"
            << "body=" << body << "\n";
        return oss.str();
    }

    static Note deserialize(const std::string& raw) {
        Note note;
        std::istringstream iss(raw);
        std::string line;
        while (std::getline(iss, line)) {
            if (!line.empty() && line.back() == '\r') {
                line.pop_back();   // 兼容 Windows 的 \r\n 行尾
            }
            auto pos = line.find('=');
            if (pos == std::string::npos) {
                continue;
            }
            std::string key = line.substr(0, pos);
            std::string val = line.substr(pos + 1);
            if (key == "title") {
                note.title = val;
            } else if (key == "body") {
                note.body = val;
            }
        }
        return note;
    }
};
```

让 `title` 等于 `"day 1"`，`body` 等于 `"a=b\nnext line"`。猜猜 `Note::deserialize(n.serialize())` 会读回什么，再看看实际写出的三行。

```text
title=day 1
body=a=b
next line
```

第二行保住了正文里的等号。第三行却没有等号，读到它时程序会执行 `continue`。于是正文只剩 `a=b`。

可以在正文之前记录它的字节数，也可以约定从 `body=` 之后一直读到文件末尾。用后一种方法时，写完 `body` 就停，不要再追加示例里的 `"\n"`。如果正文自己带了末尾换行，就原样保留。试着分别保存 `"a=b\nnext line"` 和 `"a=b\nnext line\n"`，看能不能区分这两份笔记。Gitlet 的提交信息也有这个问题。

### SHA-1 内容指纹

`utils::sha1(data)` 会为任意长度的数据生成一个固定的 40 位小写十六进制指纹：

```text
utils::sha1("hello") -> "aaf4c61ddcc5e8a2dabede0f3b482cd9aea9434d"
utils::sha1("hellp") -> "d4baaad7a68a379b1e133e0fea0603051b0124ca"
```

相同的字节在不同机器上会算出同一个哈希。这里两个单词只差最后一个字母，结果已经大不相同。Gitlet 用这种哈希给文件内容和提交编号。

## 5. 运行 `init` 后，检查磁盘上多了什么

写完 `init` 再来做这个练习。先对照你的设计，列出 `.gitlet/` 里应该出现的文件。下面假定你用 `HEAD` 文件记录当前分支，如果设计中用了其他名字，请相应调整最后一行。

> ⚠️ **请只在新建的空目录里调试。** Gitlet 会在当前目录中写入、覆盖或删除文件。以下命令在课程根目录整段运行，打印的目录可用于后续排查。括号内命令出错即停止，退出后回到原目录。

```bash
(
  set -e
  cmake -S . -B build/gitlet -DCOURSE_LAB=gitlet
  cmake --build build/gitlet --target gitlet
  bin="$PWD/build/gitlet/proj-gitlet/gitlet"
  demo=$(mktemp -d)
  cd "$demo"
  pwd
  "$bin" init
  ls -la .gitlet
  cat .gitlet/HEAD
)
```

Windows 上生成的程序名为 `gitlet.exe`，在 `MSYS2 UCRT64` 里可以省略 `.exe`。沿着 `HEAD` 找到 `master`，再沿着分支记录找到初始提交。下一条命令 `log` 也得走完这条路径。如果哪一步读不到数据，就对照上一步写出的文件名和内容检查。

接下来读[第 04 讲](04-gitlet-architecture.md)，设计你的仓库。
