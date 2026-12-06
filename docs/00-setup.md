# 00. 配置你的开发环境

在动手做 Lab 0 之前，我们需要先把电脑上的基础工具配好。这套实验不依赖任何外部 C++ 第三方库（不需要装 Boost、OpenSSL 之类的大包），只需要四样东西：

- 一个支持 C++17 的编译器（GCC 9+ 或 Clang 10+）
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

### Windows（使用 MSYS2）

Windows 上为了尽量减少下载体积，同时避免装好几个软件还要手动配置环境变量，本课程统一使用 MSYS2：只要装这一个工具，就可以在同一个终端里把 Bash、Git、`g++`、CMake 和 Python 一次性配齐。

1. 前往 https://www.msys2.org/ 下载安装 MSYS2（安装路径建议保留默认的 `C:\msys64`）。
2. 安装完成后，在开始菜单里会多出几个名字相近的快捷方式。本课程全程只使用 **`MSYS2 UCRT64`**（注意看名字里的 `UCRT64`，不要点成 `MSYS` 或 `MINGW64`）。
3. 打开 `MSYS2 UCRT64`，先用它自带的包管理器 `pacman` 更新基础组件：
   ```bash
   pacman -Syu
   ```
   如果更新核心组件后终端提示关闭窗口，按提示关掉，再从开始菜单重新打开 `MSYS2 UCRT64`。
4. 运行下面这一条命令，一次性安装 `git`、`g++`、`cmake`、`ninja`（底层构建工具）和 `python`：
   ```bash
   pacman -S --needed git mingw-w64-ucrt-x86_64-gcc mingw-w64-ucrt-x86_64-cmake mingw-w64-ucrt-x86_64-ninja mingw-w64-ucrt-x86_64-python
   ```
   不用另外安装官网 Python，也不用手动去改 Windows 的环境变量 `PATH`。

平时做实验时，你只需要在 VS Code 里编辑代码，切到 `MSYS2 UCRT64` 窗口里敲全部实验命令。顺便记一条小习惯：在 MSYS2 终端里访问 Windows 磁盘时，盘符写成小写斜杠路径，例如 Windows 下的 `D:\courses\test-lab`，在 MSYS2 终端里对应 `cd /d/courses/test-lab`。

### Linux（Ubuntu / Debian）

直接用系统包管理器安装即可：

```bash
sudo apt update
sudo apt install -y build-essential cmake git python3
```

其中 `build-essential` 包含 `gcc`、`g++` 和 `make`。Ubuntu 22.04 默认自带 Python 3.10，Ubuntu 24.04 自带 Python 3.12，一般不需要额外折腾。

---

## 3. 检查安装是否生效

打开你的终端（Windows 请打开 `MSYS2 UCRT64`），逐条运行下面四条命令，核对输出的版本号：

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

如果其中某条提示 `command not found`，不要继续往下走，先看第 5 节排查环境。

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

- 提示 `command not found`：Windows 用户请确认打开的是开始菜单里的 `MSYS2 UCRT64`（如果误开了 `MSYS`，里面找不到刚才安装的 `ucrt64` 工具）；Linux 用户请确认依赖安装成功并重新打开终端。
- Windows 下编写 Bash 脚本报 `$'\r': command not found`：Windows 编辑器新建文件默认可能使用 `CRLF`（`\r\n`）保存，Bash 会把行尾多余的 `\r` 当成命令字符。在 VS Code 窗口右下角把换行符从 `CRLF` 切换成 `LF` 后重新保存即可。
- `cmake --build build` 出现目录或缓存错乱：直接删除 `build/` 目录（`rm -rf build`），重新运行 `cmake -S . -B build && cmake --build build`。

工具全部跑通之后，就可以进入 [01. Bash 命令行与 Git 版本控制](01-bash-and-git.md)。
