# 00. 配置你的开发环境

在动手做 Lab 0 之前，我们需要先把电脑上的基础工具配好。这套实验不依赖任何外部 C++ 第三方库（不需要装 Boost、OpenSSL 之类的大包），只需要四样东西：

- 一个支持 C++17 的编译器（GCC 9+、Clang 10+ 或 MSVC 2019+）
- CMake 3.16 或更高版本
- Git 2.28 或更高版本
- Python 3.10 或更高版本

你可以按下面的步骤完成对应操作系统的安装，然后照着第 4 节做一次试运行。如果中途卡在某个环境报错上，直接看第 5 节的排查说明。

---

## 1. 选择一个代码编辑器

写代码和在终端里编译测试是分开的，你可以用任何顺手的文本编辑器。如果还没有固定习惯，推荐安装 Visual Studio Code（https://code.visualstudio.com/），并装上 `C/C++`（或 `clangd`）与 `CMake Tools` 两个扩展。

之后做实验时，直接用 VS Code 打开 `test-lab` 整个根目录即可。当然，如果你更习惯 Vim、CLion 或其他编辑器，完全可以继续用。

---

## 2. 安装工具链

### Windows

Windows 上配 C++ 环境有不少路子，为了少在几个终端之间来回切换，推荐使用 Git for Windows 搭配 MSYS2 的 UCRT64 工具链。配好之后，你可以在同一个 Git Bash 窗口里敲完本课程全部的 Bash、Git、CMake 和 Python 命令。

第一步，安装 Git for Windows：前往 https://git-scm.com/download/win 下载安装程序，一路保留默认选项即可。安装完开始菜单里会出现“Git Bash”。

第二步，安装 C++ 编译器和 CMake：前往 https://www.msys2.org/ 下载安装 MSYS2（保留默认路径 `C:\msys64` 最省事）。装好后从开始菜单打开 `MSYS2 UCRT64`（注意名字里的 `UCRT64`，不要点成 `MSYS`），用 MSYS2 自带的包管理器 `pacman` 先更新基础组件：

```bash
pacman -Syu
```

如果更新完核心组件提示关闭窗口，按提示关掉再重开 `MSYS2 UCRT64`，接着安装 `g++` 编译器、CMake 和构建执行工具 Ninja：

```bash
pacman -S mingw-w64-ucrt-x86_64-gcc mingw-w64-ucrt-x86_64-cmake mingw-w64-ucrt-x86_64-ninja
```

装完之后，还需要把 `C:\msys64\ucrt64\bin` 加入系统的 `PATH` 环境变量。原因很简单：你在终端里敲 `g++` 或 `cmake` 时，系统并不会满硬盘搜索程序，而是只去 `PATH` 列表里的目录中查找。在 Windows 搜索栏输入“编辑系统环境变量”，打开“环境变量”，选中 `Path` 点“编辑”再点“新建”，把 `C:\msys64\ucrt64\bin` 填进去并一路确定。

如果你电脑上原本就装了 Visual Studio，也可以直接用微软的 MSVC 编译器，不必再装 MSYS2：在 Visual Studio Installer 里勾选“使用 C++ 的桌面开发”即可获得 `cl` 和 CMake。不过要注意，用 MSVC 编译 C++ 时需要打开“Developer PowerShell for VS”或“x64 Native Tools Command Prompt”，而做 Lab 0 的 Bash 脚本时仍需切回 Git Bash。

第三步，安装 Python 3.10+：前往 https://www.python.org/downloads/ 下载安装包。点“Install Now”之前，务必勾选窗口最底部的 `Add python.exe to PATH`。

全部装完后，把之前开着的终端窗口全关掉，新开一个 Git Bash 窗口，刚改好的 `PATH` 环境变量才会生效。

### macOS

打开系统自带的“终端（Terminal）”应用，先安装苹果命令行开发者工具（里面包含 `clang++` 和 `git`）：

```bash
xcode-select --install
```

等弹出窗口安装完成后，用 Homebrew 安装 CMake、新版 Git 和 Python（如果尚未安装 Homebrew，可按 https://brew.sh/ 首页的一行命令安装）：

```bash
brew install cmake git python@3.12
```

macOS 系统自带的 Git 有时版本偏旧，装完后关闭并重开终端，确认 `git --version` 显示的是 2.28 及以上。

### Linux（Ubuntu / Debian）

直接用包管理器安装即可：

```bash
sudo apt update
sudo apt install -y build-essential cmake git python3
```

其中 `build-essential` 包含 `gcc`、`g++` 和 `make`。Ubuntu 22.04 默认自带 Python 3.10，Ubuntu 24.04 自带 Python 3.12，一般不需要额外折腾。

---

## 3. 检查安装是否生效

打开你的终端（Windows 请打开 Git Bash），逐条运行下面四条命令，核对输出的版本号：

```console
$ g++ --version
g++ (Ubuntu 13.3.0-6ubuntu2~24.04) 13.3.0
...
$ cmake --version
cmake version 3.28.3
$ git --version
git version 2.43.0
$ python3 --version
Python 3.12.3
```

macOS 上检查编译器用 `clang++ --version`，MSVC 环境检查 `cl`；Windows 下如果系统把 Python 命名为 `python` 而不是 `python3`，后面命令里把 `python3` 换成 `python` 即可。如果其中某条提示 `command not found`，不要继续往下走，先看第 5 节把 `PATH` 排查好。

---

## 4. 试运行一次编译与自测

确认工具版本都没问题后，我们用本课程仓库实际跑一遍编译，确保整套流程已经通畅。用 `cd` 进入仓库根目录 `test-lab`（建议把仓库放在不含中文的路径下，减少旧工具链的编码麻烦），然后依次执行两条命令：

```console
$ cmake -S . -B build
-- The CXX compiler identification is GNU 13.3.0
-- Configuring done (0.2s)
-- Generating done (0.0s)
-- Build files have been written to: .../test-lab/build

$ cmake --build build
[ 10%] Building CXX object common/CMakeFiles/course_utils.dir/src/Utils.cpp.o
...
[100%] Built target gitlet
```

为什么分两步？第一步 `cmake -S . -B build` 是配置阶段：`-S .` 指定源码根目录是当前目录（`.` 表示当前目录），`-B build` 指定把构建配置和编译产物都放进 `build/` 文件夹里，不弄乱源码目录。第二步 `cmake --build build` 才真正调用本机编译器把所有实验程序编译出来。

哪怕你还没写一行作业代码，仓库里提供的骨架代码也应该能顺利通过编译。接着试着跑一次 Lab 1 的本地自测脚本：

```console
$ python3 scripts/run_tests.py --lab lab1
...
[FAIL] Warrior armor reduces damage with minimum of 1
...
================ FINAL SUMMARY ================
  [ FAIL  ] Lab 1: C++ Core & OOP
```

看到 `[FAIL]` 不要紧张——因为你还没开始写 Lab 1 的代码，测试失败正是预期之中的。能看到这一屏输出，说明你的编译器、CMake、可执行程序和 Python 测试入口已经全部打通，随时可以开始上课了。

---

## 5. 常见环境问题

- `command not found`（或“不是内部或外部命令”）：检查对应工具的 `bin` 目录是否已加入 `PATH`，以及修改 `PATH` 后是否关闭并重新打开了终端窗口。
- Windows 输入 `python3` 弹出 Microsoft Store：这是 Windows 自带的应用商店占位别名。在 Windows 设置中搜索“管理应用执行别名”，关掉 `python.exe` 和 `python3.exe` 的开关，或者直接改用 `python`。
- Windows Git Bash 运行 `cmake -S . -B build` 报错找不到生成器：先删除失败的 `build/` 目录（`rm -rf build`），再显式指定安装好的 Ninja：`cmake -S . -B build -G Ninja`。
- Windows 下编写 Bash 脚本报 `$'\r': command not found`：Windows 编辑器默认可能用 `CRLF`（`\r\n`）保存文件，Bash 会把行尾多余的 `\r` 当成命令字符。在 VS Code 窗口右下角把换行符从 `CRLF` 切换成 `LF` 后重新保存即可。

工具全部跑通之后，就可以进入 [01. Bash 命令行与 Git 版本控制](01-bash-and-git.md)。
