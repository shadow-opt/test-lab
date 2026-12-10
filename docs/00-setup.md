# 00. 配置你的开发环境

在动手做 Lab 0 之前，我们需要先把电脑上的基础工具配好。这套实验不依赖任何外部 C++ 第三方库（不需要装 Boost、OpenSSL 之类的大包），只需要四样东西：

- 一个支持 C++17 的编译器（GCC 9+ 或 Clang 10+）
- CMake 3.16 或更高版本
- Git 2.28 或更高版本
- Python 3.10 或更高版本

你可以按下面的步骤完成对应操作系统的安装，然后照着第 4 节做一次试运行。如果中途卡在某个环境报错上，直接看第 5 节的排查说明。

---

## 1. 选择一个代码编辑器

写代码和在终端里编译测试是分开的，你可以用任何顺手的文本编辑器。如果还没有固定习惯，推荐安装 [Visual Studio Code](https://code.visualstudio.com/)，按需装上 `C/C++` 扩展；Linux 用户还可以顺手装上 `CMake Tools`（Windows 用户采用下文的 `MSYS2 UCRT64` 独立终端编译，**无需**安装 `CMake Tools`，若编辑器里偶发头文件波浪线，不影响在 `MSYS2 UCRT64` 中正常编译）。

之后做实验时，直接用 VS Code 打开 `test-lab` 整个根目录即可。当然，如果你更习惯 Vim、CLion 或其他编辑器，完全可以继续用。

---

## 2. 安装工具链

### Windows（使用 MSYS2）

Windows 上为了尽量减少下载体积，同时避免装好几个软件还要手动配置环境变量，本课程统一使用 MSYS2：只要装这一个工具，就可以在同一个终端里把 Bash、Git、`g++`、CMake 和 Python 一次性配齐。

1. 前往 [msys2.org](https://www.msys2.org/) 下载安装 MSYS2（安装路径建议保留默认的 `C:\msys64`）。
2. 安装完成后，在开始菜单里会多出几个名字相近的快捷方式。本课程全程只使用 **`MSYS2 UCRT64`**（注意看名字里的 `UCRT64`，不要点成 `MSYS` 或 `MINGW64`）。
3. 打开 `MSYS2 UCRT64`，先用它自带的包管理器 `pacman` 更新基础组件：
   ```bash
   pacman -Syu
   ```
   如果更新核心组件后终端提示关闭窗口，按提示关掉，再从开始菜单重新打开 `MSYS2 UCRT64`，**再次运行一次 `pacman -Syu`** 把剩余基础包更新完整（若提示已全部最新则直接进入下一步）。
4. 运行下面这一条命令，一次性安装 `git`、`g++`、`cmake`、`ninja`（底层构建工具）和 `python`：
   ```bash
   pacman -S --needed git mingw-w64-ucrt-x86_64-gcc mingw-w64-ucrt-x86_64-cmake mingw-w64-ucrt-x86_64-ninja mingw-w64-ucrt-x86_64-python
   ```
   不用另外安装官网 Python，也不用手动去改 Windows 的环境变量 `PATH`。

平时做实验时，你只需要在 VS Code 里编辑代码，切到 `MSYS2 UCRT64` 窗口里敲全部实验命令（注意 VS Code 默认集成终端通常是 PowerShell，里面找不到未加入 Windows `PATH` 的 MSYS2 编译工具）。顺便记一条小习惯：在 MSYS2 终端里访问 Windows 磁盘时，盘符写成小写斜杠路径，例如 Windows 下的 `D:\courses\test-lab`，在 MSYS2 终端里对应 `cd /d/courses/test-lab`。

#### 常见疑问：Git for Windows、Git Bash、MSYS2、UCRT64 与 PowerShell 有什么区别？

| 名称 | 它是什么 | 在本课程中的角色 |
| :--- | :--- | :--- |
| **PowerShell** | Windows 自带的命令行外壳 | 不用于跑本课程 Bash 脚本与编译命令（除非另行配置） |
| **Git for Windows / Git Bash** | 单独安装的 Windows 版 Git 及附带的精简 Bash 终端 | 仅含 Git 与基础命令行工具，不含 `g++` / `cmake` / `python3` |
| **MSYS2** | Windows 上的类 Unix 环境与 `pacman` 包管理套件 | 提供完整的课程工具链安装与隔离环境 |
| **MSYS2 UCRT64** | MSYS2 中基于 Windows 现代运行库（UCRT）的子环境 | **本课程 Windows 统一使用的终端** |

**如果你的电脑以前已经装过 Git for Windows：**
- 两套工具默认互相独立，**可以安全共存**，安装 MSYS2 的 `git` 不会修改 Windows 全局 `PATH`，也不会覆盖原有 Git for Windows 配置；不要手动拼接两套工具的内部 `PATH`。
- 默认配置目录不同：Git for Windows 的全局配置在 `C:\Users\<用户名>\.gitconfig` 并自带 Windows 凭据管理器（GCM）；而 MSYS2 默认把 `$HOME` 放在 `C:\msys64\home\<用户名>`，因此在 MSYS2 里首次做 Git 提交前看不到原有 `.gitconfig`、SSH 密钥和凭据管理器。
- 本课程实验全部在本地仓库完成，按讲义在 `MSYS2 UCRT64` 内操作即可；如果你以后要 `git push` 到 GitHub 等远程仓库，继续使用原有的 Git for Windows 或 VS Code 面板完全没问题。
- 随时可以在 `MSYS2 UCRT64` 里用 `which git`、`which python3` 和 `git config --list --show-origin` 查看当前实际调用的是哪一套工具、读取了哪份配置文件（在 PowerShell 里则用 `where.exe git`）。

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
g++.exe (Rev2, Built by MSYS2 project) 14.2.0     # Linux 下类似 g++ (Ubuntu 13.3.0-...) 13.3.0
...
$ cmake --version
cmake version 3.31.4
$ git --version
git version 2.47.0
$ python3 --version
Python 3.12.8
```

具体小版本号不必和示例完全一致，满足开头要求的最低版本（GCC 9+ / CMake 3.16+ / Git 2.28+ / Python 3.10+）即可。如果其中某条提示 `command not found`，不要继续往下走，先看第 5 节排查环境。

---

## 4. 试运行一次编译与自测

确认工具版本都没问题后，我们用本课程仓库实际跑一遍编译，确保整套流程已经通畅。用 `cd` 进入仓库根目录 `test-lab`（建议把仓库放在不含中文的路径下，减少旧工具链的编码麻烦），然后依次执行两条命令：

```console
$ cmake -S . -B build
-- The CXX compiler identification is GNU 14.2.0
-- Configuring done (0.8s)
-- Generating done (0.1s)
-- Build files have been written to: .../test-lab/build

$ cmake --build build
[1/13] Building CXX object common/CMakeFiles/course_utils.dir/src/Utils.cpp.obj
...
[13/13] Linking CXX executable proj-gitlet/gitlet.exe
```

说明：Windows 的 `MSYS2 UCRT64` 里，`cmake` 默认使用前面安装的 `Ninja` 生成器，因此编译进度显示为 `[1/13]` 这样的分数形式，产物后缀是 `.exe`；Linux 下默认使用 `Make`，进度会显示为 `[ 10%] ... [100%] Built target gitlet`，两者都是正常输出。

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
- `cmake -S . -B build` 在 Windows 上误选了 Visual Studio 或报找不到 `nmake` / `make`：先运行 `which cmake` 确认调用的是 `/ucrt64/bin/cmake`（而不是系统里另装的 Windows 版 CMake），再删掉旧构建目录并显式指定 Ninja 生成器：`rm -rf build && cmake -S . -B build -G Ninja && cmake --build build`。
- `cmake --build build` 出现目录或缓存错乱：直接删除 `build/` 目录（`rm -rf build`），重新运行 `cmake -S . -B build && cmake --build build`。

---

## 6. 选配：安装 Git for Windows、对齐双端 Git 身份与配置 GitHub SSH

> 本节面向准备使用 GitHub、或希望在 Windows（VS Code / PowerShell / Git Bash）与 `MSYS2 UCRT64` 两边都顺手使用 Git 的同学。本课程实验本身均为本地仓库操作，如果你暂时还没有 GitHub 账号，可以直接跳过本节，先进入第 01 讲。

在 Windows 上，不必强行把 MSYS2 和 Git for Windows 合并成同一套程序（也不建议手动把两套工具塞进全局 `PATH`）。更稳妥的做法是保持程序各自隔离，只把两边的 **Git 提交身份** 和 **GitHub SSH 密钥** 对齐。

### 6.1 安装 Git for Windows（仅 Windows，已安装可跳过）

前往 [git-scm.com](https://git-scm.com/downloads/win) 下载安装 Git for Windows。安装向导选项较多，**绝大多数保持默认一路点 Next 即可**，只需留意两处：

- **默认分支名（Initial branch name）**：建议选择 `main`（与本课程及 GitHub 默认习惯一致）。
- **换行符（Line ending conversions）**：默认选项会在检出文件时自动转换为 Windows `CRLF`；后续编写 Bash 脚本（`.sh`）时，记得在 VS Code 右下角确认换行符为 `LF`。

### 6.2 对齐两边的 Git 提交身份（`user.name` / `user.email`）

Git for Windows 读取 `C:\Users\<用户名>\.gitconfig`，而 `MSYS2 UCRT64` 读取 `<MSYS2目录>\home\<用户名>\.gitconfig`。分别在 **Git Bash**（或 PowerShell）和 **`MSYS2 UCRT64`** 中各运行一次相同的两条命令即可完成对齐（邮箱建议填写与 GitHub 账号绑定的邮箱，或 GitHub 提供的 noreply 邮箱）：

```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
```

在两个终端中各自运行下面命令，确认 `user.name` 与 `user.email` 一致且来源文件符合预期：

```bash
git config --list --show-origin
```

说明：这里配置的是写入每次 Commit 元数据的**提交署名**，不是 GitHub 登录密码；与 GitHub 通信的身份认证由下面的 SSH 密钥负责。

### 6.3 配置 GitHub SSH，并让 Windows 与 MSYS2 两边共用

**只需生成一把密钥、在 GitHub 上添加一次公钥**，再把密钥复制到 MSYS2 即可两边通用（前面 `pacman -S git` 已自动附带 `openssh`，无需额外安装 `ssh`）。

1. **生成 SSH 密钥**（Windows 在 **Git Bash** 或 PowerShell 中运行；Linux 直接在终端运行；按提示一路回车使用默认路径即可，口令 passphrase 可留空或按需设置）：
   ```bash
   ssh-keygen -t ed25519 -C "you@example.com"
   ```
2. **查看并复制公钥**（注意文件名带 `.pub`；**切勿**把没有 `.pub` 的私钥 `id_ed25519` 发给他人或提交进 Git 仓库）：
   ```bash
   cat ~/.ssh/id_ed25519.pub
   ```
3. **将公钥添加到 GitHub**：登录 GitHub → 右上角头像 → `Settings` → `SSH and GPG keys` → `New SSH key`，标题任填（如 `My Laptop`），将整行 `ssh-ed25519 ...` 粘贴保存。
4. **测试 Windows 侧（或 Linux）SSH 连通性**（首次连接会询问是否信任主机指纹，输入 `yes` 回车）：
   ```bash
   ssh -T git@github.com
   ```
   看到 `Hi <你的用户名>! You've successfully authenticated, but GitHub does not provide shell access.` 即说明已打通。
5. **同步到 `MSYS2 UCRT64`（仅 Windows 需要）**：打开 `MSYS2 UCRT64`，把刚生成的一对密钥复制到 MSYS2 的 `~/.ssh/` 并同样测试。下面命令里的 `$USERPROFILE` 是 Windows 用户目录（如 `C:\Users\你的用户名`），`cygpath -u` 负责把它转换成 MSYS2 认得的 `/c/Users/...` 路径，因此不必手动改盘符：
   ```bash
   mkdir -p ~/.ssh && chmod 700 ~/.ssh
   cp "$(cygpath -u "$USERPROFILE")/.ssh/id_ed25519" \
      "$(cygpath -u "$USERPROFILE")/.ssh/id_ed25519.pub" ~/.ssh/
   chmod 600 ~/.ssh/id_ed25519
   ssh -T git@github.com
   ```
   两边都通过后，无论是 VS Code / Git Bash 还是 `MSYS2 UCRT64`，都可以直接使用 SSH 地址（`git@github.com:<用户名>/<仓库名>.git`）进行 `git clone` 和 `git push`。

> **校园网 22 端口超时排错**：如果 `ssh -T git@github.com` 长时间卡住或报 `Connection timed out` / `port 22: Connection refused`，通常是网络拦截了 22 端口。可在 `~/.ssh/config`（Windows 对应 `C:\Users\<用户名>\.ssh\config`，不存在时建议用 VS Code 新建，避免系统记事本自动保存成 `config.txt`）中加入以下配置改走 GitHub 官方 443 端口：
> ```text
> Host github.com
>     Hostname ssh.github.com
>     Port 443
>     User git
> ```
> Windows 若两边都要走 443，配置好 Windows 侧后，在 `MSYS2 UCRT64` 执行 `cp "$(cygpath -u "$USERPROFILE")/.ssh/config" ~/.ssh/` 同步即可。

工具全部跑通之后，就可以进入 [01. Bash 命令行与 Git 版本控制](01-bash-and-git.md)。
