# 01. Bash 和 Git

Lab 0 的第一部分要求从一批日志里找出带有 `SECRET_TOKEN:` 的行。文件分散在不同的目录里，某些行会出现好几次。最后要交一个脚本，运行它的人只需指定输入目录和输出文件，不必预先知道有几份日志，也不必列出它们的名字。

在编辑器里搜索一个目录时，通常要填三个地方。一个是目录，一个是文件名的范围，还有一个是要找的内容。Bash 允许我们把这几件事分开做。这样，少找到一行时，可以先检查文件清单，再检查搜索结果。下面的例子都使用 [Lab 0](../lab0-bash-git/README.md) 的同一批文件。请先按题面中的“准备练习目录”生成文件。

## 在一个文件里查找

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

`cat` 逐字输出这个文件的内容。默认生成的文件一共七行。其中一行记录了启动时间，另一行写着 `SECRET_TOKEN:amber-phoenix-45`。我们要保留后者。即使下一批日志里没有 `amber-phoenix-45` 这个名字，用来识别这一行的 `SECRET_TOKEN:` 仍然相同。

`grep` 读入一行，检查其中有没有指定的模式，有就输出整行，然后读下一行。下面的命令在刚才的文件中查找 `SECRET_TOKEN:`。

```bash
grep "SECRET_TOKEN:" "workspace/maze/sector beta/sub dir/space name.log"
```

七行中留下了三行，顺序和原文件相同。

```text
SECRET_TOKEN:amber-phoenix-45
SECRET_TOKEN:velvet-phoenix-13
SECRET_TOKEN:obsidian-phoenix-30
```

命令名后面传给程序的各项叫作参数。这里 `grep` 的第一个参数是要找的模式，第二个参数是文件名。文件名外面的一对引号由 Bash 处理。去掉这对引号再运行一次，原来能打开的文件会变成四条报错。

Bash 按没有被引号保护的空白把命令分成几个词。于是 `grep` 收到的文件名依次是

```text
workspace/maze/sector
beta/sub
dir/space
name.log
```

报错恰好对应这四个名字。等到 `grep` 开始执行时，它只知道自己收到了四个文件名，已经无从判断哪几个空格原来属于路径。文件名中的斜杠不影响分词，所以 `beta/sub` 仍在一起。

可以用 `printf` 直接观察这一步。格式串 `'<%s>\n'` 要求把一个参数印在一对尖括号里，再换一行。后面的参数有几个，格式串就用几次。

```console
$ printf '<%s>\n' sector beta "sub dir" "space name.log"
<sector>
<beta>
<sub dir>
<space name.log>
```

把第一对单引号里的内容也算进去，这次 `printf` 一共收到五个参数。单引号保留了反斜杠，因而 `printf` 能读到 `\n`，把它解释为换行。双引号也能保护空格，区别在于 Bash 还会在双引号中展开变量。下文用到 `"$log"` 时可以再对照这个例子。

### Bash 如何找到程序

输入 `grep`，Bash 通常会在环境变量 `$PATH` 列出的目录中找它。可以用 `echo "$PATH"` 看这张用冒号隔开的目录表，用 `which grep` 看找到了哪个程序。有些命令由 Bash 自己执行，试试 `type cd` 和 `type echo`。

当前目录通常不在 `$PATH` 里。等你写好 `collect.sh`，如果直接输入 `collect.sh` 得到 `command not found`，试着用 `./collect.sh`。有了那个斜杠，Bash 就知道要运行当前目录中的文件。还要记得用 `chmod +x collect.sh` 给脚本加上执行权限。

## 选择要读的文件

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

在这批日志上，终端没有输出。

### 管道传送的内容

单独运行左半边，终端上会出现五行路径。用管道符 `|` 接上右半边后，原本要打印出来的五行文字就成了 `grep` 的输入。路径里当然没有 `SECRET_TOKEN:`。

把模式换成 `space`，五条路径反而都会留下，因为它们都以 `workspace` 开头。改用 `space name` 后才只剩下一条。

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

![上方的 grep 从标准输入读路径，下方的 grep 把路径当作文件名参数](images/bash-find-grep.svg)

图中只画了两条路径，省去了相同的目录前缀。上面一行的 `\n` 表示换行。下面一行的一对引号表示一个参数的边界，引号本身没有传给 `grep`。文件名里有几个空格都不影响这个边界。

还有一个区别可以从输出里直接看出来。`backup.log` 和 `space name.log` 里各有一行 `SECRET_TOKEN:velvet-phoenix-13`。保留路径时，两行的开头不同。去掉路径以后，两行逐字相同。先去重、再删掉路径，反而会在最后的结果里留下两条一样的线索。

`sort` 读一行行文字，排好序再输出。`sort -u` 还会把相同的行合并。先用一个很小的输入验证这件事。

```console
$ printf 'pear\napple\npear\n' | sort -u
apple
pear
```

现在把这个例子的左半边换成前面找线索的命令，数数还有几行。要是多于八行，先看看文件名前缀还在不在。来自不同文件的同一条线索，加上路径之后就成了两个不同的字符串。

## 把结果留在文件里

到目前为止，所有输出都只出现在屏幕上。接下来要写文件了。

**`>` 会先清空同名文件。** 下面用 `mktemp -d` 新建一个临时目录。`$(...)` 会把命令打印的目录名放到等号右边，因而 `cd "$demo"` 进入的是刚刚创建的目录。请连同最外层括号一起运行。括号内的命令在另一个 Bash 环境里执行，`set -e` 让这组命令在出错时停止。结束后，原终端仍在原目录。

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

如果把输入和输出都写成 `fruit.txt`，Bash 先打开输入文件，再按 `>` 的要求清空同一个文件。等 `sort` 开始读时，文件已经空了。因此，脚本的输出应当另选一个文件名。

### 从命令到脚本

现在回到 [Part A](../lab0-bash-git/README.md)。在 `lab0-bash-git/` 下新建 `collect.sh`，把刚才在终端里试过的命令写进去。脚本和终端里那条命令有一个区别。测试时输入目录和输出文件由调用者指定，文件名里也可能有空格。下面只用来说明调用方式，练习目录里没有 `May logs`。

```console
$ ./collect.sh "May logs" "all tokens.txt"
```

在脚本里，`$0` 是脚本名，`$1` 是 `May logs`，`$2` 是 `all tokens.txt`，`$#` 是参数个数 2。回想第一次调用 `grep` 时的四个文件名。这里引用路径时仍然需要双引号。

脚本可以按下面的方式读取参数。第一行告诉系统用 Bash 执行文件。`if` 后面的命令用退出码表示判断结果，0 表示条件成立。`[` 在这里是一个检查条件的命令，和后面的参数之间要留空格。两处检查都在写输出文件之前，输入目录拼错时就能保住上次的结果。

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

### 空结果和退出码

有两种输入都应该得到一个空文件。一种是目录里完全没有日志，另一种是有日志，里面却没有匹配行。这两种情形实际执行的命令不同。可以先在交互式 Bash 里看一眼第二种情形。

```console
$ printf 'nothing here\n' | grep 'SECRET_TOKEN:'
$ echo "$?"
1
```

`$?` 是上一条命令的退出码。`grep` 用 1 表示没有匹配项。对 `collect.sh` 来说，没找到线索也是一次成功的查找，题目要求生成空文件并返回 0。在 Bash 的默认设置下，管道的退出码由最后一个命令决定。给上面的命令再接一个 `sort`，可以观察这一区别。

```console
$ printf 'nothing here\n' | grep 'SECRET_TOKEN:' | sort -u
$ echo "$?"
0
```

两次运行中，`grep` 都没有找到匹配行。第二次的 0 表示 `sort` 正常处理了空输入。如果你改过 Bash 判断管道是否成功的设置，结果可能不同。检查脚本时，除了看文件内容，也要在调用脚本后立即查看 `$?`。再执行一条 `cat`，它就变成了 `cat` 的退出码。

在第一种情形下，`find` 没有可以传给 `-exec` 的参数，因此一次也不会启动 `grep`。管道另一端的 `sort` 仍会启动。它从标准输入读到文件结束，什么也不输出。只要输出的重定向写在这条管道末端，Bash 就已经创建了空文件。第二种情形下 `grep` 确实运行了，却没有选中任何行。用 `find -exec … {} +` 时，子命令失败还会反映在 `find` 的退出码里。

写完脚本以后，在 `lab0-bash-git/` 下运行 `chmod +x collect.sh`，再按题面检查默认目录的八行输出。接下来仍在这里运行下面这组检查。先在新目录中试空输入，再加入一份不含线索的日志。把输出文件放在输入目录外面，避免把脚本上一次的输出也当成输入。

```bash
(
  set -e
  d=$(mktemp -d)
  mkdir "$d/empty logs"
  ./collect.sh "$d/empty logs" "$d/result.txt"
  wc -c < "$d/result.txt"
  printf 'ordinary line\n' > "$d/empty logs/a.log"
  ./collect.sh "$d/empty logs" "$d/result.txt"
  wc -c < "$d/result.txt"
)
```

`wc -c` 数的是字节数。正常情况下会打印两个 0。如果脚本没有创建文件，Bash 在处理 `<` 时就会报错。如果只看到一个 0，先检查有日志却没有匹配行时的退出码。也不要把所有错误一律改成成功。输出目录不存在时，使用脚本的人需要知道文件没有写出来。

### 如果日志里还记了时间和设备名

调试电机时，两块驱动板可能报出同一个编号。假设采集程序还重复写入了一行。先看这三行，想一想哪些信息应该出现在结果里。

```text
[10:03] motor-2 SECRET_TOKEN:amber-beacon-17
[10:04] motor-3 SECRET_TOKEN:amber-beacon-17
[10:03] motor-2 SECRET_TOKEN:amber-beacon-17
```

如果只留下编号，就看不出两块板都报过这条消息。题目要求按整行去重，第一行和第三行只留一份，第二行也要保留。在 `lab0-bash-git/` 里试一下。

```bash
(
  set -e
  d=$(mktemp -d)
  mkdir "$d/robot logs"
  printf '%s\n' '[10:03] motor-2 SECRET_TOKEN:amber-beacon-17' \
    '[10:04] motor-3 SECRET_TOKEN:amber-beacon-17' \
    '[10:03] motor-2 SECRET_TOKEN:amber-beacon-17' > "$d/robot logs/driver.log"
  ./collect.sh "$d/robot logs" "$d/result.txt"
  cat "$d/result.txt"
)
```

如果文件是空的，检查你有没有要求 `SECRET_TOKEN:` 必须出现在行首。如果只看到一行，检查交给 `sort` 的内容里还剩不剩时间和设备名。

Part A 交的是 `collect.sh` 和默认目录生成的 `tokens.txt`。上面几次检查另用了临时文件，保留了这份结果。

## Git 保存的是哪一版

写完 `collect.sh` 后，磁盘上只有当前这一份脚本。要让 Git 以后能取回某个版本，需要把它记入仓库。一次这样的记录叫作一次提交。提交还带有一段说明，例如“处理空目录”。

在终端里，选择要保存的内容和创建提交是两步。先用 `git add` 选好文件的版本，再用 `git commit` 把选好的内容一起记下来。两步之间仍然可以编辑文件。下面用一行文字代替整份脚本，检查 Git 在哪一步读了文件。

这段练习在新建的临时目录里创建仓库。`git init -b main` 把初始分支命名为 `main`。这里用 `--local` 给临时仓库取一个练习用的署名。即使你还没配置个人邮箱，也能做完这次实验。回到课程仓库后，Git 仍然沿用你自己的署名。两处 `-q` 省略了初始化和提交时的常规提示。请整段运行。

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

  git diff -- a.txt
  git add a.txt
  printf 'third version\n' > a.txt
  git status --short
  git diff --cached -- a.txt
  git diff -- a.txt
)
```

先看前两次 `git status --short` 和中间两次读取的结果。后面从 `diff --git` 开始的输出留到下一节。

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

点一下保存，改的是**工作区**。`git add` 把这一刻的版本放进**暂存区**。`git commit` 根据暂存区建立一次提交。上面第四行左边的 `A` 消失了，因为暂存区和新提交已经一致。右边的 `M` 留了下来，因为磁盘上的内容仍然和暂存的版本不同。

### 分别查看两次修改

在刚才的临时仓库里，`a.txt` 只占一行，直接打印两个版本就够了。实际的脚本有几十行，往往只有一两行发生变化。`git diff` 可以只列出这些差异。练习的最后六条命令又改了一次 `a.txt`。这次可以对照 `git status --short` 的两列，分别检查修改。

第一次 `git diff` 比较暂存区和工作区。两边原先分别是第一版和第二版。略去文件名和行号，输出里会有两行。

```diff
-first version
+second version
```

`-` 开头的一行在比较的起点，`+` 开头的一行在终点。`git add a.txt` 以后，暂存区也变成了第二版。这时再把工作区改成第三版，就能同时看到两个 `M`。左边的 `M` 表示相对上次提交，暂存区里的第一版换成了第二版。右边的 `M` 表示相对暂存区，工作区里的第二版又换成了第三版。

`git diff --cached` 对应左边一列，输出仍是上面那两行。最后一次 `git diff` 对应右边一列，输出则是 `-second version` 和 `+third version`。此时若直接提交，提交里会有第二版。若希望提交第三版，需要再执行一次 `git add a.txt`。

另一种常见的情况是，刚执行完 `git add`，`git diff` 就没有输出了。这里消失的只是工作区和暂存区之间的差异。提交以前用 `git diff --cached` 仍能看到准备提交的修改。第 05 讲检查交卷文件时也会用到它。

### 一次提交里有多少个文件

再添一份 `b.txt`。第一次提交包含两个文件，第二次只改了 `a.txt`。从第二次提交还能取出 `b.txt` 吗？

![两个提交共用同一份 b.txt](images/git-snapshots.svg)

看图中两个方框的第二行。它们都记着 `b.txt`，而且右边的编号相同。Git 用 **blob** 对象保存一份文件内容。目录里每个名字对应哪个 blob 或子目录，则记在 **tree** 里。一次提交（commit）记下最上层的 tree、作者、提交说明和父提交等信息。这样每次提交都能还原当时的完整快照，没变的内容还可以复用。

图中省略了大部分编号。用 SHA-1 的仓库里，完整的对象 ID 有 40 个十六进制字符。我们马上就要用其中一个编号把文件找回来。

## 消失的 `treasure.txt`

接下来直接做 [Part B](../lab0-bash-git/README.md)。从 `lab0-bash-git/` 出发，先单独运行下面这行。如果你已经在 `workspace/git_rescue/` 里，只运行 `git rev-parse --show-toplevel` 核对位置，不用再 `cd` 一次。

```bash
cd workspace/git_rescue && git rev-parse --show-toplevel
```

确认输出以 `workspace/git_rescue` 结尾。若显示的是外层课程目录，请先核对路径，避免改动交作业用的仓库。这个仓库有自己的 `.git` 和练习署名，和外面交作业用的仓库各有各的提交历史。

在练习仓库里检查当前分支和提交历史。第一条命令的输出应当显示当前分支是 `main`。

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

题面却说有人提交过 `Add secret treasure`。这条记录没有出现在上面的输出中。要解释这个现象，先看 `git log` 从哪里开始查。

`main` 和 `feature/shield` 是两个分支名。每个名字记着一个提交 ID。`HEAD` 在这里指向我们当前检出的分支 `main`。`git log --all` 从各个分支等引用出发，沿着提交里的父提交记录往回找。从这两条分支出发，最后都会走到 `Initial commit`。

初始化脚本在 `main` 上做过一次新提交，随后又把 `main` 移回了原处。新提交中记录了父提交的编号。原来的提交创建得更早，其中没有任何指向新提交的记录。只要没有别的分支指向它或它的后继，从现有分支出发沿父提交往回走就到不了它。

所以 `--all` 的范围要从起点来理解。它让 Git 同时从各个引用出发。如果给一个原本找不到的提交建立分支，分支指向它以后，`git log --all` 就能列出它了。问题是创建分支也得先知道这个提交的编号。

### 换一个起点

`git reflog` 能告诉你本地的 `HEAD` 先前去过哪里。看看你自己的输出里有没有像这样的两行。下面的 ID 只是示例。

```text
7a1c2d0 HEAD@{0}: reset: moving to HEAD~1
9f4e8b1 HEAD@{1}: commit: Add secret treasure
```

`HEAD~1` 表示沿第一个父提交往回走一步。初始化脚本已经在这个独立仓库里模拟过重置，不用再做一次。

**`git reset --hard` 可能丢掉未提交的修改。** reflog 能帮你找曾经提交过的版本，找不回只在编辑器里保存过的内容。它的记录也会过期。

![分支退回以后，reflog 里仍能找到先前的提交](images/git-reset-reflog.svg)

现在我们有了另一个起点。用 `git show <提交ID>` 看那次提交到底改了什么。尖括号和里面的文字一起换成你查到的编号。找到 `treasure.txt` 以后，用 `git cherry-pick <提交ID>` 把那次改动应用到当前分支。用 `git log --oneline` 看看 `main` 现在多了什么。

### 合并配置文件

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

现在你在 `workspace/git_rescue`。回到 [Lab 0 的自测和交卷部分](../lab0-bash-git/README.md)，按说明回到课程根目录。按[交卷指南](05-submit.md)把练习历史导出为 `git_rescue.bundle`，和作业一起提交。

## 常用的文件命令

`ls -la` 会列出隐藏条目和权限。第一列开头的 `d` 表示目录，`-` 表示普通文件。后面的三组 `rwx` 分别是所有者、所属组、其他人的读、写、执行权限。忘了某个选项时可以试试 `命令 --help`。Linux 下也可以用 `man 命令` 查手册，按 `q` 退出。

| 操作 | 命令 |
| --- | --- |
| 创建目录 | `mkdir`，一次建多层用 `mkdir -p a/b/c` |
| 看文件开头或结尾 | `head`、`tail` |
| 复制、移动或改名 | `cp` 复制文件，`cp -r` 复制目录，`mv` 移动或改名 |
| 删除 | `rm` 删除文件，`rm -r` 递归删除目录 |

`cp` 和 `mv` 可能覆盖同名文件。`rm` 删除的内容通常不会进回收站。做 Lab 0 不需要手动删除练习目录。
