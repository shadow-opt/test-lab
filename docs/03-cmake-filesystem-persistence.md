# 03. CMake、文件系统与对象持久化

这篇讲义的目的是为 Lab 2（Capers）以及最终的 Gitlet 项目铺路。

到目前为止，你在 Lab 1 里写的所有程序都有一个共同特点：它们只在运行期间拥有记忆。一旦 `main()` 返回，内存里创建过的战士、法师和背包全部消失，下一次重新运行程序时一切从零开始。

而像 `git` 这样的真实工具并不是这样工作的。你在终端里敲下：

```console
$ git add hello.txt
```

命令瞬间执行完退出了。哪怕你接着把电脑关机一整年，一年后再开机敲：

```console
$ git status
Changes to be committed:
        new file:   hello.txt
```

Git 依然清清楚楚地“记得”你之前暂存过 `hello.txt`。这种跨越进程生死的记忆能力，就叫持久化（Persistence）。

请注意：C++ 里的局部变量、堆对象乃至 `static` 静态变量，全都不会在程序退出后保留。进程一结束，操作系统就会回收它占用的全部内存。让程序在两次运行之间记住状态的唯一办法，就是把数据写到文件系统（硬盘）上。

---

## 1. 命令行参数与 `try / catch` 异常

Lab 2 的 `capers` 和后面的 `gitlet` 都是命令行程序：每次操作通过传给 `main(int argc, char* argv[])` 的参数来告诉程序要做什么。例如：

```console
$ ./capers dog Snoopy "Golden Retriever" 5
```

Shell 把双引号里的 `"Golden Retriever"` 作为一整块保留下来，传进 `main` 里的参数数组长这样：

```text
argc    = 5
argv[0] = "./capers"
argv[1] = "dog"
argv[2] = "Snoopy"
argv[3] = "Golden Retriever"
argv[4] = "5"
```

访问 `argv[i]` 之前记得先检查 `argc` 是否足够，避免越界；比较命令名时把 `argv[1]` 转成 `std::string` 再用 `==`，不要拿两个 `char*` 直接比较地址。

这里 `argv[4]` 传进来的是字符串 `"5"`，我们需要把它转成 `int`。在 C 语言里你可能用过 `atoi`，但 `atoi` 遇到 `"abc"` 会默默返回 `0`，遇到 `"5abc"` 会默默返回 `5`，完全不报错。C++ 标准库提供了 `std::stoi`，它在遇到非法格式或整数溢出时会抛出一个异常（Exception）。

如果你之前只学过 C，可能没接触过异常。C++ 里函数遇到无法处理的错误时可以用 `throw` 抛出一个异常对象；如果没人接住它，程序会直接中止并打印 `terminate called after throwing...`。把可能抛异常的代码放进 `try { ... }` 里，就可以在后面的 `catch` 块里接住它并优雅处理：

```cpp
std::string ageStr = argv[4];
int age = 0;
try {
    std::size_t pos = 0;
    age = std::stoi(ageStr, &pos);   // pos 记录解析停在了哪个字符下标
    if (pos != ageStr.size()) {      // 若后面还有多余字符（如 "5abc"），视为非法
        utils::exitWithMessage("Incorrect operands.");
    }
} catch (const std::exception& e) {
    (void)e;                         // 若需查看具体报错原因，可打印 e.what()
    utils::exitWithMessage("Incorrect operands.");
}
```

也可以写成 `catch (...)`（三个点表示捕获任意类型的异常）。上面的代码顺带解决了一个常见细节：`std::stoi("5abc", &pos)` 会把前面的 `5` 解析出来并把 `pos` 设为 `1`，再比对 `pos != ageStr.size()` 就能精准把 `"5abc"` 拦下来。

---

## 2. 编译、链接、CMake 与命令行集成测试

在单文件 C 作业里，一条 `gcc main.c` 就完事了。但到了 `capers`，代码拆成了 `src/main.cpp`、`src/Dog.cpp`、`src/CapersRepository.cpp`，还共用着 `common/src/Utils.cpp`。

从多份 `.cpp` 变成一个可执行程序 `capers`，其实分成两步：

1. 编译（Compile）：编译器分别把每个 `.cpp` 独立翻译成一个目标文件（`.o` 或 `.obj`）。如果头文件找不到或者语法、类型写错，会在这一步报编译错误。
2. 链接（Link）：链接器把所有 `.o` 文件和公共静态库 `libcourse_utils.a` 拼在一起，把跨文件的函数调用连上真正的代码地址。如果你在头文件里声明了某个函数，却忘了在 `.cpp` 里写实现，或者新建了一个 `.cpp` 却忘了加进构建列表，就会在这一步遇到经典的 `undefined reference to ...` 链接错误。

本项目用 CMake 来跨平台管理这两步。打开 `lab2-persistence/CMakeLists.txt`，你会看到总共只有十几行：

```cmake
add_executable(capers
    src/main.cpp
    src/Dog.cpp
    src/CapersRepository.cpp
)

target_include_directories(capers PRIVATE
    ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_link_libraries(capers PRIVATE
    course_utils
)

target_compile_features(capers PRIVATE cxx_std_17)
```

`add_executable` 列出组成 `capers` 的全部 `.cpp` 文件；`target_include_directories` 告诉编译器去哪找本实验的头文件（`${CMAKE_CURRENT_SOURCE_DIR}` 是 CMake 内置变量，代表这份 `CMakeLists.txt` 所在的文件夹路径）；`target_link_libraries` 链接公共库 `course_utils`（因为 `common/CMakeLists.txt` 用 `PUBLIC` 导出了 `common/include`，链接它之后你在代码里直接 `#include "Utils.hpp"` 就能找到，而 `PRIVATE` 表示只对当前目标生效）。

记住这一点：以后你在做 Gitlet 时，如果想把代码拆分成新的 `src/Commit.cpp`，只要把它加进 `proj-gitlet/CMakeLists.txt` 的 `add_executable` 列表里，重新跑一次 `cmake -S . -B build` 和 `cmake --build build` 就行了。

你还会注意到一个变化：Lab 1 用的是 C++ 单元测试（`minitest.hpp`），但从 Lab 2 和 Gitlet 开始，测试改成了 Python 脚本去一遍遍调用你编译出来的可执行文件。原因和开头讲的持久化直接相关：要验证 `dog` 和 `birthday` 是不是真的持久化了，测试必须先启动一次 `./capers dog ...`、等进程彻底退出，再重新启动一个全新的进程运行 `./capers birthday ...`，然后检查第二次进程打印的输出和磁盘文件内容。这种把程序当成黑盒反复执行、检查跨进程协作行为的测试，叫做集成测试（Integration Test）。

---

## 3. 当前工作目录与 `std::filesystem`

写操作文件的程序之前，先弄清一个极容易混淆的概念：当前工作目录（Current Working Directory，简称 CWD）。

程序的 CWD 是**你启动它时终端所在的目录**，而不是可执行文件本身所在的目录。看一个 5 行的小例子（假设它编译后位于 `build/example`）：

```cpp
#include <filesystem>
#include <iostream>

int main() {
    std::cout << std::filesystem::current_path().string() << "\n";
}
```

如果你在终端里先切到 `/tmp/sandbox`，再运行那个程序：

```console
$ mkdir -p /tmp/sandbox && cd /tmp/sandbox
$ /path/to/test-lab/build/example
/tmp/sandbox
```

它打印出来的是 `/tmp/sandbox`。所以无论是 `capers` 的 `.capers/` 还是 `gitlet` 的 `.gitlet/`，都应该基于 `std::filesystem::current_path()` 来拼接相对路径，而不是把你本机的绝对路径（比如 `C:\Users\Alice\...`）写死在代码里——就像真实的 `git` 一样，你在哪个目录敲 `git init`，`.git/` 就建在那个目录里。

C++17 提供了跨平台的 `<filesystem>` 标准库（通常简写为 `namespace fs = std::filesystem;`）。不要用字符串手拼 `"/"`，直接用 `fs::path` 重载的 `/` 运算符来拼接路径，它会自动适配 Linux/macOS 的 `/` 和 Windows 的 `\`：

```cpp
namespace fs = std::filesystem;

fs::path cwd = fs::current_path();
fs::path capersDir = cwd / ".capers";
fs::path dogsDir = capersDir / "dogs";
fs::path dogFile = dogsDir / "Snoopy";
```

请留意：上面这四行只是在内存里构造了几个路径对象，**并没有在硬盘上真的创建任何文件夹或文件**！要把目录真正建到硬盘上，需要调用：

```cpp
fs::create_directories(dogsDir);   // 类似 mkdir -p，若目录已存在则什么也不做，不报错
```

检查某个路径能不能当作文件来读时，最好同时检查 `fs::is_regular_file(dogFile)`（而不仅仅是 `fs::exists(dogFile)`），这样万一路径指向的是一个同名子目录，就不会误把它当文件打开。

为了让你把精力放在核心逻辑上，课程在 `common/include/Utils.hpp` 里封装了几个最常用的文件系统工具：

- `utils::readContents(path)`：以二进制模式把整个文件读成一个 `std::string`（若不是普通文件或打不开会抛出 `std::runtime_error`）。
- `utils::writeContents(path, content)`：以二进制模式覆盖写入文件，如果父目录还不存在会自动创建。
- `utils::plainFilenamesIn(dir)`：返回目录 `dir` 下的所有普通文件名（忽略子目录），按标准 ASCII 字典序排好序。
- `utils::restrictedDelete(path)`：若 `path` 是普通文件则删除它，避免误删目录。
- `utils::exitWithMessage(msg)`：把 `msg` 打印到 `stdout`（末尾带换行），并以退出码 `0` 结束程序。

---

## 4. 二进制 I/O、序列化与 SHA-1

### 为什么读写文件要用二进制模式

打开 C++ 文件流（`std::ifstream` / `std::ofstream`）时，如果采用默认的文本模式而不加 `std::ios::binary`，Windows 的运行库会在写出时悄悄把每个 `\n` 变成 `\r\n`，读入时再把 `\r\n` 压回 `\n`，遇到某些控制字节甚至会提前截断。对文本编辑也许无伤大雅，但对文件哈希和版本控制来说，这会导致同一份文件在不同操作系统上读出不同的字节序列。

课程里的 `utils::readContents` 和 `utils::writeContents` 内部都统一开了 `std::ios::binary`。而且别忘了，`std::string` 显式保存长度，可以完好无损地装下包含 `\0` 和 `\r\n` 的任意二进制字节。在 Lab 2 和 Gitlet 中，只要读写磁盘文件，直接用这两个函数就行。

### 序列化：为什么不能直接 `fwrite` 一个 `Dog`

要把内存里的 `Dog` 对象存到磁盘上，学过 C 的同学有时会想：能不能像 C 结构体那样直接 `fwrite(&dog, sizeof(Dog), 1, fp)`？

千万别这么干。`Dog` 里有 `std::string name_` 和 `std::string breed_` 两个成员，而 `std::string` 对象本身在栈上通常只存着指向堆内存字符缓冲区的指针和长度。把 `Dog` 的原始字节直接倒进磁盘，存下去的只是几个临时内存地址，并不是 `"Snoopy"` 和 `"Beagle"`；下次启动新进程读回来一访问，程序会立刻段错误崩溃。

![跨进程持久化：为什么不能 fwrite 对象以及纯文本序列化流程](images/persistence-lifecycle.svg)

一些带运行时反射的语言（如 Java）可以自动把对象转成二进制字节流；C++ 标准库没有内置反射，但在这个课程里自己写纯文本序列化其实反而更好——既完全不受跨平台字节序和内存对齐的影响，调试时还能直接在终端里 `cat .capers/dogs/Snoopy` 肉眼看清每个字段。

以 `Dog` 为例，我们可以把它写成每行一个 `key=value` 的纯文本：

```text
name=Snoopy
breed=Golden Retriever
age=5
```

写出时用你在第 2 讲见过的 `std::ostringstream` 拼成字符串再交给 `utils::writeContents`；读回时用对应的 `std::istringstream` 把磁盘读回来的 `std::string` 包装成一个内存输入流，再配合 `std::getline(iss, line)` 按换行符逐行读取拆解。

注意一个小坑：反序列化时不要用 `iss >> key >> val`，因为 `>>` 会在空格处停下，把 `"Golden Retriever"` 截断成 `"Golden"`。用 `std::getline` 读一整行，再用 `line.find('=')` 从第一个等号切开，就能完整保留带空格的值：

```cpp
void Dog::saveDog(const std::filesystem::path& dogsDir) const {
    std::ostringstream oss;
    oss << "name=" << name_ << "\n"
        << "breed=" << breed_ << "\n"
        << "age=" << age_ << "\n";
    utils::writeContents(dogsDir / name_, oss.str());
}

Dog Dog::fromFile(const std::filesystem::path& dogsDir, const std::string& name) {
    std::string raw = utils::readContents(dogsDir / name);
    std::istringstream iss(raw);
    std::string line;
    std::string parsedName = name;
    std::string parsedBreed;
    int parsedAge = 0;

    while (std::getline(iss, line)) {
        if (!line.empty() && line.back() == '\r') {
            line.pop_back();
        }
        auto pos = line.find('=');
        if (pos == std::string::npos) {
            continue;
        }
        std::string key = line.substr(0, pos);
        std::string val = line.substr(pos + 1);
        if (key == "name") {
            parsedName = val;
        } else if (key == "breed") {
            parsedBreed = val;
        } else if (key == "age") {
            parsedAge = std::stoi(val);
        }
    }
    return Dog(parsedName, parsedBreed, parsedAge);
}
```

### SHA-1 文件指纹

在 Lab 2 的最后一条命令 `hash <filepath>` 以及整个 Gitlet 中，你会用到 `utils::sha1(data)`。无论输入是空字符串还是几兆字节的二进制文件，SHA-1 都会算出一个固定 40 位的小写十六进制指纹字符串：

```text
utils::sha1("hello") -> "aaf4c61ddcc5e8a2dabede0f3b482cd9aea9434d"
utils::sha1("hellp") -> "d4baaad7a68a379b1e133e0fea0603051b0124ca"
```

只要原始字节有一丁点不同，指纹就会彻底改变；反之，只要字节流完全一致，在哪台机器上算出来的指纹都一模一样。课程已经在 `common/src/Utils.cpp` 里内置了一套纯 C++17 的 SHA-1 实现，直接调用 `utils::sha1` 即可。

---

## 5. 手工运行与排查集成测试

当黑盒测试脚本 `test_capers.py` 报告某个用例失败时，最快找到原因的办法不是盯着代码空想，而是随便建一个临时空目录，亲手敲几条命令跑一遍，再把隐藏的 `.capers/` 翻出来看看：

```console
$ mkdir -p /tmp/try_capers && cd /tmp/try_capers
$ /path/to/test-lab/build/lab2-persistence/capers dog Snoopy "Golden Retriever" 5
Woof! My name is Snoopy and I am a Golden Retriever! I am 5 years old! Woof!
$ ls -la .capers .capers/dogs
$ cat .capers/dogs/Snoopy
name=Snoopy
breed=Golden Retriever
age=5
$ /path/to/test-lab/build/lab2-persistence/capers birthday Snoopy
Woof! My name is Snoopy and I am a Golden Retriever! I am 6 years old! Woof!
Happy birthday! Woof! Woof!
```

亲眼看到磁盘里存下来的文本，往往十秒钟就能发现是路径拼错了、字段漏写了，还是多了个换行。这个习惯到了 Gitlet 会更加管用。

现在请打开 [lab2-persistence/README.md](../lab2-persistence/README.md)，动手完成 Lab 2。
