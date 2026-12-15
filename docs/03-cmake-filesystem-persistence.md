# 03. 程序退出以后

在第 01 讲的练习中，`git add a.txt` 保存了文件的第一版。后来工作区里的 `a.txt` 改成了第二版，`git commit` 提交的仍然是第一版。

把这件事放到 C++ 里，有一个容易忽略的条件。每启动一次程序，操作系统就为这次运行准备一份执行环境，称为进程。`git add` 和 `git commit` 分别在两个进程里运行。我们可以在两次调用之间关掉终端，甚至重启电脑。在 `commit` 开始执行时，`add` 用过的变量都已经不存在了。要找回第一版，只能根据上一次运行留下来的文件去找。

先写一个只保存一份内容的程序 `save`。下面是它的预期用法。**这里的 `> a.txt` 会覆盖同名文件。** 先读示例，等到下文“编译并运行”时再在临时目录中操作。

```console
$ printf 'first version\n' > a.txt
$ ./save a.txt
$ printf 'second version\n' > a.txt
$ ./save
first version
```

给它一个文件名，就保存文件的内容。不给文件名，就打印上次保存的内容。先不用管提交、分支和时间戳。只要这个小程序能工作，我们就已经解决了 Gitlet 的一个问题。

## 两次调用

第一版用一个字符串存放文件内容。程序在命令行上接收文件名。`main` 的第一个参数 `argc` 记录参数个数，程序名也算一个。第二个参数 `argv` 是存放这些参数的数组，每一项指向一个以零字节结尾的 C 字符串。读文件用课程提供的 [Utils.hpp](../common/include/Utils.hpp)。

```cpp
#include "Utils.hpp"
#include <iostream>
#include <string>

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

## 当前目录和程序所在的目录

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

### 编译并运行

请从课程根目录整段运行。 下面的例子只往新建的临时目录里写文件。括号里的命令出错就停止，结束后仍在原来的目录。如果你用 Clang，可以把 `g++` 换成 `clang++`。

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

  mkdir ../other
  cd ../other
  printf 'third version\n' > a.txt
  ../save a.txt
  ../save
  cd ../work
  ../save
)
```

Bash 会把两处 `CPP` 之间的文字交给编译器。`-Icommon/include` 告诉它到哪里找头文件，`common/src/Utils.cpp` 则提供了读写文件的实现。

先看 `cat` 和 `../save` 的输出。

```text
second version
first version
```

![第一版写入 .notes/saved，改写 a.txt 后第二个进程仍读到第一版](images/save-two-processes.svg)

从上往下读这张图。第一次调用结束时，磁盘上有两个文件，内容相同。第二条 `printf` 只打开了 `a.txt`。所以接下来 `cat` 和 `save` 的输出不同，尽管两个程序都只是把一个文件的内容打印出来。

中间的 `ls -a` 列出了 `work` 里的文件。这里有 `a.txt` 和 `.notes`，却没有可执行文件 `save`。命令里的 `..` 只说明到哪里去找程序。启动它时，Bash 仍在 `work` 中，因而程序中 `fs::current_path()` 返回的也是 `work`。

最后几行命令在 `work` 旁边新建了一个 `other` 目录。切到 `other` 后，用同一个程序保存第三版，再分别从两个目录读取副本。

最后两次读取依次打印 `third version` 和 `first version`。两个目录下的 `a.txt` 同名，两次运行的可执行文件也完全相同，但两个 `.notes/saved` 的完整路径不同。要是你把保存路径写成相对于可执行文件的位置，两个目录就会共用一份副本，最后一次读取也会得到 `third version`。

Gitlet 的情况相同。在两个空目录里分别运行同一个 `gitlet init`，应当得到两个互不影响的 `.gitlet` 目录。实际的 Git 还会向上查找仓库，本题只管理启动命令时的当前目录。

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

### 正文中的换行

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

### 用长度确定字段边界

最后一种办法常用于需要连续存放几个字段的情形。假设正文为 `"a=b\nc"`。为了便于数清楚，图里只画正文这一段，省去标题。上面是刚才的格式，下面是把字节数单独写在一行的格式。

![旧格式读到第一个换行就停止，新格式读完长度后再取五个字节](images/note-byte-layout.svg)

下面一行的第一个字符是数字 `5`，后面跟一个换行。这两个字节都不属于正文。再往后数五个字节，第四个恰好也是换行。这一次它和等号一样，只是正文中的一个字符。正文结束的位置由前面的数字决定。

下例假设输入由同一个程序生成，且正文长度可以用一个普通整数表示。`packBody` 返回的字符串可以直接接在标题行之后。为了看清它消耗了多少输入，`readBody` 接收一个输入流的引用，读完以后把剩下的字节留给调用者。

```cpp
#include <cassert>
#include <sstream>
#include <stdexcept>
#include <string>

std::string packBody(const std::string& body) {
    return std::to_string(body.size()) + "\n" + body;
}

std::string readBody(std::istream& in) {
    std::string line;
    if (!std::getline(in, line)) {
        throw std::runtime_error("Missing length");
    }
    auto n = std::stoul(line);
    std::string body(n, '\0');
    if (!in.read(body.data(), static_cast<std::streamsize>(n))) {
        throw std::runtime_error("Incomplete body");
    }
    return body;
}

int main() {
    std::istringstream in(packBody("a=b\nc") + packBody("") +
                          packBody("last\n"));
    assert(readBody(in) == "a=b\nc");
    assert(readBody(in).empty());
    assert(readBody(in) == "last\n");
}
```

`std::getline` 消耗行末的换行，不把它放进 `line`。`std::stoul` 把十进制的文字转成整数。`std::string body(n, '\0')` 先给正文留出 `n` 个字节。C++17 中，可修改的字符串通过 `data()` 提供可以写入的连续空间。`read` 的第二个参数要求 `std::streamsize` 类型，所以这里做了一次显式转换。

第二次读取比较有用。空正文占据的是 `"0\n"`，读过这两个字节，下一条记录的长度就紧接在后面。若读取正文后又习惯性地跳过一个换行，跳过的其实是下一条记录的第一个数字。只写一条笔记再读回，测不出这个错误。

这个例子假定长度由自己的程序写出，而且很小。如果从外部文件读取长度，还要检查这一行是否全是数字、长度有没有超过文件剩下的字节数，再决定是否分配内存。对于只有一个多行字段的记录，把它放在末尾直接读到文件结束，通常更简单。Gitlet 允许自己选格式。

![一次提交怎样由一个进程写出，再由另一个进程读回](images/persistence-lifecycle.svg)

上图采用后一种安排。`message_begin` 单独占一行，此后的所有字节都属于提交信息。即使提交信息里也有一行叫 `message_begin`，读程序也不再解释它。相反，如果先写提交信息、后写文件清单，就得先想好从哪里开始读清单。

## 保存第二个版本

回想一下刚才的练习。`cat a.txt` 打印了第二版，`../save` 打印了第一版。假如在退出练习目录之前再执行一次 `../save a.txt`，以后还能找回第一版吗？

两次保存写的都是 `.notes/saved`。第二版一写进去，第一版就没了。要同时保留两个版本，得给两份内容分别取名字。

给副本依次编号为 `a.txt.1`、`a.txt.2` 可以解决覆盖的问题。假如第三次又改回第一版，用序号就看不出哪些副本内容相同。要避免重复存储，还得逐一打开旧文件来比较。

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

假如第一次调用 `save` 时没有给文件名，磁盘上还没有副本，`utils::readContents` 就无法完成读取。这个函数会抛出异常。抛出异常后，程序离开当前的调用，沿调用它的函数逐层查找能处理这类错误的 `catch`。前面的 `save` 没有写这样的处理代码，遇到这个错误就会异常终止。

Gitlet 里可以沿着 `init` 的调用看一次完整的处理过程。初始的 [Repository.cpp](../proj-gitlet/src/Repository.cpp) 里有 `throw std::runtime_error("TODO: implement init");`。`throw` 抛出这个错误对象，`main` 中的调用位于 `try` 里，紧随其后的 `catch` 能接住它。

```cpp
try {
    // 调用对应的命令
} catch (const std::exception& e) {
    std::cerr << e.what() << "\n";
    return 1;
}
```

`e.what()` 取出创建错误对象时传入的那句话。程序会在终端显示 `TODO: implement init`。如果看到 `Incorrect operands.`，则是 `main` 在检查参数数量时已经返回，还没有调用 `Repository::init`。这两条消息来自不同的源文件。

成功时把正常输出交给 `std::cout`，返回 0。出错时，`std::cerr` 把说明写到第 01 讲里的标准错误，返回 1。测试脚本会分开检查这两项。抛出异常时，沿途退出作用域的局部对象会正常析构，直接调用 `std::exit` 会跳过它们。两者都不能撤销已经写到磁盘上的内容。

### 编译和链接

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

### 连续运行 `init` 和 `log`

实现 `init` 和 `log` 后，用下面的命令在一份新仓库里检查结果。先用 `ls` 观察 `init` 写了哪些文件，再让第二个进程读取它们。这样，无论使用一个文件还是几个文件，都能按同一办法验证。

**请只在新建的空目录里调试。** Gitlet 会在当前目录中写入、覆盖或删除文件。以下命令在课程根目录整段运行，打印的目录可用于后续排查。括号内命令出错即停止，退出后回到原目录。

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
  "$bin" log
)
```

Windows 上生成的程序名为 `gitlet.exe`，在 `MSYS2 UCRT64` 里可以省略 `.exe`。这时 `log` 应当恰好打印一条记录，提交信息是 `initial commit`。若 `.gitlet` 已经存在而 `log` 找不到提交，就按读取顺序核对。先看当前分支名是否为 `master`，再看这个分支保存的提交 ID，最后用这个 ID 核对初始提交的存放位置。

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
