# 00. 配置你的开发环境

如果已经有开发环境，从第 3 节开始核对版本，再按第 4 节编译。第一次在课程仓库提交前，按第 6.2 节看一眼署名。已经能向自己的 GitHub 仓库推送的同学可以跳过第 6.3 节。

第一次使用命令行时，可以把编辑器和终端并排打开。编辑器里保存的是源文件。在终端里输入一行命令，按回车，负责解释这行文字的程序就会运行相应的工具。这里用的解释程序叫 Bash。下文的编译、测试和提交命令都在 Bash 里运行。Windows 上怎样打开它，见第 2 节。

本课程用 Bash、find、grep、sort 和以下工具。交卷还需要一个 GitHub 账号。项目不依赖第三方 C++ 库。

- 支持 C++17 的编译器（GCC 9+ 或 Clang 10+）
- CMake 3.16 或更高版本
- Git 2.28 或更高版本
- Python 3.10 或更高版本

## 1. 选择编辑器

用你习惯的编辑器打开整个 `test-lab` 目录。如果还没选好，可以用 [Visual Studio Code](https://code.visualstudio.com/)，按需安装 `C/C++` 扩展。Linux 下也可以用 `CMake Tools`。

Windows 下，以下步骤把编辑和编译分开。你可以在 VS Code 里改文件，在 `MSYS2 UCRT64` 窗口中编译和自测。VS Code 默认打开的 PowerShell 可能找不到这里安装的工具。遇到头文件标红时，先看看 UCRT64 中的编译结果。

## 2. 安装工具

### Windows（使用 MSYS2）

MSYS2 提供 Bash。它自带的 `pacman` 负责下载、安装和更新软件包。如果电脑里已有 MSYS2，下面的更新会作用于这套安装中的其他软件包。工具齐全时可以直接去第 3 节。

1. 前往 [msys2.org](https://www.msys2.org/) 下载安装 MSYS2（安装路径建议保留默认的 `C:\msys64`）。
2. 安装完成后，在开始菜单里会多出几个名字相近的快捷方式。编译和自测请打开 **`MSYS2 UCRT64`**。如果打开的是 `MSYS` 或 `MINGW64`，待会儿可能找不到刚装的编译器。
3. 打开 `MSYS2 UCRT64`，先更新 MSYS2。
   ```bash
   pacman -Syu
   ```
   如果更新中途提示关闭窗口，照做即可。重新打开 `MSYS2 UCRT64`，再运行一次 `pacman -Syu` 完成剩下的更新。
4. 安装 Git、G++、CMake、Ninja 和 Python。Ninja 会按 CMake 生成的规则编译项目。
   ```bash
   pacman -S --needed git mingw-w64-ucrt-x86_64-gcc mingw-w64-ucrt-x86_64-cmake mingw-w64-ucrt-x86_64-ninja mingw-w64-ucrt-x86_64-python
   ```
   不用另外安装官网 Python，也不用手动去改 Windows 的环境变量 `PATH`。

在 UCRT64 里，`D:\courses\test-lab` 写成 `/d/courses/test-lab`。例如要进入这个目录，输入 `cd /d/courses/test-lab`。

#### 已经装过 Git for Windows 怎么办

可以继续用原来的 Git Bash 或 VS Code 推送代码。Git Bash 提供 Git 和常用的命令行工具，编译时还需要 `g++`、CMake 等工具。按本讲安装后，请在 UCRT64 里运行编译和自测命令。

Git for Windows 和 MSYS2 可以共存，不要手动混用两套工具的 `PATH`。两边的主目录通常不同。前者的 Git 全局配置一般在 `C:\Users\<用户名>\.gitconfig`，后者的 `$HOME` 默认在 MSYS2 安装目录下的 `home/<用户名>`。如果换了终端后找不到原来的 Git 署名或 SSH 密钥，可以先检查当前终端用的是哪份配置。

```bash
echo "$HOME"
which git
which python3
git config --show-origin --get user.name
git config --show-origin --get user.email
```

在 PowerShell 里可以用 `where.exe git` 查找 Git。无需为了交卷把密钥复制到另一个主目录。

### Linux（Ubuntu / Debian）

如果还缺编译器或其他工具，可以用系统的包管理器安装。

```bash
sudo apt update
sudo apt install -y build-essential cmake git python3
```

`build-essential` 包含 `gcc`、`g++` 和 `make`。如果已经装好这些工具，直接检查版本即可。

## 3. 检查安装是否生效

打开做实验用的终端，逐条运行以下命令。以 `$` 开头的行是要输入的命令，`$` 本身不用输入。使用 Clang 的同学把第一条换成 `clang++ --version`。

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

版本不必和示例完全一致，达到本讲开头列出的最低版本即可。出现 `command not found` 时，先看第 5 节。

## 4. 取得课程代码并试运行

已经有课程仓库的同学，直接进入原有的 `test-lab`，不要覆盖已有作业。第一次做实验时，先进入一个放课程项目的目录，再克隆公开仓库。此处用 HTTPS 下载，交卷时会另设自己的 GitHub 远端。

```bash
git clone https://github.com/shadow-opt/test-lab.git test-lab && cd test-lab && git status
```

`git clone` 在当前目录下新建 `test-lab`，`cd` 进入它。`&&` 表示上一条命令成功才执行下一条。若克隆或切换目录失败，请先核对位置，保留原有的同名目录。

后文把含有 `CMakeLists.txt`、`scripts/` 和三个实验目录的这一层称为**课程根目录**。`pwd` 显示当前目录的完整路径，`ls` 列出这里的文件和子目录。新开终端后，先用 `cd` 回到这一层，再运行从根目录开始的命令。

先试编译课程提供的代码。第一条命令让 CMake 从当前目录（`-S .`）读取项目配置，把生成的文件放进 `build/`（`-B build`）。第二条命令才开始编译。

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

Windows 上使用 Ninja 时，进度通常显示为 `[1/13]`，生成的程序带 `.exe` 后缀。Linux 上使用 Make 时，进度一般显示为百分比。还没开始写作业时，这一步也应该能成功。

接着运行 Lab 1 的公开测试。

```console
$ python3 scripts/run_tests.py --lab lab1
...
[FAIL] Warrior armor reduces damage with minimum of 1
...
================ FINAL SUMMARY ================
  [ FAIL  ] Lab 1: C++ Core & OOP
```

如果你看到了具体测试名和 `[FAIL]`，说明测试程序已经运行了。此时 `Warrior` 等类还有待实现的方法，测试失败符合预期。如果在编译或启动程序时就报错，请先解决环境问题。

## 5. 常见环境问题

**找不到命令（`command not found`）**　Windows 下先看开始菜单中打开的是不是 `MSYS2 UCRT64`。名字相近的 `MSYS` 可能找不到刚安装的编译器。Linux 下请确认依赖已安装，再重新打开终端。

**Bash 报 `$'\r': command not found`**　Windows 编辑器可能用 `CRLF` 保存了脚本，Bash 会把行尾多出的 `\r` 当成命令的一部分。在 VS Code 右下角把 `CRLF` 切换成 `LF`，重新保存。

**CMake 选了 Visual Studio、找不到构建工具或提示缓存目录不匹配**　Windows 下用 `which cmake` 检查是否为 `/ucrt64/bin/cmake`。确认在课程根目录后，选择一个尚不存在的目录试编译。例如 `build/check` 还不存在时，可以运行

```bash
cmake -S . -B build/check -G Ninja && cmake --build build/check
```

自测脚本分别使用 `build/lab1/` 和 `build/gitlet/`。单独测试其中一个项目时，另一个项目的构建错误不会影响它。

如果新目录能编译，旧目录仍然报错，可以先关闭正在运行的程序，核对路径后把旧构建目录改名保留，再重新配置。**递归删除目录会连同放在里面的源码一起删除。**

## 6. 准备 GitHub 交卷与 SSH

实验可以在本机完成，交卷还需要把实现推送到自己的 GitHub 仓库。如果你平时已经在用 SSH 或 HTTPS 推送，沿用原来的方式即可。

`git commit` 把选好的文件版本保存在本地仓库，同时记录作者的名字和邮箱。`git push` 把提交发给远端仓库。前一步用的是 Git 署名，后一步需要 GitHub 确认账号有写入权限。改了署名，登录的账号不会跟着变。

### 6.1 选定一个用于推送的终端

注册或登录自己的 GitHub 账号。下面以 SSH 推送为例。Linux 使用当前终端。Windows 可以只用 MSYS2 UCRT64。如果平时用 Git Bash 推送，仍可在那里操作同一份代码。需要 Git Bash 时再安装 [Git for Windows](https://git-scm.com/downloads/win)。

这两套 Windows 终端的主目录通常不同。如果你在 UCRT64 里编译，在 Git Bash 里提交和推送，就在 Git Bash 里配置署名和验证 SSH。无需同步两个主目录，也无需把私钥复制到另一套环境。

### 6.2 核对提交署名

在你平常运行 `git commit` 的终端中，进入外层 `test-lab` 仓库，查看 Git 准备用谁的名字和邮箱提交。没有输出的那一项还没配置。

```bash
git config --get user.name
git config --get user.email
```

假设小林的 GitHub 用户名是 `lin-dev`，提交时署名 `Lin`。GitHub 能把这次提交算到小林的账号下吗？要看第二行输出的邮箱。GitHub 用提交中的作者邮箱关联账号。第一行的名字会显示在提交记录里，填 GitHub 用户名、姓名或常用昵称都可以。

打开 GitHub 的 [Settings → Emails](https://github.com/settings/emails)。可以用账号下已验证的邮箱。**能读到提交历史的人也能看到这个地址。** 如果不想公开私人邮箱，勾选 `Keep my email addresses private`，复制页面上给你的完整 `noreply` 地址，包括 `@` 前面的数字和加号（如果有）。网页上的隐私设置不会改动本机 Git 的配置。

如果两项输出都合适，跳过下面的设置。第一次在自己的电脑上用 Git，可以把名字和邮箱设成默认值。替换引号中的内容，只运行需要设置的那一行。

```bash
git config --global user.name "你的 GitHub 用户名或昵称"
git config --global user.email "从 GitHub 复制的提交邮箱"
```

`--global` 会改写当前用户的默认值，其他沿用默认值的仓库也会受到影响。如果你已有工作用的署名，只想在课程里用另一套，把上面两行的 `--global` 换成 `--local`。仓库里已有的本地设置优先于全局设置。Lab 0 的 `workspace/git_rescue` 有自己的练习署名，不用改。

再运行一次本节开头的两条命令，确认结果。如果改了默认值，输出却没变，可以用 `git config --show-origin --get user.email` 查看邮箱来自哪个文件。修改配置只影响以后的提交。

### 6.3 配置和验证 SSH

SSH 可以用一对密钥验证身份。公钥交给 GitHub，私钥留在推送用的电脑上。下面先检查当前终端能否用已有配置登录，再决定是否需要新建密钥。

1. 先运行 `ssh -T git@github.com`。首次连接时对照 [GitHub 官方主机指纹](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/githubs-ssh-key-fingerprints)，匹配才输入 `yes`。如果问候语包含你的账号并显示 `successfully authenticated`，可以跳到第 4 步。此时出现 `does not provide shell access` 或退出码 1 是正常现象。
2. 如果提示 `Permission denied (publickey)`，先检查自己是否已有可用的公钥。已有密钥请按原来的方式使用，只有首次配置且没有可用密钥时才需要新建。

   **不要覆盖已有密钥。** 生成过程中如提示文件已存在，请回答 `n` 并停下。覆盖私钥可能导致其他服务无法登录。切勿把私钥、密钥口令、访问令牌或整个 `.ssh` 文件夹放进课程仓库。

   确认默认文件名没有被占用后再执行。`-C` 后面是帮助你辨认密钥的备注，可以写电脑名，不必填邮箱。建议为新密钥设置口令。

   ```bash
   ssh-keygen -t ed25519 -C "my-laptop"
   ```

3. 如果使用默认文件名，运行 `cat ~/.ssh/id_ed25519.pub`，只复制带 `.pub` 后缀的**公钥**内容。在 GitHub 的 `Settings → SSH and GPG keys → New SSH key` 添加认证公钥，随后再次执行第 1 步核对账号。
4. 登录成功只说明 GitHub 识别了你的账号。请继续按[交卷指南](05-submit.md)设置自己的远端并推送。

若 22 端口不可用，可先试 `ssh -T -p 443 git@ssh.github.com`。同样先核对主机指纹。成功后在交卷指南的 `git remote add` 命令中改用 `ssh://git@ssh.github.com:443/你的用户名/你的仓库名.git` 即可。不要覆盖已有的 `~/.ssh/config`，其中可能还有其他服务器的配置。

接下来打开 [Lab 0](../lab0-bash-git/README.md)，先生成练习目录，再读[第 01 讲](01-bash-and-git.md)。
