# Project · 用 C++ 写一个 Gitlet

假设你改坏了 `wug.txt`，想把它恢复到上次提交时的样子。第 03 讲的 `save` 能找回一份副本，但如果你后来又保存过别的文件，那份副本就被覆盖了。这个项目里，即使你保存过几百个文件、换过好几次分支，`checkout -- wug.txt` 也得找到当前提交里的那一份，只恢复这一个文件。

你要实现的 Gitlet 是一个小型版本控制系统。它能保存文件的不同版本，列出提交历史，恢复文件，还能让你在两条分支上分别尝试不同的改法。它只管理当前目录下的普通文件，不递归进入子目录，也不需要实现远端命令。交作业时仍用 Git 把代码[推送到 GitHub](../docs/05-submit.md)。

| 阶段 | 做到什么程度 | 命令 |
| --- | --- | --- |
| Stage 0 必做 | 退出程序后，还能读到初始提交 | `init`、`log` |
| Stage 1 必做 | 在一个分支上保存和查看文件版本 | `add`、`commit`、`rm`、`status`，补全 `log` |
| Stage 2 必做 | 恢复文件、切换分支、回到旧提交 | `checkout`、`branch`、`reset` |
| Stage 3 选做 | 合并两个分支的修改 | `merge` |

## 第一次运行

在课程根目录打开 Bash，整段运行以下命令。前两行配置并编译 Gitlet，最后一行不带参数启动程序。Windows 下请使用 MSYS2 UCRT64。

```bash
cmake -S . -B build/gitlet -DCOURSE_LAB=gitlet
cmake --build build/gitlet --target gitlet
./build/gitlet/proj-gitlet/gitlet
```

编译成功后，最后一行会打印 `Please enter a command.`，退出码为 1。这条消息由 [main.cpp](src/main.cpp) 打印。程序已经启动，只是没有收到命令。此时不会创建仓库。

下一步在临时目录试一次 `init`。**请不要在课程源码目录或个人文档目录中初始化 Gitlet。** 后面要实现的 `rm`、`checkout`、`reset` 和 `merge` 都可能删除或覆盖文件。下面的括号让终端在练习结束后仍留在课程根目录。

```bash
(
  set -e
  cmake -S . -B build/gitlet -DCOURSE_LAB=gitlet
  cmake --build build/gitlet --target gitlet
  bin="$PWD/build/gitlet/proj-gitlet/gitlet"
  demo=$(mktemp -d)
  cd "$demo"
  "$bin" init
)
```

初始代码会打印 `TODO: implement init`。这次 `main` 已经认出了命令，并调用了 [Repository.cpp](src/Repository.cpp) 中的 `Repository::init`。等你实现 Stage 0，再运行同一段命令，`init` 应当成功。第 03 讲末尾的练习会在另一个新目录里依次运行 `init` 和 `log`。

## 设计和实现

先读[第 03 讲](../docs/03-cmake-filesystem-persistence.md)和[第 04 讲](../docs/04-gitlet-architecture.md)，[DESIGN.md](DESIGN.md) 里有几道帮助你整理思路的问题，可以用它记笔记，无需填写或提交。第一次读题可以先读到 Stage 1，确定一次提交要保存哪些数据。实现具体命令时再查相应的小节。

保留 [Repository.hpp](include/Repository.hpp) 中的接口。在 `.gitlet/` 里怎样安排目录、每种记录放在哪个文件，以及用哪些辅助类，由你决定。第 04 讲里的文件名只是一种安排。若另写了 `src/Commit.cpp`，记得把它加入 [CMakeLists.txt](CMakeLists.txt) 中的 `add_executable(gitlet ...)`。

## 所有命令都遵守的约定

下文用 `./gitlet` 代表编译出的程序。上例中的 `bin` 只在括号内有效。要在同一个练习仓库里接着运行 `log`，就在 `"$bin" init` 之后、右括号之前加一行 `"$bin" log`，再从课程根目录整段执行。每次重新运行都会编译修改后的代码，另建一个空目录。尖括号表示需要替换的参数。例如 `./gitlet add <file name>` 可以写成 `./gitlet add "my file.txt"`。

### 输出和错误

成功时把正常输出和提示写到标准输出（`stdout`），返回 0。报错时把原因写到标准错误（`stderr`），正常退出并返回 1 到 127 之间的整数。错误信息的措辞由你决定。**报错后，仓库和工作区都要保持原样。** 仓库尚未初始化时，只有 `init` 可以运行。其他命令一律报错，不得创建 `.gitlet/`。

初始代码在 `Repository` 里抛出 `std::runtime_error`，由 `main` 打印错误并返回 1。你可以沿用这种写法。抛出异常不会撤销之前写过的文件，所以要在写入前检查题面列出的报错条件。

### 名称和提交记录

文件名和分支名都只占一层，不能为空，不能是 `.`、`..`，也不能包含 `/`、`\`、`:` 或换行符。文件名还不能是 `.gitlet`。可以用 `my file.txt`，不能用 `./my file.txt` 或 `sub/a.txt`。查询分支时区分大小写。

提交 ID 由 40 位小写十六进制字符组成（`0–9`、`a–f`）。凡是接收提交 ID 的命令，都要检查格式和提交是否存在，不接受缩写。时间统一用 `utils::formatUtcTimestamp(0)` 生成初始提交的 UTC 时间字符串，用 `utils::currentUtcTimestamp()` 取得其余提交的 UTC 时间。提交信息可以包含空格、等号和换行，保存后要能原样读回。

## Stage 0 · 在新进程里读回初始提交

用纯文本保存提交记录，并能从这些文本还原提交。用序列化后的内容计算 SHA-1，作为提交 ID。`init` 和 `log` 分别在两个进程里运行，后者必须从磁盘读回前者保存的提交。

### `./gitlet init`

在当前目录创建 `.gitlet/`，写入一条没有父提交、没有追踪文件的初始提交。提交信息固定为 `initial commit`，时间为 Unix 时间戳 0。创建分支 `master` 指向它，并让 `HEAD` 指向 `master`。注意 Lab 0 里练习用的 Git 分支叫 `main`。

**报错条件**　`.gitlet/` 已存在。重复执行 `init` 不能清空仓库。

### `./gitlet log`

从当前分支指向的提交开始，每次沿第一个父提交往回走，直到打印完初始提交。每条记录以 `===` 开头，提交信息之后留一个空行。刚执行完 `init` 时只有一条记录，下面的 ID 仅作示例。

```text
===
commit a0da1ea5a15ab533bf08c4688894322e0690f74a
Date: Thu Jan 01 00:00:00 1970 +0000
initial commit

```

到 Stage 1 后，`log` 应当能按同一格式打印整条历史。如果做了 Stage 3，遇到有两个父提交的记录时，在日期之前多打印一行 `Merge:`。按父提交顺序各取 ID 的前 7 位。

```text
===
commit e83c5163316f89bfbde7d9ab23ca2e25604af290
Merge: 4975af1 2c1ead1
Date: Thu Nov 09 17:01:33 2017 +0000
Merged feat into master.

```

以下各阶段的自测命令都在课程根目录运行。

```bash
python3 scripts/run_tests.py --lab gitlet --stage 0
```

## Stage 1 · 保存文件的版本

假设 `wug.txt` 里写着 `one`。你执行了 `add wug.txt`，又把文件改成 `two`，然后执行 `commit "first"`。这次提交应该保存 **`one`**，工作区里仍是 **`two`**。要把 `two` 放进下一次提交，需要再执行一次 `add`。

下文把当前分支指向的提交称为“当前提交”。如果它的快照里有某个文件，就说当前提交“追踪”这个文件。暂存区记录两类改动，分别是待添加或更新的版本（`addition`）和待删除的文件名（`removal`）。

### `./gitlet add <file name>`

保存文件此刻的内容，替换之前暂存的同名版本。如果它在 `removal` 中，先取消删除标记。如果内容与当前提交中的版本完全相同，还要移除原有的 `addition` 记录。此时这个文件在两处都不应出现。

**报错条件**　工作区中找不到指定的普通文件。

### `./gitlet commit <message>`

从当前提交的快照出发，加入或替换 `addition` 中的文件，去掉 `removal` 中的文件。其余文件沿用原版本。保存新提交，父提交为原来的当前提交，时间为当前 UTC 时间。将当前分支移到新提交，清空暂存区。不要改动工作区文件。

**报错条件**　提交信息为空（如 `./gitlet commit ""`），或两类暂存记录都为空。

### `./gitlet rm <file name>`

先取消该文件在 `addition` 中的暂存，再看当前提交是否追踪它。

- 追踪了它，就把文件名记入 `removal`。如果工作区里还有这个文件，一并删除。
- 如果它只是刚刚暂存的新文件，取消暂存就够了。**保留工作区文件。**

**报错条件**　文件既不在 `addition` 中，也没有被当前提交追踪。

### `./gitlet status`

依次打印分支、待添加或更新的文件、待删除的文件。即使某一栏为空，也要打印标题并留出空行。每栏按名称的 ASCII 字典序升序排列。先按分支名排序，再给当前分支加上 `*`。下面的例子中已经有了 Stage 2 才能创建的 `dev` 分支。

```text
=== Branches ===
dev
*master

=== Staged Files ===
wug.txt

=== Removed Files ===
goodbye.txt

```

### 试着提交一个文件

在课程根目录整段运行。括号内的命令出错就停，执行完会回到原目录。`pwd` 打印的是这次练习用的目录，稍后可以打开其中的 `.gitlet/` 检查文件。

```bash
(
  set -e
  cmake -S . -B build/gitlet -DCOURSE_LAB=gitlet
  cmake --build build/gitlet --target gitlet
  GITLET_BIN="$PWD/build/gitlet/proj-gitlet/gitlet"
  demo=$(mktemp -d)
  cd "$demo"
  pwd
  "$GITLET_BIN" init
  printf "This is a wug.\n" > wug.txt
  "$GITLET_BIN" add wug.txt
  "$GITLET_BIN" commit "added wug"
  "$GITLET_BIN" log
  "$GITLET_BIN" status
  ls -la .gitlet
)
```

你应该能在日志中看到 `added wug` 和 `initial commit` 两条记录。`status` 应该只列出 `*master`，两个文件列表都为空。

```bash
python3 scripts/run_tests.py --lab gitlet --stage 1
```

## Stage 2 · 恢复文件和切换分支

要从当前提交开始另一个版本，可以先用 `branch dev` 创建分支，再用 `checkout dev` 切换过去。如果只是想恢复旧版的 `wug.txt`，`checkout` 也可以只取回这一个文件。

### `./gitlet branch <branch name>`

创建一个指向当前提交的新分支。当前分支和工作区不变。例如在 `master` 上执行 `branch dev` 后，下一次提交仍会推进 `master`。

**报错条件**　分支名非法或分支已存在。

### `./gitlet checkout`

**恢复一个文件**有两种写法。`--` 是命令的一部分。

- `./gitlet checkout -- <file name>` 从当前提交取出文件。
- `./gitlet checkout <commit id> -- <file name>` 从指定提交取出文件。

把取出的内容写到工作区，覆盖同名文件。两种写法都保留暂存区、分支指针和 `HEAD`。如果提交不存在或相应快照中没有该文件，报错退出。

**切换分支**用 `./gitlet checkout <branch name>`。目标分支不存在，或者已经在这个分支上时，报错退出。否则按下方规则恢复目标分支的快照，最后让 `HEAD` 指向目标分支。两条分支各自指向的提交都不变。

### `./gitlet reset <commit id>`

按下方规则恢复指定提交的快照，再把当前分支移到该提交。`HEAD` 仍指向原来的分支。提交 ID 无效或提交不存在时报错。

### 切换分支和重置怎样恢复快照

1. 先检查目标快照中的**所有**文件。如果工作区有一个同名文件，当前提交没有追踪它，写入目标快照就会覆盖它，此时必须报错。工作区、暂存区和所有指针都要保持原状。
2. 检查通过后，把目标快照中的文件全部写入工作区。删除当前提交追踪、目标快照中却没有的文件。其他文件不动。
3. 清空暂存区，按命令要求更新相应的指针。

第一条只保护未追踪的文件。已追踪文件上尚未提交的修改可能会被覆盖。

```bash
python3 scripts/run_tests.py --lab gitlet --stage 2
python3 scripts/run_tests.py --lab gitlet --stage core  # 一起检查 Stage 0–2
```

## Stage 3 · 合并分支（选做）

### `./gitlet merge <branch name>`

假设你在 `master` 上执行 `merge dev`。你希望保留自己在 `master` 上的修改，也想得到 `dev` 上新增的内容。要知道哪一边改过某个文件，需要再找一个版本来比较，也就是两条分支的分叉点。

下文用 `current` 表示当前分支的最新提交，`given` 表示目标分支的最新提交。

**报错条件**　暂存区非空、目标分支不存在或目标分支就是当前分支。合并还要保护未追踪文件，具体规则见下文。

### 找到分叉点

从两端分别做广度优先搜索（BFS），沿所有父提交的边找出公共祖先。起点本身也算祖先。如果一个公共祖先能沿父提交的边走到另一个公共祖先，就排除后者。在剩余的候选中，选择从 `current` 出发经过的边数最少的一个。若距离相同，取提交 ID 字典序最小的一个。

按以下顺序处理两种特殊情况，成功时退出码均为 `0`，都不创建合并提交。

1. 如果分叉点就是 `given`，输出 `Given branch is an ancestor of the current branch.`，保持原状。
2. 如果分叉点就是 `current`，执行快进合并。按 Stage 2 的规则先检查未追踪文件，再恢复 `given` 的快照，把当前分支推进到 `given`，清空暂存区，输出 `Current branch fast-forwarded.`。仍留在当前分支。

### 逐个文件比较三个快照

取三个快照中出现过的所有文件名，按文件内容的哈希比较整个文件，不做行级合并。新增和删除都算改动。空文件和文件不存在是两种不同的状态。

| 相对分叉点发生了什么 | 工作区和新快照如何处理 |
| --- | --- |
| 两边结果相同，包括两边都删除 | 保持现状 |
| 只有 `current` 改了 | 保持现状 |
| 只有 `given` 改了 | 采用 `given` 的版本。如果它删除了文件，工作区和快照也都删除该文件 |
| 两边都改了，结果不同 | 写入冲突内容，包括一边改一边删、两边新增同名文件但内容不同的情况 |

**写入前先检查整份计划。** 如果本次要写入的文件（包括冲突文件）会覆盖工作区里未被 `current` 追踪的文件，报错退出，所有文件、暂存记录和指针都保持原状。只检查本次实际要写的文件。

### 冲突文件的格式

某一侧删除了文件时，该侧内容取空串。按下式拼接，把结果写进工作区和新快照。

```cpp
std::string merged = "<<<<<<< HEAD\n" + current_content + "=======\n" +
                     given_content + ">>>>>>>\n";
```

如果两边的内容分别是 `"master-f\n"` 和 `"other-f\n"`，结果是

  ```text
  <<<<<<< HEAD
  master-f
  =======
  other-f
  >>>>>>>
  ```

如果 `given` 删掉了这个文件，结果是

  ```text
  <<<<<<< HEAD
  master-f
  =======
  >>>>>>>
  ```

上例中 `master-f` 后面的换行来自原文件。原文没有末尾换行时，分隔标记就紧跟最后一个字符。不要自行补换行。最后的 `>>>>>>>` 后固定有一个 `\n`。

### 记录合并结果

即使有冲突，也要自动创建合并提交。两个父提交依次为 `[current_id, given_id]`，提交信息为 `Merged <given branch name> into <current branch name>.`。例如 `Merged dev into master.`。更新当前分支并清空暂存区。

如果至少有一个文件发生冲突，向 `stdout` 输出一次 `Encountered a merge conflict.`，退出码仍为 `0`。

```bash
python3 scripts/run_tests.py --lab gitlet --stage 3
python3 scripts/run_tests.py --lab gitlet  # 分别报告必做和选做结果
```

完成后按[交卷指南](../docs/05-submit.md)上传代码和构建所需的文件。
