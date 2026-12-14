# 01. Bash 命令行与 Git 版本控制

[Lab 0](../lab0-bash-git/README.md) 的两道题都和查找有关。第一题给你一批文件，要求找出日志中包含 `SECRET_TOKEN:` 的行。第二题给你一个 Git 仓库，要求找回一份已经从分支历史中消失的文件。

先读第一部分，写完 `collect.sh` 再回来读第二部分。下面以 `$` 结尾的提示符表示终端在等你输入。只输入提示符后面的命令。

## 第一部分 · Bash 怎样把几个程序接起来

在终端里输入一条命令，负责解释这行文字、启动程序的是 Shell。这里用的 Shell 叫 Bash。做第一题时，先弄清楚 Bash 把哪些参数传给了程序，再看程序的输出去了哪里。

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

Bash 会优先使用 `echo` 这样的内建命令。可以用 `type echo` 查看实际调用的命令。对于 `date` 这样的外部程序，Shell 通常要查环境变量 `$PATH`。`$PATH` 里存着一串用冒号分隔的目录，每次你输入一个命令名，Shell 就按顺序去这些目录里找同名的可执行文件。用 `which` 可以查看路径中的外部程序。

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

在 Linux 和 MSYS2 里，路径用 `/` 分隔。比如 Windows 上的 `D:\code`，在 MSYS2 中写成 `/d/code`。

以 `/` 开头的路径从根目录算起，例如 `/home/student`。相对路径从当前工作目录算起。`.` 指当前目录，`..` 指上一级目录。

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

`ls -la` 合用了两个选项。`-a` 让你看到 `.bashrc`、`.git`、`.gitlet` 这类平时隐藏的条目。`-l` 显示详细信息。

看输出的第一列。开头的 `d` 表示目录，`-` 表示普通文件。后面每三个字符为一组，分别表示文件所有者、所属用户组和其他人的权限。`r`、`w`、`x` 分别代表读、写和执行，`-` 表示没有这项权限。

练习时还会遇到这些命令。忘记某个选项时，可以先看 `命令 --help`。Linux 下也可以用 `man 命令` 查手册，按 `q` 退出。

| 想做什么 | 可以用的命令 |
| --- | --- |
| 建目录 | `mkdir`，一次建多层用 `mkdir -p a/b/c` |
| 复制、移动或改名 | `cp` 复制文件，`cp -r` 复制目录，`mv` 移动或改名 |
| 看文件内容 | `cat` 显示全部内容，`head` 和 `tail` 看开头和结尾 |
| 删除 | `rm` 删除文件，`rm -r` 递归删除目录 |

> ⚠️ **操作前确认目标路径。** `cp` 和 `mv` 可能覆盖同名文件。`rm` 删除的内容通常不会进回收站。

### 流、重定向与管道

在 Shell 里，每个程序启动时都默认连着三条带编号的数据流：

- 编号 `0`：标准输入（`stdin`），默认来自你的键盘。
- 编号 `1`：标准输出（`stdout`），程序的正常输出，默认打印到屏幕。
- 编号 `2`：标准错误（`stderr`），程序的报错信息，默认也打印到屏幕。

我们可以用重定向符号把这三条流改接到文件上：

- `> 文件`：把编号 `1` 的标准输出写入文件。如果文件已存在，会先清空原有内容再覆盖。
- `>> 文件`：同样写入标准输出，但追加到文件末尾，保留原有内容。
- `< 文件`：把文件内容接到编号 `0` 的标准输入，让原本从键盘读数据的程序改成从该文件读取。
- `2> 文件`：把编号 `2` 的标准错误单独写入文件（前面的 `2` 就是 `stderr` 的编号）。

> ⚠️ **重定向会覆盖同名文件。** 请新建一个空练习目录。下面这行会启动一个临时 Bash，创建或切换目录失败时不会进入练习终端。看见新提示符后再继续。练习结束时输入 `exit` 返回原终端。

```bash
demo=$(mktemp -d) && (cd "$demo" && pwd && bash --noprofile --norc)
```

下面用 `student:demo$` 表示练习目录中的提示符。

```console
student:demo$ echo hello > hello.txt
student:demo$ echo world >> hello.txt
student:demo$ cat hello.txt
hello
world
student:demo$ cat < hello.txt
hello
world
student:demo$ ls no_such_file 2> err.txt
student:demo$ cat err.txt
ls: cannot access 'no_such_file': No such file or directory
```

运行 `exit` 退出刚才的临时 Bash，回到原终端。

比较两次 `cat` 的输出。第一次把文件名传给 `cat`，第二次由 Bash 打开文件，把内容送进 `cat` 的标准输入。最后那条 `ls` 的报错则被 `2>` 写进了 `err.txt`。如果把标准错误重定向到 `/dev/null`，这部分信息会被丢弃。

管道 `|` 把前一个程序的标准输出接到后一个程序的标准输入。比如，下面的 `tail` 收到的是 `ls` 列出的目录信息，只保留最后两行。

```console
student:~$ ls -l / | tail -n 2
drwxr-xr-x  14 root root 4096 Nov 10 08:00 usr
drwxr-xr-x  13 root root 4096 Nov 10 08:00 var
```

### 查找文件与筛选排序

回到 Lab 0。我们先用 `find` 找出文件，再用 `grep` 筛选文件里的行。下面是假设的日志目录，方便看清每一步的输入和输出。要在自己的文件上试，先按 [Lab 0 题面](../lab0-bash-git/README.md)初始化目录，并在 `lab0-bash-git/` 下运行这些命令。

```console
student:lab0-bash-git$ find workspace/maze -type f -name "*.log"
workspace/maze/sector_a/app.log
workspace/maze/sector b/server log.log
```

这里 `-type f` 表示只保留普通文件（跳过目录），`-name "*.log"` 里的引号不能省——如果不加引号，Shell 会在启动 `find` 之前就试图把 `*.log` 展开成当前目录里已有的文件名。

现在我们想从这些 `.log` 文件的内容中找出包含 `SECRET_TOKEN:` 的行。按关键词筛选文本的工具是 `grep`。你可能会顺手试着把它们用管道接起来：

```console
student:lab0-bash-git$ find workspace/maze -type f -name "*.log" | grep "SECRET_TOKEN:"
```

为什么一行都没找到？回头看第一条命令的输出。管道里流过的是两行路径，`grep` 只在这两行路径中搜索。即使文件里有线索，只要文件名里没有 `SECRET_TOKEN:`，它就什么也找不到。

我们需要把路径作为参数交给 `grep`，让它自己打开文件。`find` 的 `-exec` 选项正好能做这件事。

```console
student:lab0-bash-git$ find workspace/maze -type f -name "*.log" -exec grep -h "SECRET_TOKEN:" {} +
SECRET_TOKEN:phoenix-42
SECRET_TOKEN:alpha-01
SECRET_TOKEN:phoenix-42
```

`{}` 代表找到的路径，末尾的 `+` 让 `find` 把它们分批传给 `grep`。带空格的路径仍然是一个完整参数。没有匹配的文件时，`find` 不会启动 `grep`。`grep -h` 省略文件名前缀，只打印匹配的行。

现在管道里的内容已经是线索了。把它交给 `sort -u` 就能排序并去重。

```console
student:lab0-bash-git$ find workspace/maze -type f -name "*.log" -exec grep -h "SECRET_TOKEN:" {} + | sort -u
SECRET_TOKEN:alpha-01
SECRET_TOKEN:phoenix-42
```

### 编写 Bash 脚本

假设明天又拿到一份日志，目录叫 `My Logs`。如果把 `workspace/maze` 写死在命令里，就得先改脚本才能用。让脚本接受目录名和输出文件名两个参数，就可以这样调用它。

```console
$ ./collect.sh "My Logs" "all tokens.txt"
```

写脚本时会用到下面几条 Bash 语法。

1. 变量赋值等号两边不能有空格。写 `foo=bar` 是赋值。如果写成 `foo = bar`，Shell 会以为你要运行一个叫 `foo` 的程序，并传给它 `=` 和 `bar` 两个参数。
2. 单引号和双引号不一样。单引号 `'...'` 原样保留里面的字符，不会展开变量。双引号 `"..."` 会展开 `$foo`，同时保护路径里的空格不被拆开：
   ```bash
   foo=bar
   echo "$foo"   # 输出 bar
   echo '$foo'   # 输出 $foo
   ```
3. 位置参数。脚本里 `$0` 是脚本名，`$1`、`$2` 分别是传入的第一、第二个参数，`$#` 是参数个数。
4. 退出码。`$?` 保存上一条命令的退出码。`0` 表示成功，其他值的含义要看具体命令。例如 `grep` 一行都没匹配到时返回 `1`。

下面的 `[ "$#" -ne 2 ]` 检查参数个数是否不等于 2。如果参数个数不对，脚本会打印用法并以 `exit 1` 结束。

可以从这段脚本开始，保留参数检查，把最后的 `exit 1` 替换成你的处理逻辑。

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

# TODO: 从目标目录读取日志，将结果写入指定文件
exit 1
```

第一行 `#!/usr/bin/env bash` 叫 Shebang，指定脚本使用的解释器。`>&2` 将提示送到标准错误。先检查输入目录，可以避免仅仅因为路径写错就把已有输出清空。

想一想，脚本要怎样把上面示例里的固定目录换成第一个参数？第二个参数带空格时应怎样写？没有匹配时 `grep` 的退出码是什么？回到 [Lab 0](../lab0-bash-git/README.md) 的 Part A，用空目录和带空格的路径各试一次。

---

## 第二部分 · Git 怎样找到旧版本

`git log` 里看不到的一次提交，为什么有时还能用 `git reflog` 找回来？先看 Git 怎么保存一份文件，再看分支名和提交之间有什么关系。

### 快照和提交

假设一个目录里有 100 个文件，你只改了 `a.txt`。下一次提交仍然要能还原这 100 个文件，但不需要为另外 99 个文件各存一份新副本。

Git 用 `blob` 保存一份文件的内容，用 `tree` 记录目录里每个名字对应的 `blob` 或子目录的 `tree`。一次提交记录整个项目当时的快照。没改动的文件可以沿用原来的 `blob`。

![Git 快照模型与 Blob 复用](images/git-snapshots.svg)

除了快照，提交还记录作者、提交说明和父提交。初始提交没有父提交，普通提交有一个父提交，合并两条分支时会产生有两个父提交的合并提交。沿着父提交往回走可以找到过去的版本。这张图叫有向无环图（DAG），因为沿箭头一直走不会回到起点。

用伪代码表示这些关系，`map<K, V>` 表示从键到值的映射。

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

Git 按内容给对象编号。下面以使用 SHA-1 的仓库为例，省略了对象编码细节。`id` 写成十六进制时有 40 位。

```text
objects = map<string, object>

def store(obj):
    id = sha1(obj)
    objects[id] = obj

def load(id):
    return objects[id]
```

### 分支名和 `HEAD`

提交一旦写好就不再改动。可我们说“把新改动提交到 `main` 上”时，`main` 每次都指向不同的提交。原因是 `main` 只是一个能更新的名字，Git 把这类名字叫作引用（reference）。

```text
references = map<string, string>   // 例如 "main" -> "4515d17a..."
```

新建分支时，Git 只需要记下新分支的名字和它指向的提交 ID，无需复制整个目录。在通常的分支操作中，`HEAD` 记录你当前检出的是哪一条分支。

![Git 提交图、分支指针与 HEAD](images/git-dag-and-pointers.svg)

沿着 `HEAD → main → 提交` 找到的是当前版本。沿父提交继续走，就是 `git log` 默认能看到的历史。换一条分支开始查，看到的历史也可能不同。

### 工作区、暂存区和提交

假设你同时改了两个文件，想先提交写好的那一个。用 `git add` 选中它，Git 会把这个版本记入暂存区（Index）。之后即使又在编辑器里改了它，`git commit` 保存的仍然是你暂存的版本。要提交刚刚做的修改，就再执行一次 `git add`。

![Git 的三个工作区域与命令流向](images/git-three-areas.svg)

### 在临时仓库做两次提交

Git 会把 `user.name` 和 `user.email` 写进提交历史。缺少署名时可能看到 `Author identity unknown`。至于你能向哪个 GitHub 仓库推送，取决于登录的账号和仓库权限。交卷用的署名和 SSH 设置见[环境配置第 6 节](00-setup.md)。

> 📌 **练习署名只在临时仓库里设置。** `git config --local` 只影响当前仓库，优先于全局设置。不要把练习身份设成 `--global`，那会改变其他仓库的默认署名。Lab 0 的 `workspace/git_rescue` 已经单独设好练习身份，无需再配。

先从当前终端新建临时仓库。请在同一个终端中完成这段演练。`mktemp -d` 每次都生成新的空目录，`&&` 表示前一步成功才执行下一步。先单独执行第一段，确认输出的路径是新建的目录，任何一步失败都请停止。

```bash
git_demo=$(mktemp -d) && cd "$git_demo" && git init -b main && pwd
```

确认目录后，设置练习身份并完成第一次提交。下文中的提交 ID 仅作示例，你看到的 ID 会有所不同。

```console
$ git config --local user.name "Practice Student"
$ git config --local user.email "student@example.local"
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

`git add` 暂存了 `hello.txt`，`git commit` 创建了第一次提交，并让 `main` 指向它。现在给文件加一行，再提交一次，看看图里多了什么。

```console
$ echo "second line" >> hello.txt
$ git add hello.txt
$ git commit -m "Add second line"
[main 35f60a8] Add second line
$ git log --oneline --graph --all
* 35f60a8 (HEAD -> main) Add second line
* 4515d17 Initial commit
```

`(HEAD -> main)` 出现在第二次提交旁边。沿着这条关系读，`HEAD` 指向 `main`，`main` 指向 `35f60a8`。

### 两条分支都改了同一行

仍在 `"$git_demo"` 里。先用 `printf` 准备一份 `config.txt`，其中 `\n` 表示换行。提交后创建分支 `feature/shield` 并切换过去。

```console
$ printf "APP=gitlet-lab\nMODE=dev\n" > config.txt
$ git add config.txt && git commit -m "Add base config"
$ git branch feature/shield
$ git switch feature/shield     # 旧版写法为 git checkout feature/shield
Switched to branch 'feature/shield'
```

`git branch` 创建了一个指向当前提交的分支。`git switch` 才把 `HEAD` 改为指向新分支。两条分支现在指向同一份快照，所以 `config.txt` 看起来没变。

在 `feature/shield` 上把模式改成 `staging` 并启用护盾。提交后切回 `main`，你会看到原来的 `MODE=dev`。把它改成 `production`，再提交。

```console
$ printf "APP=gitlet-lab\nMODE=staging\nSHIELD=enabled\n" > config.txt
$ git add config.txt && git commit -m "Enable shield on feature branch"
$ git switch main
Switched to branch 'main'
$ printf "APP=gitlet-lab\nMODE=production\n" > config.txt
$ git add config.txt && git commit -m "Switch mode to production"
```

现在两条分支都改了 `MODE=dev` 这一行。Git 做三方合并时会比较共同祖先和两个分支的版本。它无法判断该保留哪种模式，于是停下来，请你决定。

```console
$ git merge feature/shield
Auto-merging config.txt
CONFLICT (content): Merge conflict in config.txt
Automatic merge failed; fix conflicts and then commit the result.
```

用 `cat config.txt` 或编辑器打开文件。默认的冲突标记如下。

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

### `git log` 里少了一次提交

> 🛑 **硬重置可能丢失未提交的修改。** 只在刚创建的练习仓库中运行下面的演示。先运行 `pwd`、`echo "$git_demo"` 和 `git status`，确认两个目录一致且工作区干净。如果换过终端或不确定位置，跳过操作，直接阅读示例。reflog 只能帮助找回曾经提交过的内容。

接着在 `main` 上提交 `treasure.txt`。确认提交成功后，下面的 `git reset --hard HEAD~1` 会把当前分支退回到第一个父提交，同时把暂存区和工作区里的已追踪文件恢复到那次提交的状态。`HEAD~2` 则沿第一父提交再往前走一步。

```console
$ echo "TREASURE_KEY=DEMO" > treasure.txt
$ git add treasure.txt && git commit -m "Add secret treasure"
$ [ -n "$git_demo" ] && [ "$PWD" = "$git_demo" ] && [ -d .git ] && git reset --hard HEAD~1
HEAD is now at 7a1c2d0 Merge branch 'feature/shield'
$ ls
config.txt  hello.txt
```

`treasure.txt` 不见了。现在运行 `git log`，也看不到 `Add secret treasure`。因为 `main` 已经退回到合并提交，沿着它的父提交往回走，自然找不到后来新增的提交。

`git reflog` 记录的是本地引用曾经指向过哪些提交。刚才的重置也留下了记录。

```console
$ git reflog
7a1c2d0 (HEAD -> main) HEAD@{0}: reset: moving to HEAD~1
9f4e8b1 HEAD@{1}: commit: Add secret treasure
7a1c2d0 (HEAD -> main) HEAD@{2}: commit (merge): Merge branch 'feature/shield'
```

![git reset --hard 与 reflog 恢复提交示意图](images/git-reset-reflog.svg)

看 `reset` 的下一行。示例中 `Add secret treasure` 的 ID 是 `9f4e8b1`。换成你查到的 ID，用 `git show 9f4e8b1` 确认内容。reflog 记录会过期，找到需要的提交后应尽快恢复。

如果只想找回这次改动，使用 `git cherry-pick 9f4e8b1`。Git 会把改动应用到当前分支上，保留你在重置之后做的其他提交。

另一种做法是把分支直接移回原来的提交。`git reset --hard 9f4e8b1` 会同时覆盖暂存区和工作区，还可能让后来做的提交从分支历史中消失。**本练习用前一种方法即可。**

结束临时仓库的练习后，请回到课程仓库的 `test-lab/lab0-bash-git/` 目录。用 `pwd` 确认位置，再按 [Lab 0 的 Part B](../lab0-bash-git/README.md) 进入 `workspace/git_rescue/`。
