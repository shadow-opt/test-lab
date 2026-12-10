# 01. Bash 命令行与 Git 版本控制

我们在日常写代码时，手边其实有非常强大的工具，但很多人只背过几条固定命令，稍微遇到点意外报错就只能到处复制粘贴。这一讲介绍两样你会贯穿整个编程生涯的工具：Bash 命令行与 Git 版本控制。

两部分的讲法都一样：不背命令清单，先搞清楚它们底层的运作方式。一旦看懂底层模型，命令长什么样、为什么那样写，你自己就能推出来。本讲篇幅较长，建议分两段阅读：看完第一部分后直接做 Lab 0 的 Part A，再读第二部分完成 Part B。

---

## 第一部分：Shell 与 Bash 脚本

### 什么是 Shell

现在的电脑有漂亮的图形界面，点点鼠标能搞定 80% 的日常操作。但图形界面有一个根本限制：界面上没画出来的按钮你就点不到。想要把电脑上成百上千个小工具按自己的想法组合起来，就得回到文字界面——也就是 Shell。

你在屏幕上打开的黑色窗口叫终端（Terminal），真正负责读懂你敲进去的命令并运行程序的，是跑在终端里的 Shell。类 Unix 系统上有不少 Shell，本课程使用最常见朴素的一种：Bourne Again SHell，简称 `bash`。

### 运行命令与 `$PATH`

打开终端，你会看到类似下面这样的提示符：

```console
student:~$
```

它告诉你当前登录用户是 `student`，正处在主目录 `~` 里，`$` 表示当前是普通用户。在这里敲一条命令，Shell 就会去执行它：

```console
student:~$ date
Mon Nov 30 09:15:22 CST 2026
student:~$ echo hello
hello
```

在第二条命令里，Shell 按空白字符把整行拆开，把第一个词 `echo` 当作要执行的程序名，把后面的 `hello` 当作参数传给它。正因为 Shell 默认按空格拆分参数，只要参数本身包含空格（比如一个叫 `My Logs` 的文件夹），就必须用引号包起来，或者用反斜杠转义空格：

```console
student:~$ echo "My Logs"
My Logs
student:~$ echo My\ Logs
My Logs
```

Shell 怎么知道 `date` 和 `echo` 这两个程序藏在硬盘的哪个目录里？它查的是环境变量 `$PATH`。`$PATH` 里存着一串用冒号分隔的目录，每次你输入一个命令名，Shell 就按顺序去这些目录里找同名的可执行文件。你可以用 `which` 看看它到底找到了哪一个：

```console
student:~$ echo $PATH
/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
student:~$ which echo
/usr/bin/echo
student:~$ /usr/bin/echo hello
hello
```

像最后一行那样直接给出程序的完整路径，就会绕过 `$PATH` 直接执行那个文件。后面你编译出 `./gitlet` 或写完 `./collect.sh` 后，前面加的 `./` 也是这个道理——当前目录通常不在 `$PATH` 里，所以要显式告诉 Shell “运行当前目录下的这个文件”。

### 在目录间穿梭

Linux 用 `/` 分隔路径（文件系统根目录是 `/`），Windows 原生用 `\`（不过在 `MSYS2 UCRT64` 终端里同样直接用 `/`，盘符写成小写路径，比如 `D:\code` 写作 `/d/code`）。以 `/` 开头的路径是绝对路径，其余都是相对于当前工作目录（Current Working Directory，简称 CWD）的相对路径。在路径里，`.` 代表当前目录，`..` 代表上一级父目录。

用 `pwd` 可以查看当前在哪，用 `cd` 切换目录，用 `ls` 看目录里有什么：

```console
student:~$ pwd
/home/student
student:~$ cd /home
student:/home$ pwd
/home
student:/home$ cd ..
student:/$ pwd
/
student:/$ cd ~
student:~$ ls -la
drwxr-xr-x 4 student student 4096 Nov 30 09:10 .
drwxr-xr-x 3 root    root    4096 Nov 30 08:00 ..
-rw-r--r-- 1 student student  220 Nov 30 08:00 .bashrc
drwxr-xr-x 2 student student 4096 Nov 30 09:10 project
```

大多数命令都接受以 `-` 开头的选项来改变行为。比如 `ls -la` 里的 `-a` 会把以 `.` 开头的隐藏文件也列出来（像 `.bashrc`、`.git`、`.gitlet` 默认都不显示），`-l` 会列出详细信息：行首的 `d` 表示目录，`-` 表示普通文件；后面三组 `rwx` 分别表示文件所有者、所属用户组和其他人的读（`r`）、写（`w`）、执行（`x`）权限。

其他每天都会用到的基础命令包括 `mkdir`（建目录，`mkdir -p a/b/c` 可以一次建多层）、`cp`（复制，复制目录加 `-r`）、`mv`（移动或重命名）、`rm`（删除，删目录加 `-r`，注意命令行删除不会进回收站）、`cat`（打印文件内容）以及 `head`/`tail`（看开头或结尾若干行）。记不住选项的时候不用瞎猜，运行 `命令 --help`（Linux 下也常用 `man 命令`，按 `q` 退出）就能看到官方说明。

### 流、重定向与管道

在 Shell 里，每个程序启动时都默认连着三条带编号的数据流：

- 编号 `0`：标准输入（`stdin`），默认来自你的键盘。
- 编号 `1`：标准输出（`stdout`），程序的正常输出，默认打印到屏幕。
- 编号 `2`：标准错误（`stderr`），程序的报错信息，默认也打印到屏幕。

我们可以用重定向符号把这三条流改接到文件上：

- `> 文件`：把编号 `1` 的标准输出写入文件；如果文件已存在，会先清空原有内容再覆盖。
- `>> 文件`：同样写入标准输出，但追加到文件末尾，保留原有内容。
- `< 文件`：把文件内容接到编号 `0` 的标准输入，让原本从键盘读数据的程序改成从该文件读取。
- `2> 文件`：把编号 `2` 的标准错误单独写入文件（前面的 `2` 就是 `stderr` 的编号）。

实际跑几条命令就能看清它们的区别：

```console
student:~$ echo hello > hello.txt
student:~$ echo world >> hello.txt
student:~$ cat hello.txt
hello
world
student:~$ cat < hello.txt
hello
world
student:~$ ls no_such_file 2> err.txt
student:~$ cat err.txt
ls: cannot access 'no_such_file': No such file or directory
```

解释一下上面倒数第四行的 `cat < hello.txt`：`cat` 如果不给文件名参数，就会从标准输入读取内容再原样打印出来，`< hello.txt` 把 `hello.txt` 接到了 `cat` 的标准输入上。而最后两行演示了 `2>`：错误信息没有打印在屏幕上，而是被存进了 `err.txt`。如果根本不想保留报错信息，可以把它重定向到系统自带的黑洞设备 `/dev/null`：`cmd 2>/dev/null`（写入 `/dev/null` 的一切内容都会被静默丢弃）。

真正让命令行组合能力大幅提升的是管道符 `|`。它把前一个程序的 `stdout` 直接接成后一个程序的 `stdin`。重定向和管道都是由 Shell 完成的，单个程序并不知道自己连在键盘、屏幕还是管道上，只管从输入流读、往输出流写。例如先列出根目录详情，再只取最后两行：

```console
student:~$ ls -l / | tail -n 2
drwxr-xr-x  14 root root 4096 Nov 10 08:00 usr
drwxr-xr-x  13 root root 4096 Nov 10 08:00 var
```

### 查找文件与筛选排序

在写程序或排查日志时，最常用的操作就是：先按文件名找出一批文件，再从这些文件的内容里筛出想要的行并整理去重。

按条件递归查找文件用 `find`：

```console
student:~$ find workspace/maze -type f -name "*.log"
workspace/maze/sector_a/app.log
workspace/maze/sector b/server log.log
```

这里 `-type f` 表示只保留普通文件（跳过目录），`-name "*.log"` 里的引号不能省——如果不加引号，Shell 会在启动 `find` 之前就试图把 `*.log` 展开成当前目录里已有的文件名。

现在我们想从这些 `.log` 文件的内容中找出包含 `SECRET_TOKEN:` 的行。按关键词筛选文本的工具是 `grep`。你可能会顺手试着把它们用管道接起来：

```console
student:~$ find workspace/maze -type f -name "*.log" | grep "SECRET_TOKEN:"
```

敲完回车，屏幕上什么也没有！为什么？因为 `|` 把 `find` 的标准输出（也就是那两行文件路径文字）喂给了 `grep`。`grep` 只在 `"workspace/maze/sector_a/app.log"` 这两行路径文字里找 `SECRET_TOKEN:`，压根没有打开这两个文件读里面的内容！

要让 `grep` 真正打开找到的每一个文件去搜索内容，直接用 `find` 自带的 `-exec 命令 {} +`：

```console
student:~$ find workspace/maze -type f -name "*.log" -exec grep -h "SECRET_TOKEN:" {} +
SECRET_TOKEN:phoenix-42
SECRET_TOKEN:alpha-01
SECRET_TOKEN:phoenix-42
```

这里 `{}` 是占位符，末尾的 `+` 表示 `find` 会把找到的所有文件路径安全地拼在命令末尾一次性传给 `grep`。它的好处很明显：哪怕目录或文件名里带有空格（比如上面的 `sector b/server log.log`），`find` 也会把完整路径作为一个整体参数传过去，不会按空格拆碎；而且当目录里一个 `.log` 都没有时，它干脆不启动 `grep`。`grep` 的 `-h` 选项表示只打印匹配到的行，不要在行首附上文件名。

如果把上面的输出结果再用管道交给 `sort -u`（`-u` 表示去重，来自 unique），就能把重复的线索行合并，并按字母顺序排好：

```console
student:~$ find workspace/maze -type f -name "*.log" -exec grep -h "SECRET_TOKEN:" {} + | sort -u
SECRET_TOKEN:alpha-01
SECRET_TOKEN:phoenix-42
```

### 编写 Bash 脚本

如果一条命令需要反复执行，或者需要接收外部参数，就把它写进一个 `.sh` 脚本文件里。

写 Bash 脚本时，有四点最容易出错的地方提前记住：

1. 变量赋值等号两边不能有空格。写 `foo=bar` 是赋值；如果写成 `foo = bar`，Shell 会以为你要运行一个叫 `foo` 的程序，并传给它 `=` 和 `bar` 两个参数。
2. 单引号和双引号不一样。单引号 `'...'` 原样保留里面的字符，不会展开变量；双引号 `"..."` 会展开 `$foo`，同时保护路径里的空格不被拆开：
   ```bash
   foo=bar
   echo "$foo"   # 输出 bar
   echo '$foo'   # 输出 $foo
   ```
3. 位置参数。脚本里 `$0` 是脚本名，`$1`、`$2` 分别是传入的第一、第二个参数，`$#` 是参数个数。
4. 退出码（Exit Status）。每个命令结束时都会返回一个整数给 Shell，放在特殊变量 `$?` 里：`0` 表示成功，非 `0` 表示失败或未匹配（比如 `grep` 一行都没找到时会返回 `1`）。在条件判断里可以直接写 `[ "$#" -ne 2 ]`（`-ne` 是 not equal，不等于）检查参数个数，再通过 `exit 1` 让脚本带着错误码提前退出。

把前面的命令装进脚本，一个简洁清晰的 `collect.sh` 骨架只需要十几行：

```bash
#!/usr/bin/env bash

if [ "$#" -ne 2 ]; then
    echo "Usage: $0 <target_dir> <output_file>" >&2
    exit 1
fi

TARGET_DIR="$1"
OUTPUT_FILE="$2"

if [ ! -d "$TARGET_DIR" ]; then
    echo "Target directory does not exist: $TARGET_DIR" >&2
    exit 1
fi

find "$TARGET_DIR" -type f -name "*.log" -exec grep -h "SECRET_TOKEN:" {} + \
    | sort -u > "$OUTPUT_FILE"
```

解释一下里面的几处细节：第一行 `#!/usr/bin/env bash` 叫 Shebang，告诉操作系统用 `PATH` 里找到的 `bash` 来运行这份文件；`>&2` 把错误提示送到编号 2 的标准错误流 `stderr`；先用 `[ ! -d "$TARGET_DIR" ]` 检查目标目录是否存在，能避免拼错目录名时把已有输出文件误清空却还返回 `0`；最后两行之间用反斜杠 `\` 把一条长管道折成两行方便阅读。

另外，脚本里不要顺手在 `find` 后面加 `2>/dev/null`，这样遇到目录权限或文件读取故障时，错误信息会正常留在终端里方便排查。如果目录里一个 `.log` 都没有、或者里面压根没出现 `SECRET_TOKEN:`，`grep` 不会输出任何行，后面的 `sort -u > "$OUTPUT_FILE"` 会自然生成一个空输出文件并以退出码 `0` 正常结束。

写好脚本后，用 `chmod +x collect.sh` 给它加上可执行权限，就可以直接运行 `./collect.sh workspace/maze tokens.txt` 了。

---

## 第二部分：Git 的数据模型与常用操作

版本控制系统用来记录一组文件和目录随时间的演变历史。哪怕你是一个人写作业，它也能让你随时回到半小时前还能编译通过的版本、同时尝试两种实现思路而不互相干扰；多人协作时，它更是合并各自改动和排查“这行代码是谁什么时候为了什么改的”的核心工具。

Git 是如今事实上的标准，但它的命令行接口名声并不算好——各种历史遗留的参数常常让人摸不着头脑。如果你从命令开始死记硬背，就会把 Git 当成一堆神秘咒语，一出错就只想把整个文件夹删掉重新克隆。

好消息是，Git 的接口虽然别扭，但它的底层数据模型非常干净漂亮。丑陋的接口只能死记，漂亮的设计却能真正理解。所以我们反过来，从 Git 的底层数据模型讲起，再看每条命令到底对这个模型做了什么操作。

### Git 的数据模型

#### 快照、Blob 复用与有向无环图

Git 把一个目录的历史建模为一系列快照（Snapshot）。在 Git 术语里，一份文件的原始字节内容叫一个 `blob`，一个目录叫一个 `tree`（把名字映射到 `blob` 或子 `tree`）。

和“每次只存文件差异补丁”的思路不同，Git 每次提交都记录整个目录的完整快照，但并不把没改动的文件重复拷贝。每份文件内容会先算一个 40 位十六进制的 SHA-1 哈希值作为唯一指纹（内容完全一致时指纹相同，改动任意字节指纹就会变化，第 03 讲还会具体用到）；如果 100 个文件里你只改了 `a.txt`，新的 Commit 只需要新建 `a.txt` 对应的新 Blob，其余 99 个未改动的文件直接指向原有的 Blob 即可：

![Git 快照模型与 Blob 复用](images/git-snapshots.svg)

怎么把不同时刻的快照串起来？实际开发中我们经常从某个节点分出两条分支并行开发，过一阵再把两条分支合并起来。所以 Git 把快照历史建模成一张有向无环图（DAG，即每条指向父提交的边都有明确方向、且不会绕回起点的图）。图里的每个节点叫一个 `commit`（提交），每个提交记录着指向它“父提交（parents）”的引用：普通提交有 1 个父提交，合并提交有 2 个父提交。Commit 一旦创建就是不可变的。

#### 用伪代码看清整个底层模型

把 Git 的核心数据结构写成伪代码，其实非常简短（`map<K, V>` 表示“键到值的映射表”，类似字典）：

```text
// 文件是一串原始字节
type blob = array<byte>

// 目录把名字映射到文件或子目录
type tree = map<string, tree | blob>

// 提交包含父提交列表、元信息和顶层快照
type commit = struct {
    parents: array<string>
    author: string
    message: string
    snapshot: tree
}

type object = blob | tree | commit
```

在 Git 的对象库里，所有 `blob`、`tree`、`commit` 都通过自身内容的 SHA-1 哈希来寻址：

```text
objects = map<string, object>

def store(obj):
    id = sha1(obj)
    objects[id] = obj

def load(id):
    return objects[id]
```

#### 引用（References）与 `HEAD`

让人去记 `4515d17a167bdef0a91ee7d50d75b12c9c2652aa` 这样的哈希串显然不现实。Git 于是引入了“引用（Reference）”——给 Commit 哈希起的人类可读的名字。和不可变的对象不同，引用是可变的，可以随时更新指向新的 Commit：

```text
references = map<string, string>   // 例如 "main" -> "4515d17a..."
```

分支（Branch）的本质不过就是这样一条引用记录——在硬盘 `.git/refs/heads/` 下，它就是一个写着 40 位哈希的小文本文件。所以新建分支几乎瞬间完成，完全不会复制你的代码目录。除此之外，Git 用一个叫 `HEAD` 的特殊指针记录“你当前正站在哪条分支上”。

把提交节点、分支指针和 `HEAD` 画在一张图里，整个 Git 仓库的骨架就一目了然：

![Git 提交图、分支指针与 HEAD](images/git-dag-and-pointers.svg)

到这儿为止，Git 仓库的核心就全部讲完了：在硬盘 `.git/` 里，Git 存储的全部核心东西就是不可变的 `objects` 和可变的 `references`。你在终端敲的每一条 `git` 命令，本质上都是在往这张图里添加新对象，或者挪动某个指针。

### 三个工作区域与暂存区

在磁盘上编辑的文件和真正写入 `.git/` 的 Commit 快照之间，Git 还多了一层“暂存区（Staging Area，也叫 Index）”。

为什么不直接把工作区里所有改动一口气提交？因为开发时你经常顺手在代码里插了一堆临时调试打印，或者同时改了两个毫不相干的功能。有了暂存区，你可以精确挑选哪些文件的当前状态要进下一次提交：

![Git 的三个工作区域与命令流向](images/git-three-areas.svg)

### 首次提交前的 Git 身份配置

在创建任何 Commit 之前，Git 需要把“提交作者的名字和邮箱”写入 Commit 元数据（也就是前面伪代码里的 `author` 字段）。如果在新终端（包括刚装好的 `MSYS2 UCRT64`）里还没有配过身份，执行 `git commit` 会直接报错 `Author identity unknown`。

动手之前先分清三个容易混淆的概念：

1. **提交身份（`user.name` / `user.email`）**：只是记录在本地每个 Commit 里的署名信息，**不是** GitHub 登录账号，也不涉及密码、SSH 密钥或 Token（那些属于与远端服务器通信时的**远程认证**）。
2. **仓库级配置（`--local`，默认）**：保存在当前仓库的 `.git/config` 中，只影响这一个仓库，优先级高于全局配置（会覆盖全局身份在该仓库中的继承）。
3. **全局配置（`--global`）**：保存在当前终端的 `$HOME/.gitconfig` 中，对该终端下所有未单独配置身份的仓库生效。Windows 上如果你同时装有 Git for Windows 和 MSYS2，两者的 `$HOME` 默认不同，全局配置彼此独立。

下面演练中我们会先在临时 `demo` 仓库里用**仓库级配置**写入练习身份（不会改动你的全局配置）；如果你希望以后在本终端新建的仓库默认使用自己的名字和邮箱，再自行运行 `git config --global user.name "Your Name"` 和 `git config --global user.email "you@example.com"` 即可。随时可以用 `git config --list --show-origin` 查看当前生效的配置来自哪份文件。

> 提示：稍后做 Lab 0 时，初始化脚本也会仅为 `workspace/git_rescue` 这一个练习仓库设置仓库级匿名身份 `Student <student@cpp-gitlet.local>`，既不改动你的全局配置，也能避免在练习仓库里遗漏配置或泄露个人信息。

### 常用命令如何操作模型

下面是一组**可直接照着完整敲一遍**的连续终端操作，用来把上面的数据模型和日常命令一一对上号（示例输出里的提交哈希仅作示意，你本机生成的哈希会有所不同；中文系统下 Git 可能输出中文提示，含义完全相同）。

先在一个临时目录初始化仓库、设置本仓库练习身份并做第一次提交（示例中的 `/tmp/git_demo` 位于课程仓库外部，避免仓库嵌套；Windows 的 `MSYS2 UCRT64` 里 `/tmp/git_demo` 实际保存在 `<MSYS2安装目录>\tmp\git_demo`，如果想直接在资源管理器或 VS Code 里打开，也可以改成自己方便找到的外部目录，例如 `/d/courses/git_demo`）：

```console
$ rm -rf /tmp/git_demo && mkdir -p /tmp/git_demo && cd /tmp/git_demo
$ git init -b main
Initialized empty Git repository in /tmp/git_demo/.git/
$ git config user.name "Practice Student"
$ git config user.email "student@example.local"
$ echo "hello, git" > hello.txt
$ git add hello.txt
$ git status
On branch main

No commits yet

Changes to be committed:
        new file:   hello.txt

$ git commit -m "Initial commit"
[main (root-commit) 4515d17] Initial commit
 1 file changed, 1 insertion(+)
```

执行 `git add` 把 `hello.txt` 放进暂存区；执行 `git commit` 创建了一个新的 Commit 对象，并把 `main` 指针向前推进到它。我们可以用 `git log --oneline --graph --all` 把提交图画在终端里：

```console
$ echo "second line" >> hello.txt
$ git add hello.txt
$ git commit -m "Add second line"
[main 35f60a8] Add second line
$ git log --oneline --graph --all
* 35f60a8 (HEAD -> main) Add second line
* 4515d17 Initial commit
```

输出里的 `(HEAD -> main)` 直接把指针关系画在了屏幕上：`HEAD` 指向 `main`，`main` 指向 `35f60a8`。

#### 分支、合并与冲突解决

接着在同一个 `/tmp/git_demo` 仓库里用 `printf`（支持 `\n` 一次写入多行）准备一份 `config.txt`，再创建一个新分支 `feature/shield` 并切换过去：

```console
$ printf "APP=gitlet-lab\nMODE=dev\n" > config.txt
$ git add config.txt && git commit -m "Add base config"
$ git branch feature/shield
$ git switch feature/shield     # 旧版写法为 git checkout feature/shield
Switched to branch 'feature/shield'
```

`git branch` 只是在当前提交上贴了一个新指针；`git switch` 把 `HEAD` 改指到目标分支，并把工作区文件换成目标分支快照里的版本。

现在让 `feature/shield` 和 `main` 各自修改 `config.txt` 并提交，制造出两条分叉的历史：

```console
$ printf "APP=gitlet-lab\nMODE=staging\nSHIELD=enabled\n" > config.txt
$ git add config.txt && git commit -m "Enable shield on feature branch"
$ git switch main
Switched to branch 'main'
$ printf "APP=gitlet-lab\nMODE=production\n" > config.txt
$ git add config.txt && git commit -m "Switch mode to production"
```

此时 `main` 和 `feature/shield` 从共同祖先分叉，并且都改了 `config.txt` 的同一处。在 `main` 上执行 `git merge feature/shield` 时，Git 会先找到两者的共同祖先再做三方合并；由于两侧修改了同一位置，Git 无法替你拍板，就会暂停合并并在文件里写入冲突标记：

```console
$ git merge feature/shield
Auto-merging config.txt
CONFLICT (content): Merge conflict in config.txt
Automatic merge failed; fix conflicts and then commit the result.
```

运行 `cat config.txt`（或在编辑器里打开该文件；如果把练习目录建在普通盘符下，也可以在 VS Code 里通过“打开文件夹”直接编辑），你会看到类似下面的内容：

```text
APP=gitlet-lab
<<<<<<< HEAD
MODE=production
=======
MODE=staging
SHIELD=enabled
>>>>>>> feature/shield
```

`<<<<<<< HEAD` 到 `=======` 之间是当前分支（`main`）的版本，`=======` 到 `>>>>>>> feature/shield` 之间是被合并分支的版本。解决冲突的步骤很固定：

1. 编辑 `config.txt`，留下你最终想要的内容（例如保留 `APP=gitlet-lab`、`MODE=production`、`SHIELD=enabled`），并把 `<<<<<<<`、`=======`、`>>>>>>>` 三行标记删干净。在临时练习目录里，也可以直接用一条命令覆写：
   ```bash
   printf "APP=gitlet-lab\nMODE=production\nSHIELD=enabled\n" > config.txt
   ```
2. 运行 `git add config.txt`，告诉 Git 这个文件的冲突已经解决。
3. 运行 `git commit --no-edit`（直接使用 Git 生成的默认合并说明，避免弹出终端编辑器），生成一个同时拥有两个父提交的合并提交。

#### 误用 `git reset --hard` 与用 `git reflog` 救回提交

继续在同一个仓库里体验一次“误删提交再救回”（也可以只阅读理解，稍后在 Lab 0 中实战）：先在 `main` 上提交一个包含 `treasure.txt` 的提交，再故意敲一次 `git reset --hard HEAD~1`。这里 `HEAD~1` 表示当前提交的父提交（往前退 1 步，`HEAD~2` 则是退 2 步），`--hard` 表示硬重置——连带把暂存区和工作区文件也强制覆写回父提交的状态。此时 `git log` 里看不到刚才的提交了，`treasure.txt` 也不见了：

```console
$ echo "TREASURE_KEY=DEMO" > treasure.txt
$ git add treasure.txt && git commit -m "Add secret treasure"
$ git reset --hard HEAD~1
HEAD is now at 7a1c2d0 Merge branch 'feature/shield'
$ ls
config.txt  hello.txt
```

回忆前面的数据模型：Commit 对象是不可变的！`git reset --hard HEAD~1` 只是把 `main` 指针往回挪了一格——刚才那个提交对象依然安静地躺在 `.git/objects` 里，只是没有分支指针再指向它，所以顺着 `HEAD` 往上找的 `git log` 看不到它。

好在 Git 在本地悄悄记了一本“指针移动流水账”，叫 `reflog`（以下哈希为示意，请以你本机 `git reflog` 输出为准）：

```console
$ git reflog
7a1c2d0 (HEAD -> main) HEAD@{0}: reset: moving to HEAD~1
9f4e8b1 HEAD@{1}: commit: Add secret treasure
7a1c2d0 (HEAD -> main) HEAD@{2}: commit (merge): Merge branch 'feature/shield'
```

![git reset --hard 与 reflog 恢复提交示意图](images/git-reset-reflog.svg)

找到了！丢失提交的哈希是 `9f4e8b1`。先用 `git show 9f4e8b1` 确认里面确实是你要的文件，然后把它找回 `main`。

找回提交通常有两种手法：

- `git cherry-pick 9f4e8b1`：把 `9f4e8b1` 这一步做的改动提取出来，作为一个新提交重新应用到当前分支尖端。它不会丢弃 `reset` 之后你可能新做的其他提交，平时恢复单个提交最稳妥。
- `git reset --hard 9f4e8b1`：直接把 `main` 指针重新指回 `9f4e8b1` 本身。如果 `reset` 之后你还没做过别的新提交，它能原封不动恢复到之前的状态；但如果期间已经有了新工作，`--hard` 会把它们抹掉。

理解了底层那张图和指针之后，遇到任何 Git 状况，先停两秒问自己一句：“我现在想把哪几个指针挪到哪、或者新建一个什么样的 Commit？”答案往往立刻就清晰了。

现在可以打开 [lab0-bash-git/README.md](../lab0-bash-git/README.md) 动手完成 Lab 0。
