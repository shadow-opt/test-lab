# 01. Bash 和 Git

有人在五份日志里留下了十五条线索，其中有几条重复了。你得把它们找全，每条只留一份。下次换一批日志，最好也不用从头再找一遍。

先按 [Lab 0 题面](../lab0-bash-git/README.md)中的“准备练习目录”生成这批日志。读到“从命令到脚本”就可以动手做 Part A 了。后半讲的 Git 留到 Part B 再读。

## 只看一份日志

如果一共只有一份日志，我们大概会打开它，按 Ctrl+F，搜索 `SECRET_TOKEN:`。我们先在终端里做一次同样的事。

打开 Bash。Windows 下请用 `MSYS2 UCRT64`。如果你刚运行完初始化脚本，应该还在 `lab0-bash-git` 目录。用 `pwd` 看看自己的位置，再用 `ls` 看看这里有什么。下面的 `$` 是提示符，只输入它右边的部分。

```console
$ pwd
/home/student/test-lab/lab0-bash-git
$ ls workspace
git_rescue  maze
$ ls workspace/maze
archive  sector beta  sector_alpha  sector_gamma
```

你的目录前缀和显示顺序可能不同。`workspace/maze` 是从当前目录出发的**相对路径**。如果你已经用 `cd workspace` 进入了 `workspace`，再去找 `workspace/maze`，就相当于多走了一层。此时可以用 `cd ..` 回到上一层。`.` 表示当前目录。

以 `/` 开头的路径从根目录算起，叫**绝对路径**。比如 Windows 里的 `D:\courses\test-lab` 在 MSYS2 中写作 `/d/courses/test-lab`。后面用到 `~` 时，它表示你的主目录。

从 `lab0-bash-git` 出发，打开这份日志。

```bash
cat "workspace/maze/sector beta/sub dir/space name.log"
```

`cat` 会把文件的内容打印到终端。你应该能从几行普通日志中认出三行线索。换成下面的命令，看看还剩下哪三行。

```bash
grep "SECRET_TOKEN:" "workspace/maze/sector beta/sub dir/space name.log"
```

`grep` 的第一个参数是要找的模式，第二个参数是文件名。这里有个值得一试的小改动。去掉文件名两边的双引号，再运行一次。报错里出现了几个文件名？

Bash 按没有被引号保护的空白把命令分成几个词。于是 `grep` 收到的文件名依次是

```text
workspace/maze/sector
beta/sub
dir/space
name.log
```

这四个文件一个也没有。报错来自 `grep`，但把名字拆错的是启动它的 Bash。稍后把文件名换成变量时，你还会遇到一次同样的问题。

### 命令名也是文件名吗

输入 `grep`，Bash 通常会在环境变量 `$PATH` 列出的目录中找它。可以用 `echo "$PATH"` 看这张用冒号隔开的目录表，用 `which grep` 看找到了哪个程序。有些命令由 Bash 自己执行，试试 `type cd` 和 `type echo`。

当前目录通常不在 `$PATH` 里。等你写好 `collect.sh`，如果直接输入 `collect.sh` 得到 `command not found`，试着用 `./collect.sh`。有了那个斜杠，Bash 就知道要运行当前目录中的文件。还要记得用 `chmod +x collect.sh` 给脚本加上执行权限。

## 还有四份日志

我们已经会查一个文件。剩下的麻烦是文件散落在好几层目录里，甚至还有一份叫 `decoy.txt` 的文件，里面也写了 `SECRET_TOKEN:`。

先把目录里所有的普通文件列出来，再加一个限制，只看名字以 `.log` 结尾的文件。

```bash
find workspace/maze -type f
find workspace/maze -type f -name "*.log"
```

第二条命令应该找到五个文件。其中有一个就是刚刚打开过的 `space name.log`。`-type f` 排除了目录。这里给 `"*.log"` 加引号，是想把星号留给 `find` 去解释。否则 Bash 会先试着用**当前目录**里的文件名替换它。

把 `find` 的结果用管道符 `|` 交给 `grep`，会不会就能一次找齐所有线索？

```bash
find workspace/maze -type f -name "*.log" | grep "SECRET_TOKEN:"
```

结果一行也没有。先别改命令，想想 `grep` 读到了什么。

### 管道里究竟有什么

单独运行左半边，终端上会出现五行路径。用管道符 `|` 接上右半边后，原本要打印出来的五行文字就成了 `grep` 的输入。路径里当然没有 `SECRET_TOKEN:`。

有个办法能验证这个猜测。把要查的词换成 `space` 会怎么样？注意，`workspace` 里也有 `space`。如果你只想保留刚才那一条路径，试试更长一点的词。

```console
$ find workspace/maze -type f -name "*.log" | grep "space name"
workspace/maze/sector beta/sub dir/space name.log
```

既然 `grep` 能从管道读文字，下面两种写法就都能找出同一份日志里的三行线索。

```bash
log="workspace/maze/sector beta/sub dir/space name.log"
grep "SECRET_TOKEN:" "$log"
cat "$log" | grep "SECRET_TOKEN:"
```

第一次，`grep` 收到一个文件名，自己打开文件。第二次，打开文件的是 `cat`，`grep` 从管道里读到了文件的**内容**。赋值时 `=` 两边不能留空格。`"$log"` 会展开变量并保留路径里的空格，换成单引号 `'$log'`，传过去的就是美元符号和三个字母。

### 把路径交给 `grep`

我们想要的是第一种用法。要让 `find` 把找到的路径作为参数交给另一个命令，可以用它的 `-exec` 选项。先试一个能把收到的参数逐一打印出来的命令。

```bash
find workspace/maze -type f -name "*.log" -exec printf '<%s>\n' {} +
```

`printf` 每收到一个路径，就按 `<%s>\n` 的格式把它印在一对尖括号里，再换行。数一数有几对括号。带空格的那个文件名有没有被拆开？

`{}` 是 `find` 放文件名的位置，末尾的 `+` 让它把文件名分批传过去。现在把 `printf` 换成 `grep`。

```bash
find workspace/maze -type f -name "*.log" -exec grep "SECRET_TOKEN:" {} +
```

线索找到了，前面却多了一长串路径。给 `grep` 多个文件名时，它通常会告诉你每行来自哪个文件。做这道题只要内容，所以再加一个 `-h` 选项。

```bash
find workspace/maze -type f -name "*.log" -exec grep -h "SECRET_TOKEN:" {} +
```

默认练习目录有五份日志，每份三行线索。现在应该看到十五行。题面却说最后只有八行。先挑一行看看它有没有出现第二次。

接下来才是管道合适的用场。`sort` 读一行行文字，排好序再输出。`sort -u` 还会把相同的行合并。先用一个很小的输入验证这件事。

```console
$ printf 'pear\napple\npear\n' | sort -u
apple
pear
```

现在把这个例子的左半边换成前面找线索的命令，数数还有几行。要是多于八行，先看看文件名前缀还在不在。来自不同文件的同一条线索，加上路径之后就成了两个不同的字符串。

## 把结果留在文件里

到目前为止，所有输出都只出现在屏幕上。接下来要写文件了。

> ⚠️ **`>` 会先清空同名文件。** 下面的练习在临时目录里进行。在 Bash 里整段运行，括号内的命令失败就停止。结束后仍在原目录。

```bash
(
  set -e
  demo=$(mktemp -d)
  cd "$demo"
  printf 'pear\napple\npear\n' > fruit.txt
  sort -u < fruit.txt > sorted.txt
  cat sorted.txt
  printf 'plum\n' >> sorted.txt
  cat sorted.txt
)
```

两次 `cat` 之间多了一行 `plum`。`>>` 把新内容追加到末尾。换成 `>`，第二次就只能看到 `plum` 了。

这里的 `sort` 没有收到文件名参数。Bash 用 `<` 打开 `fruit.txt`，把它接到程序的**标准输入**（`stdin`，编号 0），再把**标准输出**（`stdout`，编号 1）接到 `sorted.txt` 上。管道连接的也是这两端。

报错另有去处，叫**标准错误**（`stderr`，编号 2）。所以你用 `>` 保存了结果，终端上仍然可能有一条 `No such file or directory`。要把报错单独存起来可以用 `2> err.txt`，它同样会覆盖同名文件。

能不能省掉 `sorted.txt`，直接写 `sort -u < fruit.txt > fruit.txt`？

这样做连一行水果名都留不住。等 `sort` 开始读的时候，Bash 早就打开了输出文件，把同一个 `fruit.txt` 清空了。写脚本时，给输出单独选一个文件名。

### 从命令到脚本

下面是另一条调用脚本的命令。只看它的参数就好，练习目录里没有 `May logs`。

```console
$ ./collect.sh "May logs" "all tokens.txt"
```

在脚本里，`$0` 是脚本名，`$1` 是 `May logs`，`$2` 是 `all tokens.txt`，`$#` 是参数个数 2。回想第一次调用 `grep` 时的四个文件名。这里引用路径时仍然需要双引号。

下面的开头可以放进 `collect.sh`。第一行告诉系统用 Bash 运行脚本。先检查参数，再打开输出文件，这样即使把输入目录拼错了，也有机会保住上次的结果。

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

# 在这里接着写
exit 1
```

`-ne` 表示不相等，`-d` 检查目录，`!` 取反。`>&2` 把提示送往标准错误。最后的 `exit 1` 只是占位，写完自己的部分就去掉它。

有个很容易漏掉的测试。假设所有日志都查过了，确实没有一条线索。下面两行在普通交互式 Bash 里会打印什么？

```console
$ printf 'nothing here\n' | grep 'SECRET_TOKEN:'
$ echo "$?"
1
```

`$?` 是上一条命令的退出码。`grep` 用 1 表示没有匹配项。对 `collect.sh` 来说，没找到线索也是一次成功的查找，题目要求生成空文件并返回 0。默认情况下管道取最后一条命令的退出码。如果启用了 `pipefail`，记得再试一次空输入。

现在去做 [Part A](../lab0-bash-git/README.md)。先试默认目录，再试一个带空格的目录。回到这一讲时，请仍从 `lab0-bash-git/` 开始。

## Git 里有两份同名的文件

设想你刚改完 `collect.sh`，运行 `git add collect.sh`，又发现自己忘了处理空目录。你改完这处，按了保存，随即执行 `git commit`。刚补上的几行会跟着提交吗？

这个问题可以拿两行文字试出来。我们另建一个小仓库，让 Git 自己告诉我们它保存了什么。

> 以下练习只在新建的临时目录里写文件。整段运行即可。`--local` 只给练习仓库设置署名，不会改动其他项目。`--global` 会影响其他未单独设置署名的仓库。提交课程作业时请用[自己的署名](00-setup.md)。

```bash
(
  set -e
  demo=$(mktemp -d)
  cd "$demo"
  git init -q -b main
  git config --local user.name "Practice Student"
  git config --local user.email "student@example.local"
  printf 'first version\n' > a.txt
  git add a.txt
  printf 'second version\n' > a.txt
  git status --short
  git commit -qm "Save a.txt"
  cat a.txt
  git show HEAD:a.txt
  git status --short
)
```

这段命令中有两次 `git status --short`。把两次状态和中间读到的文件内容放在一起看。

```text
AM a.txt
second version
first version
 M a.txt
```

`git status --short` 在文件名前留了两列。第一列拿准备提交的版本（暂存区）和上一次提交比较。第二列拿你正在编辑的文件（工作区）和暂存区比较。

所以第一行的 `A` 和 `M` 能同时出现。`a.txt` 是第一次加入暂存区的文件，还没提交，你又改过它了。

接下来的两行解释了开头的问题。`cat a.txt` 打印你用编辑器能看到的内容。`git show HEAD:a.txt` 打印刚提交的内容，这里的 `HEAD` 代表刚完成的那次提交。提交以后，工作区仍然保留第二版，Git 记录下来的却是第一版。

![工作区、暂存区和版本库](images/git-three-areas.svg)

点一下保存，改的是**工作区**。`git add` 把这一刻的版本放进**暂存区**。`git commit` 根据暂存区建立一次提交。最后一行左边的 `A` 消失了，因为暂存区和新提交已经一致。右边的 `M` 留了下来，因为磁盘上的内容仍然和暂存的版本不同。

如果想把刚补上的几行也交上去，该把第二次 `git add` 放在哪两条命令之间？试着改一改上面的练习，再看最后一次 `git status --short` 还有没有输出。

### 一次提交里有多少个文件

再添一份 `b.txt`。第一次提交包含两个文件，第二次只改了 `a.txt`。从第二次提交还能取出 `b.txt` 吗？

![两个提交共用同一份 b.txt](images/git-snapshots.svg)

看图中两个方框的第二行。它们都记着 `b.txt`，而且右边的编号相同。Git 给一份文件内容起的名字叫 **blob**。目录里每个名字对应哪个 blob 或子目录，则记在 **tree** 里。一次提交（commit）记下最上层的 tree、作者、提交说明和父提交等信息。这样每次提交都能还原当时的完整快照，没变的内容还可以复用。

图中省略了大部分编号。用 SHA-1 的仓库里，完整的对象 ID 有 40 个十六进制字符。我们马上就要用其中一个编号把文件找回来。

## 消失的 `treasure.txt`

接下来直接做 [Part B](../lab0-bash-git/README.md)。从 `lab0-bash-git/` 出发，先单独运行下面这行。如果你已经在 `workspace/git_rescue/` 里，只运行 `git rev-parse --show-toplevel` 核对位置，不用再 `cd` 一次。

```bash
cd workspace/git_rescue && git rev-parse --show-toplevel
```

> **先核对目录。** 输出必须以 `workspace/git_rescue` 结尾。用 `git status` 确认当前分支是 `main`，再继续。这个仓库有自己的 `.git` 和练习署名，和外面交作业用的仓库各有各的提交历史。

刚初始化的仓库里有哪些提交？用下面两条命令看看。

```bash
git status
git log --oneline --graph --all
```

忽略编号和左右次序，你会看到三条提交说明。

```text
Switch mode to production
Enable shield on feature branch
Initial commit
```

题面却说有人提交过 `Add secret treasure`。我们连 `--all` 都加了，为什么还找不到？

`main` 和 `feature/shield` 是两个分支名。每个名字记着一个提交 ID。`HEAD` 在这里指向我们当前检出的分支 `main`。`git log --all` 从各个分支等引用出发，沿着提交里的父提交记录往回找。从这两条分支出发，最后都会走到 `Initial commit`。

现在假设有人在 `main` 上又提交了一次，随后把 `main` 移回它原来指向的位置。新提交知道自己的父提交是谁。父提交却没有一张孩子的名单。从 `main` 往回走，当然就找不到刚才那个孩子了。

### 换一个起点

`git reflog` 能告诉你本地的 `HEAD` 先前去过哪里。看看你自己的输出里有没有像这样的两行。下面的 ID 只是示例。

```text
7a1c2d0 HEAD@{0}: reset: moving to HEAD~1
9f4e8b1 HEAD@{1}: commit: Add secret treasure
```

`HEAD~1` 表示沿第一个父提交往回走一步。初始化脚本已经在这个独立仓库里模拟过重置，不用再做一次。

> ⚠️ **`git reset --hard` 可能丢掉未提交的修改。** reflog 能帮你找曾经提交过的版本，找不回只在编辑器里保存过的内容。它的记录也会过期。

![分支退回以后，reflog 里仍能找到先前的提交](images/git-reset-reflog.svg)

现在我们有了另一个起点。用 `git show <提交ID>` 看那次提交到底改了什么。尖括号和里面的文字一起换成你查到的编号。找到 `treasure.txt` 以后，用 `git cherry-pick <提交ID>` 把那次改动应用到当前分支。用 `git log --oneline` 看看 `main` 现在多了什么。

### 两边的修改都要保留一点

在合并之前，先比较这三次查看文件的结果。

```bash
git show main:config.txt
git show feature/shield:config.txt
git show "$(git merge-base main feature/shield):config.txt"
```

前两条沿用 `git show HEAD:a.txt` 的写法，把冒号前面的部分换成分支名。第三条中的 `$(...)` 让 Bash 先运行括号里的命令，把输出的公共祖先 ID 放到冒号前面。把三份文件里都一样的 `APP` 那一行略去，剩下的内容是

```text
共同祖先          main               feature/shield
MODE=dev          MODE=production    MODE=staging
                                     SHIELD=enabled
```

如果只看右边两列，你知道 `MODE` 不同。把左边那列也摆出来，才看得出两个人都改了它。Git 知道两个版本各自改了什么，却不知道你打算用哪种模式。

在 `main` 上执行 `git merge feature/shield`。这次出现 `CONFLICT` 正是预期的结果。打开 `config.txt`，在默认的冲突格式下你会看到

```text
APP=gitlet-lab
<<<<<<< HEAD
MODE=production
=======
MODE=staging
SHIELD=enabled
>>>>>>> feature/shield
```

从 `<<<<<<< HEAD` 到 `=======` 是你当前分支的内容，下面是另一条分支的内容。按题面要求编辑文件，去掉标记。`git add config.txt` 这次仍然是把你选定的版本放进暂存区，同时也告诉 Git 这个冲突解决了。最后用 `git commit --no-edit` 接受默认的合并说明。

![合并提交有两条指向父提交的边](images/git-dag-and-pointers.svg)

图中 `C0` 是初始提交。`main` 上先改成生产模式（`C1`），再找回 `treasure.txt`（`C2`）。另一条分支从 `C0` 出发启用了护盾（`C3`）。`C4` 是刚才的合并提交。用 `git log --oneline --graph --all` 看自己的图。从最新提交出发，有几条路能走回最初那一次提交？如果只把文件改对就提交，没做合并，图上又会少哪条边？

沿着箭头往回走，永远不会回到出发点。我们把这样的图叫作有向无环图（DAG）。到 Gitlet 的选做部分，你会亲自写一个程序，在这样的图里找出上面 `git merge-base` 找到的那次提交。

现在你在 `workspace/git_rescue`。回到 [Lab 0 的自测和交卷部分](../lab0-bash-git/README.md)，按说明回到课程根目录。用题面给出的脚本把练习历史导出为 `git_rescue.bundle`，和作业一起提交。

## 常用的文件命令

`ls -la` 会列出隐藏条目和权限。第一列开头的 `d` 表示目录，`-` 表示普通文件。后面的三组 `rwx` 分别是所有者、所属组、其他人的读、写、执行权限。忘了某个选项时可以试试 `命令 --help`。Linux 下也可以用 `man 命令` 查手册，按 `q` 退出。

| 操作 | 命令 |
| --- | --- |
| 创建目录 | `mkdir`，一次建多层用 `mkdir -p a/b/c` |
| 看文件开头或结尾 | `head`、`tail` |
| 复制、移动或改名 | `cp` 复制文件，`cp -r` 复制目录，`mv` 移动或改名 |
| 删除 | `rm` 删除文件，`rm -r` 递归删除目录 |

> ⚠️ `cp` 和 `mv` 可能覆盖同名文件。`rm` 删除的内容通常不会进回收站。做 Lab 0 不需要手动删除练习目录。
