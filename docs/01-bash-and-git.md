# 01. Bash 命令行与 Git 版本控制

我们在日常写代码时，手边其实有非常强大的工具，但很多人只背过几条固定命令，稍微遇到点意外报错就只能到处复制粘贴。这一讲介绍两样你会贯穿整个编程生涯的工具：Bash 命令行与 Git 版本控制。

两部分的讲法都一样：不背命令清单，先搞清楚它们底层的运作方式。一旦看懂底层模型，命令长什么样、为什么那样写，你自己就能推出来。

---

# 第一部分：Shell 与 Bash 脚本

## 什么是 Shell

现在的电脑有漂亮的图形界面，点点鼠标能搞定 80% 的日常操作。但图形界面有一个根本限制：界面上没画出来的按钮你就点不到。想要把电脑上成百上千个小工具按自己的想法组合起来，就得回到文字界面——也就是 Shell。

你在屏幕上打开的黑色窗口叫终端（Terminal），真正负责读懂你敲进去的命令并运行程序的，是跑在终端里的 Shell。类 Unix 系统上有不少 Shell，本课程使用最常见的一种：Bourne Again SHell，简称 `bash`。

## 运行命令与 `$PATH`

打开终端，你会看到类似下面这样的提示符：

```console
student:~$
```

它告诉你当前登录在机器 `student` 上，正处在主目录 `~` 里，`$` 表示当前是普通用户。在这里敲一条命令，Shell 就会去执行它：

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

## 在目录间穿梭

Linux 和 macOS 用 `/` 分隔路径（文件系统根目录是 `/`），Windows 原生用 `\`（不过在 Git Bash 里同样可以直接用 `/`）。以 `/` 开头的路径是绝对路径，其余都是相对于当前工作目录（Current Working Directory，简称 CWD）的相对路径。在路径里，`.` 代表当前目录，`..` 代表上一级父目录。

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

其他每天都会用到的基础命令包括 `mkdir`（建目录，`mkdir -p a/b/c` 可以一次建多层）、`cp`（复制，复制目录加 `-r`）、`mv`（移动或重命名）、`rm`（删除，删目录加 `-r`，注意命令行删除不会进回收站）、`cat`（打印文件内容）以及 `head`/`tail`（看开头或结尾若干行）。记不住选项的时候不用瞎猜，运行 `命令 --help` 或 `man 命令`（按 `q` 退出）就能看到官方手册。

## 流、重定向与管道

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

真正让命令行威力倍增的是管道符 `|`。它把前一个程序的 `stdout` 直接接成后一个程序的 `stdin`。重定向和管道都是由 Shell 完成的，单个程序并不知道自己连在键盘、屏幕还是管道上，只管从输入流读、往输出流写。例如先列出根目录详情，再只取最后两行：

```console
student:~$ ls -l / | tail -n 2
drwxr-xr-x  14 root root 4096 Nov 10 08:00 usr
drwxr-xr-x  13 root root 4096 Nov 10 08:00 var
```

## 查找文件与处理文本

在写程序或排查日志时，最常见的组合需求是：先按文件名找出一批文件，再在这些文件的内容里筛选并提取出想要的字段。

按条件递归查找文件用 `find`：

```console
student:~$ find workspace/maze -type f -name "*.log"
workspace/maze/sector_a/app.log
workspace/maze/sector b/server log.log
```

这里 `-type f` 只保留普通文件（跳过目录），`-name "*.log"` 里的引号不能省——如果不加引号，Shell 会在启动 `find` 之前就试图把 `*.log` 展开成当前目录里已有的文件名。

现在我们想从这些 `.log` 文件的内容中找出包含 `SECRET_TOKEN:` 的行。按模式筛选文本的工具是 `grep`。你可能会顺手试着把它们用管道接起来：

```console
student:~$ find workspace/maze -type f -name "*.log" | grep "SECRET_TOKEN:"
```

敲完回车，屏幕上什么也没有！为什么？因为 `|` 把 `find` 的标准输出（也就是那两行**文件名路径字符串**）喂给了 `grep`。`grep` 只在 `"workspace/maze/sector_a/app.log"` 这两行路径文字里找 `SECRET_TOKEN:`，压根没有打开这两个文件读里面的内容！

要让 `grep` 真正打开文件搜索内容，必须把这些文件路径作为**命令行参数**传给 `grep`（相当于你手工敲 `grep -h "SECRET_TOKEN:" "文件1" "文件2"`）。

Unix 里有一个专门把标准输入转换成命令行参数的工具，叫 `xargs`。它从标准输入读入文字，按空白切分成一个个词，然后把这些词拼在后面命令的末尾运行。但如果你直接用 `xargs` 处理刚才那两个路径，立刻会踩到一个经典坑：

```console
student:~$ find workspace/maze -type f -name "*.log" | xargs grep -h "SECRET_TOKEN:"
grep: workspace/maze/sector: No such file or directory
grep: b/server: No such file or directory
grep: log.log: No such file or directory
```

因为 `xargs` 默认按空格切词，包含空格的路径 `workspace/maze/sector b/server log.log` 被劈成了三个根本不存在的文件名。

要安全处理含空格的路径，有两种标准做法：

- 最省心的是直接用 `find` 自带的 `-exec 命令 {} +`。`{}` 是占位符，末尾的 `+` 表示 `find` 会把找到的每个完整路径原封不动打包成参数传给 `grep`（不会按空格拆断，而且当目录里一个 `.log` 都没有时干脆不调用 `grep`）：
  ```console
  student:~$ find workspace/maze -type f -name "*.log" -exec grep -h "SECRET_TOKEN:" {} +
  [2026-03-10 09:10:00] INFO SECRET_TOKEN: phoenix-42   
  [2026-03-10 09:12:00] WARN SECRET_TOKEN: alpha-01
  [2026-03-10 09:15:00] INFO SECRET_TOKEN: phoenix-42
  ```
- 另一种常见写法是 `find ... -print0 | xargs -0 grep -h "SECRET_TOKEN:"`，让 `find` 用空字节 `\0` 代替换行/空格分隔路径，再让 `xargs -0` 按 `\0` 切分（不过在找不到任何文件时，部分系统上的 `xargs -0` 仍会无参数启动一次 `grep`，不如 `-exec ... {} +` 干净）。

上面命令里 `grep` 的 `-h` 选项表示只打印匹配到的行，不要在行首附上文件名。

接下来，我们想把每行里前面的日期和 `SECRET_TOKEN:` 去掉、清理掉多余空白，最后去重排序。顺着管道一步步看输入变成了什么：

1. 去掉可能来自 Windows 文件的回车符 `\r`：`tr -d '\r'`。`tr` 是按字符翻译或删除的工具，`-d` 表示删除指定字符（这里不用 `sed 's/\r$//'`，因为 macOS 自带的 `sed` 会把 `\r` 当成普通字母 `r` 误删掉）。
2. 用流编辑器 `sed` 逐行做查找替换（格式 `s/匹配模式/替换成/`）：
   - 第一条规则 `-e 's/.*SECRET_TOKEN:[[:space:]]*//'`：`.` 匹配任意字符，`.*` 匹配从行首到 `SECRET_TOKEN:` 之前的全部内容，`[[:space:]]*` 匹配紧跟其后的任意个空格或 Tab，全部替换为空（即删掉）。于是 `[2026-03-10 09:10:00] INFO SECRET_TOKEN: phoenix-42   ` 变成了 `phoenix-42   `。
   - 第二条规则 `-e 's/[[:space:]]*$//'`：`$` 表示行尾，这一条把行尾残留的空格删干净，得到 `phoenix-42`。
3. 去掉可能残留的空行：`grep -v '^$'`。在正则里 `^` 是行首、`$` 是行尾，`^$` 匹配空行；`-v` 表示反向匹配，也就是把空行扔掉、只保留非空行。
4. 排序并去重：`LC_ALL=C sort -u`。`sort` 负责按行排序，`-u`（unique）顺便合并重复行。为什么前面加一个 `LC_ALL=C`？假设提取出了 `Alpha`、`alpha`、`a-1`、`a_1`，不同操作系统的默认文字排序习惯并不一样（有些系统默认忽略大小写或标点，把 `Alpha` 和 `alpha` 混在一起排）。在单条命令前临时设置环境变量 `LC_ALL=C`，就是告诉 `sort` 按最原始的 ASCII 码表逐字节排序，确保每台机器排出的结果完全一致。

把它们连成一条完整的管道运行一遍：

```console
student:~$ find workspace/maze -type f -name "*.log" -exec grep -h "SECRET_TOKEN:" {} + \
>   | tr -d '\r' \
>   | sed -e 's/.*SECRET_TOKEN:[[:space:]]*//' -e 's/[[:space:]]*$//' \
>   | grep -v '^$' \
>   | LC_ALL=C sort -u
alpha-01
phoenix-42
```

## 编写 Bash 脚本

如果一套管道命令需要反复执行，或者需要接收参数和条件判断，就把它写进一个 `.sh` 脚本文件里。

Bash 是一门脚本语言，但它的语法和 C 有几处明显不同，刚上手时最容易踩的坑有三个：

1. 变量赋值等号两边不能有空格。写 `foo=bar` 是赋值，写 `foo = bar` 时 Shell 会以为你要运行一个叫 `foo` 的程序，并传给它 `=` 和 `bar` 两个参数。
2. 单引号和双引号不一样。单引号 `'...'` 原样保留里面的字符，不会展开变量；双引号 `"..."` 会展开 `$foo`，同时保护里面的空格不被拆分：
   ```bash
   foo=bar
   echo "$foo"   # 输出 bar
   echo '$foo'   # 输出 $foo
   ```
3. 特殊变量和退出码。脚本里 `$0` 是脚本名，`$1`、`$2` 是第一、第二个位置参数，`$#` 是参数个数，`$?` 是上一条命令的退出码（Exit Status）。在 Unix 约定里，`0` 表示成功，非 `0` 表示出错或未匹配（例如 `grep` 没找到任何匹配行时会返回 `1`）。

退出码可以直接和短路运算符 `&&`、`||` 配合使用：`cmd1 && cmd2` 仅在 `cmd1` 返回 `0` 时执行 `cmd2`；`cmd1 || cmd2` 仅在 `cmd1` 返回非 `0` 时执行 `cmd2`：

```console
student:~$ false || echo "previous command failed"
previous command failed
student:~$ true || echo "will not run"
```

来看一个完整的脚本开头模板：

```bash
#!/usr/bin/env bash
set -euo pipefail

if [ "$#" -ne 2 ]; then
    echo "Usage: $0 <target_dir> <output_file>" >&2
    exit 1
fi

TARGET_DIR="$1"
OUTPUT_FILE="$2"
```

逐行看懂里面的每个符号：

- `#!/usr/bin/env bash` 叫 Shebang，它告诉操作系统用 `PATH` 里找到的 `bash` 来运行这个脚本。给文件加上可执行权限（`chmod +x collect.sh`）后，就能直接用 `./collect.sh` 启动它。
- `set -euo pipefail` 是写可靠脚本的保护开关：`-e` 表示任一命令失败就立即停止脚本；`-u` 表示引用未定义变量时直接报错；`-o pipefail` 表示管道里只要有任何一段失败，整条管道都算失败。
- `[ "$#" -ne 2 ]` 中的 `-ne` 是 not equal（不等于），检查传入的参数个数是不是 2；`>&2` 把这句错误用法提示送到编号 2 的标准错误流 `stderr`。

开了 `pipefail` 之后，有一个细节要留意：前面说过，`grep` 在一行都没匹配到时会返回退出码 `1`。如果你的脚本扫描一个空目录或没有 `SECRET_TOKEN:` 的日志，直接跑 `grep` 会被 `pipefail` 当成出错而异常退出。想要让“没有匹配结果”正常生成一个空文件并以 `0` 退出，只需要用大括号 `{ ... || true; }` 把可能无匹配的命令编成一组、接住它的退出码即可（`true` 命令什么也不做，永远返回 `0`）：

```bash
{ find "$TARGET_DIR" -type f -name "*.log" -exec grep -h "SECRET_TOKEN:" {} + 2>/dev/null || true; } \
    | tr -d '\r' \
    | sed -e 's/.*SECRET_TOKEN:[[:space:]]*//' -e 's/[[:space:]]*$//' \
    | { grep -v '^$' || true; } \
    | LC_ALL=C sort -u > "$OUTPUT_FILE"
```

---

# 第二部分：Git 的数据模型与常用操作

版本控制系统用来记录一组文件和目录随时间的演变历史。哪怕你是一个人写作业，它也能让你随时回到半小时前还能编译通过的版本、同时尝试两种实现思路而不互相干扰；多人协作时，它更是合并各自改动和排查“这行代码是谁什么时候为了什么改的”的核心工具。

Git 是如今事实上的标准，但它的命令行接口名声并不算好——各种历史遗留的参数常常让人摸不着头脑。如果你从命令开始死记硬背，就会把 Git 当成一堆神秘咒语，一出错就只想把整个文件夹删掉重新克隆。

好消息是，Git 的接口虽然别扭，但它的底层数据模型非常干净漂亮。丑陋的接口只能死记，漂亮的设计却能真正理解。所以我们反过来，从 Git 的底层数据模型讲起，再看每条命令到底对这个模型做了什么操作。

## Git 的数据模型

### 快照、Blob 复用与有向无环图

Git 把一个目录的历史建模为一系列快照（Snapshot）。在 Git 术语里，一份文件的原始字节内容叫一个 `blob`，一个目录叫一个 `tree`（把名字映射到 `blob` 或子 `tree`）。

和“每次只存文件差异补丁”的思路不同，Git 每次提交都记录整个目录的完整快照，但并不把没改动的文件重复拷贝。每份文件内容会先算一个 40 位十六进制的 SHA-1 哈希值作为编号；如果 100 个文件里你只改了 `a.txt`，新的 Commit 只需要新建 `a.txt` 对应的新 Blob，其余 99 个未改动的文件直接指向原有的 Blob 即可：

![Git 快照模型与 Blob 复用](images/git-snapshots.svg)

怎么把不同时刻的快照串起来？实际开发中我们经常从某个节点分出两条分支并行开发，过一阵再把两条分支合并起来。所以 Git 把快照历史建模成一张有向无环图（DAG）。图里的每个节点叫一个 `commit`（提交），每个提交记录着指向它“父提交（parents）”的引用：普通提交有 1 个父提交，合并提交有 2 个父提交。Commit 一旦创建就是不可变的。

### 用伪代码看清整个底层模型

把 Git 的核心数据结构写成伪代码，其实短得惊人：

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

### 引用（References）与 `HEAD`

让人去记 `4515d17a167bdef0a91ee7d50d75b12c9c2652aa` 这样的哈希串显然不现实。Git 于是引入了“引用（Reference）”——给 Commit 哈希起的人类可读的名字。和不可变的对象不同，引用是可变的，可以随时更新指向新的 Commit：

```text
references = map<string, string>   // 例如 "main" -> "4515d17a..."
```

分支（Branch）的本质不过就是这样一条引用记录——在硬盘 `.git/refs/heads/` 下，它就是一个写着 40 位哈希的小文本文件。所以新建分支几乎瞬间完成，完全不会复制你的代码目录。除此之外，Git 用一个叫 `HEAD` 的特殊指针记录“你当前正站在哪条分支上”。

把提交节点、分支指针和 `HEAD` 画在一张图里，整个 Git 仓库的骨架就一目了然：

![Git 提交图、分支指针与 HEAD](images/git-dag-and-pointers.svg)

到这儿为止，Git 仓库的核心就全部讲完了：在硬盘 `.git/` 里，Git 存储的全部核心东西就是不可变的 `objects` 和可变的 `references`。你在终端敲的每一条 `git` 命令，本质上都是在往这张图里添加新对象，或者挪动某个指针。

## 三个工作区域与暂存区

在磁盘上编辑的文件和真正写入 `.git/` 的 Commit 快照之间，Git 还多了一层“暂存区（Staging Area，也叫 Index）”。

为什么不直接把工作区里所有改动一口气提交？因为开发时你经常顺手在代码里插了一堆临时调试打印，或者同时改了两个毫不相干的功能。有了暂存区，你可以精确挑选哪些文件的当前状态要进下一次提交：

![Git 的三个工作区域与命令流向](images/git-three-areas.svg)

## 常用命令如何操作模型

下面我们用一组连续的终端操作，把上面的图和日常命令一一对上号。

先初始化仓库并做第一次提交：

```console
$ mkdir demo && cd demo
$ git init -b main
Initialized empty Git repository in .../demo/.git/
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

### 分支、合并与冲突解决

创建一个新分支 `feature/shield` 并切换过去：

```console
$ git branch feature/shield
$ git switch feature/shield     # 旧版写法为 git checkout feature/shield
Switched to branch 'feature/shield'
```

`git branch` 只是在当前提交上贴了一个新指针；`git switch` 把 `HEAD` 改指到目标分支，并把工作区文件换成目标分支快照里的版本。

当 `main` 和 `feature/shield` 各自有了新提交，回到 `main` 执行 `git merge feature/shield` 时，Git 会先在图里找到两者的共同祖先（分叉点），再做三方合并。如果两个分支修改了同一个文件的同一块地方，Git 无法替你拍板，就会暂停合并并在文件里写入冲突标记：

```console
$ git switch main
$ git merge feature/shield
Auto-merging config.txt
CONFLICT (content): Merge conflict in config.txt
Automatic merge failed; fix conflicts and then commit the result.
```

打开 `config.txt`，你会看到类似下面的内容：

```text
<<<<<<< HEAD
MODE=production
=======
MODE=staging
SHIELD=enabled
>>>>>>> feature/shield
```

`<<<<<<< HEAD` 到 `=======` 之间是当前分支（`main`）的版本，`=======` 到 `>>>>>>> feature/shield` 之间是被合并分支的版本。解决冲突的步骤很固定：

1. 手动编辑 `config.txt`，留下你最终想要的内容，并把 `<<<<<<<`、`=======`、`>>>>>>>` 三行标记删干净。
2. 运行 `git add config.txt`，告诉 Git 这个文件的冲突已经解决。
3. 运行 `git commit`，生成一个同时拥有两个父提交的合并提交。

### 误用 `git reset --hard` 与用 `git reflog` 救回提交

假设你在 `main` 上刚提交了一个包含 `treasure.txt` 的提交，随后手滑敲了 `git reset --hard HEAD~1`。这里 `HEAD~1` 表示当前提交的父提交（往前退 1 步，`HEAD~2` 则是退 2 步），`--hard` 表示硬重置——连带把暂存区和工作区文件也强制覆写回父提交的状态。此时 `git log` 里看不到刚才的提交了，`treasure.txt` 也不见了：

```console
$ git reset --hard HEAD~1
HEAD is now at 7a1c2d0 Switch mode to production
$ ls
config.txt
```

回忆前面的数据模型：Commit 对象是不可变的！`git reset --hard HEAD~1` 只是把 `main` 指针往回挪了一格——刚才那个提交对象依然安静地躺在 `.git/objects` 里，只是没有分支指针再指向它，所以顺着 `HEAD` 往上找的 `git log` 看不到它。

好在 Git 在本地悄悄记了一本“指针移动流水账”，叫 `reflog`：

```console
$ git reflog
7a1c2d0 (HEAD -> main) HEAD@{0}: reset: moving to HEAD~1
9f4e8b1 HEAD@{1}: commit: Add secret treasure
7a1c2d0 (HEAD -> main) HEAD@{2}: commit: Switch mode to production
```

![git reset --hard 与 reflog 恢复提交示意图](images/git-reset-reflog.svg)

找到了！丢失提交的哈希是 `9f4e8b1`。先用 `git show 9f4e8b1` 确认里面确实是你要的文件，然后把它找回 `main`。

找回提交通常有两种手法：

- `git cherry-pick 9f4e8b1`：把 `9f4e8b1` 这一步做的改动提取出来，作为一个新提交重新应用到当前分支尖端。它不会丢弃 `reset` 之后你可能新做的其他提交，平时恢复单个提交最稳妥。
- `git reset --hard 9f4e8b1`：直接把 `main` 指针重新指回 `9f4e8b1` 本身。如果 `reset` 之后你还没做过别的新提交，它能原封不动恢复到之前的状态；但如果期间已经有了新工作，`--hard` 会把它们抹掉。

理解了底层那张图和指针之后，遇到任何 Git 状况，先停两秒问自己一句：“我现在想把哪几个指针挪到哪、或者新建一个什么样的 Commit？”答案往往立刻就清晰了。

现在可以打开 [lab0-bash-git/README.md](../lab0-bash-git/README.md) 动手完成 Lab 0。
