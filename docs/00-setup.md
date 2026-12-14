# 00. 配置你的开发环境

在动手做 Lab 0 之前，我们需要先把电脑上的基础工具配好。这套实验不依赖任何外部 C++ 第三方库（不需要装 Boost、OpenSSL 之类的大包），请准备下列四项工具，以及 Bash、find、grep 和 sort。上传成果还需要一个 GitHub 账号。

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
- 编译和自测在本地完成。**交卷需要把实现上传到 GitHub**。已经在 Git Bash 或 VS Code 中配置好推送的同学可继续使用原环境，编译与运行测试仍在 MSYS2 UCRT64 中进行。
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

## 4. 取得课程代码并试运行

已经有课程仓库的同学，直接进入原有的 `test-lab`，不要覆盖已有作业。第一次做实验时，先进入一个放课程项目的目录，再克隆公开仓库。此处用 HTTPS 下载，交卷时会另设自己的 GitHub 远端。

```bash
git clone https://github.com/shadow-opt/test-lab.git test-lab && cd test-lab && git status
```

> **注意**　如果克隆或切换目录失败，请先停下。确认 `pwd` 显示课程目录，并且能看到 `CMakeLists.txt`、`scripts/` 和三个实验目录，再继续。后面以 `$` 开头的示例中，`$` 是终端提示符，无需输入。

确认工具版本都没问题后，我们用本课程仓库实际跑一遍编译，确保整套流程已经通畅。在刚进入的 `test-lab` 根目录依次执行两条命令。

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
- Windows 误选 Visual Studio、找不到构建工具或缓存目录不符时，用 `which cmake` 检查是否为 `/ucrt64/bin/cmake`。先确认在课程根目录，再选择一个**尚不存在**的目录试编译，例如 `cmake -S . -B build/check -G Ninja && cmake --build build/check`。脚本自测使用 `build/lab1/` 和 `build/gitlet/` 独立缓存，单独测试不要求另一个项目也能配置成功。

> ⚠️ **清理构建目录前先核对路径。** 如果旧缓存仍有问题，关闭正在运行的程序，用文件管理器把对应的旧构建目录改名保留，再重新配置。直接递归删除会连同误放的源码一起删除。

---

## 6. 准备 GitHub 交卷与 SSH

> 💡 **已经能向自己的 GitHub 仓库推送？** 沿用原来的终端、账号和认证方式，直接看[交卷指南](05-submit.md)。可以跳过重复配置，仍须上传实现。第一次使用 GitHub 的同学可以先在本地开始实验，在首次推送前完成下面的准备。

### 6.1 选定一个用于推送的终端

注册或登录自己的 GitHub 账号。下面以 SSH 推送为例。Linux 使用当前终端。Windows 可以只用 MSYS2 UCRT64。如果平时用 Git Bash 推送，仍可在那里操作同一份代码。需要 Git Bash 时再安装 [Git for Windows](https://git-scm.com/downloads/win)。

这两套 Windows 终端的主目录通常不同。在**实际推送的终端**里完成下面的验证即可。无需同步两个主目录，也无需把私钥复制到另一套环境。

### 6.2 核对提交署名

进入外层 `test-lab` 仓库，先查看当前署名。没有输出表示对应的值尚未配置。

```bash
git config --get user.name
git config --get user.email
```

已有正确署名就跳过。否则把下面的示例替换成自己的名字和邮箱，可以选择 GitHub 提供的 noreply 邮箱。提交历史会保留署名，姓名和邮箱不用于登录。

> 📌 **配置的影响范围**　下面的 `--local` 只改当前课程仓库已有的对应设置。若改用 `--global`，其他未单独设置署名的仓库也会受到影响。请勿在 `workspace/git_rescue` 里设置个人署名，那里已有练习身份。

```bash
git config --local user.name "你的名字"
git config --local user.email "你的提交邮箱"
```

### 6.3 配置和验证 SSH

1. 先运行 `ssh -T git@github.com`。首次连接时对照 [GitHub 官方主机指纹](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/githubs-ssh-key-fingerprints)，匹配才输入 `yes`。如果问候语包含你的账号并显示 `successfully authenticated`，可以跳到第 4 步。此时出现 `does not provide shell access` 或退出码 1 是正常现象。
2. 如果提示 `Permission denied (publickey)`，先检查自己是否已有可用的公钥。已有密钥请按原来的方式使用，只有首次配置且没有可用密钥时才需要新建。

   > ⚠️ **不要覆盖已有密钥。** 生成过程中如提示文件已存在，请回答 `n` 并停下。覆盖私钥可能导致其他服务无法登录。切勿把私钥、密钥口令、访问令牌或整个 `.ssh` 文件夹放进课程仓库。

   确认默认文件名没有被占用后，替换下面的邮箱再执行。建议为新密钥设置口令。

   ```bash
   ssh-keygen -t ed25519 -C "you@example.com"
   ```

3. 如果使用默认文件名，运行 `cat ~/.ssh/id_ed25519.pub`，只复制带 `.pub` 后缀的**公钥**内容。在 GitHub 的 `Settings → SSH and GPG keys → New SSH key` 添加认证公钥，随后再次执行第 1 步核对账号。
4. 登录成功只说明 GitHub 识别了你的账号。请继续按[交卷指南](05-submit.md)设置自己的远端并推送。

> ⚠️ **校园网连接超时**　若 22 端口不可用，可先试 `ssh -T -p 443 git@ssh.github.com`。同样先核对主机指纹。成功后在交卷指南的 `git remote add` 命令中改用 `ssh://git@ssh.github.com:443/你的用户名/你的仓库名.git` 即可。不要覆盖已有的 `~/.ssh/config`，其中可能还有其他服务器的配置。

现在可以进入 [01. Bash 命令行与 Git 版本控制](01-bash-and-git.md)。
