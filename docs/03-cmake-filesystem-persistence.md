# 03. 程序退出以后

在第 01 讲里，我们做过一次有点奇怪的提交。写好 `a.txt`，执行 `git add a.txt`，接着把文件内容全部换掉。最后提交的却是第一版。

有个细节当时没提。等你动手写第二版的时候，运行 `add` 的那个进程早就退出了。等你运行 `commit`，磁盘上的 `a.txt` 也已经变成了第二版。第一版总得在别处留一份。

我们来写个小程序 `save`，只做 Git 在这里做的那一件事。下面是希望它能做到的效果。

> 这段只展示用法。`> a.txt` 会覆盖同名文件。到下文“亲自运行一次”时，我们会在新建的临时目录里试它。

```console
$ printf 'first version\n' > a.txt
$ ./save a.txt
$ printf 'second version\n' > a.txt
$ ./save
first version
```

给它一个文件名，就保存文件的内容。不给文件名，就打印上次保存的内容。先不用管提交、分支和时间戳。只要这个小程序能工作，我们就已经解决了 Gitlet 的一个问题。

## 第一次尝试

你也许会想，找个字符串存起来，下一次再把它打印出来。用课程提供的 [Utils.hpp](../common/include/Utils.hpp)，`main` 可以写得很短。

```cpp
int main(int argc, char* argv[]) {
    static std::string saved;
    if (argc == 2) {
        saved = utils::readContents(argv[1]);
    } else {
        std::cout << saved;
    }
}
```

运行 `./save a.txt` 时，`argc` 是 2。`argv[0]` 是程序名，`argv[1]` 是 `"a.txt"`。如果文件名里有空格，写成 `./save "my file.txt"`，`argc` 仍然是 2。第 01 讲里给文件名加引号的理由在这里也适用。

上面的程序能读到第一版。甚至在赋值的下一行加一句 `std::cout << saved;`，你也能看到它。可是接着运行 `./save`，屏幕上什么都没有。

`static` 确实能让一个局部变量在同一个进程的多次函数调用之间保留值。但这里 `main` 一共运行了两次，各自在自己的进程里。第二次得到的是一个刚刚初始化的空字符串。换成全局变量，结果也一样。

## 把保存的内容放到哪里

让第一个进程往磁盘写一个文件，第二个进程就有东西可读了。把数据留给以后的程序运行使用，叫作**持久化**。

我们把副本放在 `.notes/saved`。程序只需要记住这个约定，两次运行就能找到同一份数据。暂时假定参数正确，文件也都能打开。

```cpp
#include "Utils.hpp"
#include <filesystem>
#include <iostream>

int main(int argc, char* argv[]) {
    namespace fs = std::filesystem;
    fs::path copy = fs::current_path() / ".notes" / "saved";
    if (argc == 2) {
        utils::writeContents(copy, utils::readContents(argv[1]));
    } else {
        std::cout << utils::readContents(copy);
    }
}
```

`fs::path` 表示文件系统路径。在两个路径之间写 `/` 就能把它们接起来。`utils::writeContents` 会在需要时创建父目录，随后覆盖指定文件。你也可以用 `fs::create_directories` 自己建目录。

`fs::current_path()` 还有一个值得试验的地方。假设 `save` 放在一个目录里，我们却在另一个目录里运行它。副本会出现在哪里？

### 亲自运行一次

> ⚠️ **请从课程根目录整段运行。** 下面的例子只往新建的临时目录里写文件。括号里的命令出错就停止，结束后仍在原来的目录。如果你用 Clang，可以把 `g++` 换成 `clang++`。

```bash
(
  set -e
  demo=$(mktemp -d)
  echo "练习目录 $demo"
  g++ -std=c++17 -Icommon/include common/src/Utils.cpp -x c++ - -o "$demo/save" <<'CPP'
#include "Utils.hpp"
#include <filesystem>
#include <iostream>

int main(int argc, char* argv[]) {
    namespace fs = std::filesystem;
    fs::path copy = fs::current_path() / ".notes" / "saved";
    if (argc == 2) {
        utils::writeContents(copy, utils::readContents(argv[1]));
    } else {
        std::cout << utils::readContents(copy);
    }
}
CPP
  cd "$demo"
  mkdir work
  cd work
  printf 'first version\n' > a.txt
  ../save a.txt
  printf 'second version\n' > a.txt
  cat a.txt
  ../save
  ls -a
)
```

这段命令看起来长，主要是因为把源代码也放在了里面。Bash 会把两处 `CPP` 之间的文字交给编译器。`-Icommon/include` 告诉它到哪里找头文件，`common/src/Utils.cpp` 则提供了读写文件的实现。

先看 `cat` 和 `../save` 的输出。

```text
second version
first version
```

再看 `ls -a`。你应该能在 `work` 下找到 `.notes`，尽管可执行程序 `save` 放在它的上一级。两个进程都从 `work` 启动，`current_path()` 返回的都是 `work`。这就解释了为什么同一个 Git 能在你的电脑上管理许多仓库。在 Gitlet 里，`init` 也应该把 `.gitlet/` 建在运行命令的目录里。

**试一试。** 在上面 `../save a.txt` 的下一行再加一条 `printf 'third version\n' > .notes/saved`。别改其他地方。猜猜 `cat a.txt` 和 `../save` 这次各打印什么，再运行整段命令。这个实验能区分“重新打开了原文件”和“读了保存的副本”这两种解释。

## 给这份文件加一条说明

刚才的程序只保存正文。现在想连标题一起保存。比如标题是 `day 1`，正文是 `a=b`。两者都是字符串。

```cpp
struct Note {
    std::string title;
    std::string body;
};
```

能直接把 `sizeof(Note)` 个字节写到文件里吗？想想一篇只有一个字的笔记和一篇有一万个字的笔记。两者的 `sizeof(Note)` 完全相同。长字符串的内容可能存放在对象外面。把对象里的地址写下来，下一个进程也不能用它找回正文。

我们得约定一种写法，让另一个进程看着文件就能把两个字段分开。例如每个字段占一行。

```text
title=day 1
body=a=b
```

把对象的各个字段写成约定好的字节串叫**序列化**。反过来，读出这些字节，重新构造对象，叫**反序列化**。

下面是一个能处理刚才那份笔记的版本。用到了 `<string>` 和 `<sstream>`。读的时候请特别注意，遇到第二个等号时会发生什么。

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

和第 02 讲中拼接角色描述一样，`std::ostringstream` 让我们可以分几次写入，最后取出一个字符串。`std::istringstream` 刚好反过来，给它一个字符串，就能用 `std::getline` 一行行读出来。

程序找到每行的**第一个**等号，`substr(0, pos)` 取出左边的名字，`substr(pos + 1)` 一直取到行尾。所以 `body=a=b` 里的第二个等号会保留下来。找不到等号时 `find` 返回 `std::string::npos`，代码会跳过那一行。

### 一个能通过的测试，和一个过不了的测试

下面两条断言中，第一条能通过。先试着判断第二条为什么会失败。

```cpp
Note n{"day 1", "a=b\nnext line"};
Note copy = Note::deserialize(n.serialize());
assert(copy.title == n.title);
assert(copy.body == n.body);
```

`assert` 来自 `<cassert>`。可以暂时不看代码，直接把 `n.serialize()` 的结果写在纸上。

```text
title=day 1
body=a=b
next line
```

写入时没有少一个字。读到第二行时，程序已经把 `a=b` 当成了完整的正文。第三行连等号也没有，直接跳过了。

如果你打算删掉 `continue`，再考虑一份正文为 `"a=b\ntitle=day 2"` 的笔记。它的最后一行有等号。这一次，连标题也会读错。

问题出在格式上。我们一面用换行表示字段结束，一面又允许正文中出现换行。读到换行的那个进程无法知道当初是哪一种意思。

假定标题仍然只有一行，可以约定 `body=` 之后直到文件末尾都是正文。这样写完正文就得停手，原来序列化函数里最后追加的那个 `"\n"` 也得去掉。另一种办法是先记录正文的字节数，读回时只读那么多字节。

**检查你的格式。** 想想 `""`、`"a=b"`、`"a=b\n"` 三种正文。任选一种方案，分别写出它们在磁盘上的样子。给你写出的文件，另一个人不看原文，能分辨出哪一份末尾有换行吗？

接下来你会给提交设计格式。提交信息可以有多行，追踪的文件名里还可能有空格。每设计好一种写法，都可以用同一个办法检查它。

![一次提交怎样由一个进程写出，再由另一个进程读回](images/persistence-lifecycle.svg)

## 保存第二个版本

回想一下刚才的练习。`cat a.txt` 打印了第二版，`../save` 打印了第一版。假如在退出练习目录之前再执行一次 `../save a.txt`，以后还能找回第一版吗？

两次保存写的都是 `.notes/saved`。第二版一写进去，第一版就没了。要同时保留两个版本，得给两份内容分别取名字。

用 `a.txt.1`、`a.txt.2` 也行，直到你又把内容改回了第一版。要是想知道这个版本以前是否保存过，难道得把旧文件一个个打开来比？

Gitlet 用文件内容计算一个名字。`utils::sha1` 接受一个字节串，返回 40 个小写十六进制字符。例如

```text
utils::sha1("hello") -> "aaf4c61ddcc5e8a2dabede0f3b482cd9aea9434d"
utils::sha1("hellp") -> "d4baaad7a68a379b1e133e0fea0603051b0124ca"
```

只要内容还是 `hello`，计算出来的名字就和第一行相同。以后在别的目录里碰到同样的五个字节，也会得到这个名字。Gitlet 就用这个哈希作为文件内容的 ID。

有个小细节值得留意。`echo hello > a.txt` 写入的通常是**六个**字节。最后的换行也参与计算。不必写文件，直接在 Bash 里分别运行 `echo hello | wc -c` 和 `printf 'hello' | wc -c`。`wc -c` 数的是从管道里读到的字节数，只有后者是 5。

这也是课程的读写函数都用 `std::ios::binary` 的原因。Windows 的文本模式可能在 `\n` 和 `\r\n` 之间转换。对 Gitlet 来说，用户写进文件的每一个字节都应该能原样取回。`std::string` 自己记录长度，也能保存中间含有 `\0` 的内容。

## 从 `save` 到 `gitlet commit`

打开 [Gitlet 的 main.cpp](../proj-gitlet/src/main.cpp)，看看它怎么处理下面的命令。

```console
$ ./gitlet commit "Fix parser bug"
```

这回 `argc` 是 3。`argv[1]` 是 `"commit"`，`argv[2]` 是完整的提交信息。程序先把 `argv[1]` 转成 `std::string` 再比较命令名。直接用 `==` 比较两个 `char*` 比较的是地址。

刚才的 `save` 对错误只字未提。第一次运行就要求它读回笔记，`utils::readContents` 会因为找不到文件而抛出异常。Gitlet 接到不合理的请求也得处理，例如用户要添加的文件根本不存在。

你可以在 `Repository` 里抛出 `std::runtime_error`（需要 `<stdexcept>`）。`main` 里已经有下面这段处理逻辑。

```cpp
try {
    // 调用对应的命令
} catch (const std::exception& e) {
    std::cerr << e.what() << "\n";
    return 1;
}
```

成功时把正常输出交给 `std::cout`，返回 0。出错时，`std::cerr` 把说明写到第 01 讲里的标准错误，返回 1。测试脚本会分开检查这两项。抛出异常时，沿途退出作用域的局部对象会正常析构，直接调用 `std::exit` 会跳过它们。两者都不能撤销已经写到磁盘上的内容。

### 为什么我写了 `Commit.cpp`，链接器还说找不到

刚才我们直接把 `Utils.cpp` 交给了编译器。在课程项目里，文件清单写在 [CMakeLists.txt](../proj-gitlet/CMakeLists.txt) 中。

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

先看 `add_executable`。这里列出的每一个 `.cpp` 都会单独编译成目标文件（`.o` 或 `.obj`）。`target_include_directories` 指定查找头文件的目录，`target_compile_features` 要求使用 C++17。

如果少了 `Commit.hpp`，编译器见不到声明，编译这一步就会出错。如果头文件在，方法也声明了，却没把新写的 `src/Commit.cpp` 加进上面的列表，就可能在下一步看到 `undefined reference to ...`。这一步叫**链接**，它要把所有调用和实际定义配起来。`target_link_libraries` 让链接器也能找到公共库 `course_utils` 里的定义。

### 写完 `init` 再试一次

先对照你的设计，列出 `.gitlet/` 里应该出现的文件。下面假定你用 `HEAD` 文件记录当前分支，如果设计中用了其他名字，请相应调整最后一行。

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

[第 04 讲](04-gitlet-architecture.md)会从 `save` 还没有解决的问题开始。文件内容已经有了自己的 ID。现在还缺一条记录，能告诉我们某次提交中的 `a.txt` 究竟该读哪一份。

## 常用的文件操作

[Utils.hpp](../common/include/Utils.hpp) 中的函数可以直接调用。

| 想做的事 | 函数 |
| --- | --- |
| 读、写原始字节 | `utils::readContents(path)` 和 `utils::writeContents(path, content)`。写入会覆盖同名文件 |
| 列出当前目录下的普通文件 | `utils::plainFilenamesIn(dir)`。只返回文件名，已按字典序排好 |
| 检查路径是否为普通文件 | `std::filesystem::is_regular_file(path, ec)`，用 `std::error_code ec` 接收错误 |
| 删除普通文件 | `utils::removeRegularFile(path)`，成功删除时返回 `true` |
| 给字节串计算 ID | `utils::sha1(data)` |
| 生成 UTC 时间字符串 | 初始提交用 `utils::formatUtcTimestamp(0)`，其余用 `utils::currentUtcTimestamp()` |
