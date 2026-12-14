# 03. CMake、文件系统与对象持久化

从这一讲开始，我们准备动手实现课程的综合项目——C++ 版 `gitlet`。

在 Lab 1 里，程序只在运行期间拥有记忆：一旦 `main()` 返回，内存里创建过的战士、哥布林和背包全部销毁，下一次运行重新从零开始。而像 `git` 这样的真实命令并非如此——你在终端里敲下 `git add hello.txt` 后进程立刻退出，哪怕过一年再敲 `git status`，它依然清楚记得之前暂存过什么。

这种跨越进程生死的记忆能力，叫持久化（Persistence）。C++ 的局部变量、堆对象和 `static` 变量在进程结束时都会被操作系统回收，让程序在多次运行之间记住状态的唯一办法，就是把数据保存到磁盘文件系统里。

---

## 1. 命令行参数与错误处理约定

`gitlet` 是一个标准的命令行程序。每次你在终端执行一条命令：

```console
$ ./gitlet commit "Fix parser bug"
```

操作系统和 Shell 会把按空格切好的参数放进 `main(int argc, char* argv[])`（带双引号的字符串会作为一整块保留）：

```text
argc    = 3
argv[0] = "./gitlet"
argv[1] = "commit"
argv[2] = "Fix parser bug"
```

比较命令名时先把 `argv[1]` 转成 `std::string` 再用 `==`，不要拿两个 `char*` 直接比较。

为了和第 1 讲学习的 UNIX 习惯保持一致，`gitlet` 采用清晰的“双流与退出码”约定：

- 正常执行与常规提示输出到标准输出 `std::cout`（`stdout`），并以 `return 0;` 结束。
- 遇到非法参数或运行错误（例如在未初始化目录执行命令、指定文件不存在等），将可读错误提示输出到标准错误流 `std::cerr`（`stderr`），并以**非零退出码**（如 `return 1;`）结束。

在深层业务函数里发现错误时，不要直接调用 `std::exit(...)`——`std::exit` 会直接终止进程并跳过局部变量的析构函数（破坏 RAII）。在 C++ 里遇到无法继续的错误，只需包含 `<stdexcept>` 并写一句 `throw std::runtime_error("...");`：它会立即中断当前函数，沿调用链一路回退（沿途局部对象依然正常析构），直到被最外层 `main.cpp` 里的 `try / catch` 接住，通过 `e.what()` 取出错误提示打印到 `std::cerr` 并返回 `1`：

```cpp
try {
    // 分发并执行命令
} catch (const std::exception& e) {
    std::cerr << e.what() << "\n";
    return 1;
}
```

这套框架已经在 [proj-gitlet/src/main.cpp](../proj-gitlet/src/main.cpp) 里搭好了，你在 `Repository` 里遇到错误只需直接 `throw std::runtime_error("...");`。

---

## 2. 编译、链接、CMake 与命令行集成测试

当项目拆成多份 `.cpp` 并依赖公共工具库 `common` 时，从源码到可执行文件分成两步：

1. 编译（Compile）：编译器把每个 `.cpp` 独立翻译成目标文件（`.o` 或 `.obj`）。头文件找不到或语法错误在这一步暴露。
2. 链接（Link）：链接器把各个 `.o` 文件和静态库 `libcourse_utils.a`（提前编译打包好的公共工具代码）拼在一起，把跨文件调用连上真正的地址。如果头文件声明了函数却忘了在 `.cpp` 实现，或者新建了 `.cpp` 忘了加进构建列表，就会报 `undefined reference to ...`。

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

另外从 Gitlet 开始，测试方式从 Lab 1 的进程内 C++ 单元测试换成了 Python 黑盒集成测试（Integration Test）：脚本会先后启动多个独立的 `./gitlet` 进程（比如进程 1 运行 `init`，等它彻底退出后，进程 2 再运行 `log`），以此真实验证状态是否可靠写到了硬盘并能跨进程恢复。

---

## 3. 当前工作目录与 `std::filesystem`

写文件操作程序时，首先分清当前工作目录（Current Working Directory，简称 CWD）：它是**启动程序时终端所在的目录**，而不是可执行文件 `gitlet` 所在的目录。就像真实的 `git` 一样，你在 `/tmp/myrepo` 敲 `gitlet init`，`.gitlet/` 就应该建在 `std::filesystem::current_path()`（`/tmp/myrepo/.gitlet/`）里，绝不能写死个人电脑路径。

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

C++ 对象的内存里往往包含指向堆缓冲区的指针（`std::string`、`std::vector`、`std::map`）。绝不能像普通 C 结构体那样直接 `fwrite(&obj, sizeof(obj), 1, fp)`——存到硬盘里的只会是一串失效的临时内存地址，下一个进程读回来会立刻崩溃。

![跨进程持久化：对象序列化落盘与新进程读回](images/persistence-lifecycle.svg)

在本课程里，直接把对象写成清晰的纯文本格式是最佳方案：不受跨平台内存布局影响，出 Bug 时还能直接在终端里 `cat` 看清磁盘内容。

下面用一个极简的两字段笔记结构体演示标准读写套路——写出用 `std::ostringstream`，读回用 `std::istringstream` 配合 `std::getline` 和 `find('=')`（不要用 `iss >>` 按空白分词，否则字段内容里的空格会被截断）：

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

**先预测，再验证。** 如果 `title` 是 `"day 1"`，`body` 是 `"a=b\nnext line"`，上面示例中的 `Note::deserialize(n.serialize())` 能原样得到两个字段吗？逐行看一下 `next line` 在哪里消失了。试着为正文记录长度，或者把它作为最后一个字段整体读回，再把这条经验用到 Gitlet 的提交信息里。

### SHA-1 内容指纹

`utils::sha1(data)` 会为任意长度的数据生成一个固定的 40 位小写十六进制指纹：

```text
utils::sha1("hello") -> "aaf4c61ddcc5e8a2dabede0f3b482cd9aea9434d"
utils::sha1("hellp") -> "d4baaad7a68a379b1e133e0fea0603051b0124ca"
```

只要原始字节有一丁点不同，指纹就会彻底改变；只要字节完全一致，任何机器上算出的指纹都一样。下一讲你会看到 Gitlet 如何用它实现文件去重与快照版本号。

---

## 5. 手工运行、排查磁盘状态与 GDB 崩溃定位

> 提示：本节的排查步骤供你在下一讲动手实现 Gitlet 后遇到测试失败或崩溃时回头查阅。当前骨架代码中的 `Repository.cpp` 仍为 `TODO` 占位，暂时无需运行这里的调试命令。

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

说明：Windows 下编译产物实际叫 `gitlet.exe`，在 `MSYS2 UCRT64` 里写成 `.../gitlet` 或 `.../gitlet.exe` 均可运行。亲眼核对落盘后的纯文本内容，往往十几秒就能定位出是路径写错了、字段漏写了还是状态没有保存。

如果程序直接闪退报 `Segmentation fault`（段错误，多半是访问了空指针或越界内存），光靠打印日志很难定位具体死在哪一行。这时可以先**切回 `test-lab` 仓库根目录**，以带调试信息的 Debug 模式重新编译（确保装有 `gdb`：Linux 可 `sudo apt install gdb`，Windows `MSYS2 UCRT64` 可 `pacman -S --needed mingw-w64-ucrt-x86_64-gdb`），再切到测试目录用 GDB 抓崩溃调用栈：

```console
$ cmake -S . -B build/gitlet -DCOURSE_LAB=gitlet -DCMAKE_BUILD_TYPE=Debug
$ cmake --build build/gitlet --target gitlet
$ bin="$PWD/build/gitlet/proj-gitlet/gitlet"   # Windows 下可写为 gitlet.exe
$ (cd "替换为上面打印的临时目录" && gdb "$bin")
(gdb) run log
Program received signal SIGSEGV, Segmentation fault.
...
(gdb) bt
#0  gitlet::Repository::log () at .../Repository.cpp:42
#1  main (argc=2, argv=...) at .../main.cpp:35
(gdb) quit
```

只需要记住最关键的三步：`run <命令参数>` 让程序复现崩溃，`bt` 打印函数调用栈（一眼看出死在哪个文件第几行），`print <变量名>` 查看当前变量值，排查完输入 `quit` 退出。

接下来请阅读 [04. Gitlet 架构设计指南](04-gitlet-architecture.md)，正式规划并动手实现 Gitlet。
