# Lab 0 · 从日志里找线索，从 Git 里找回提交

- 预计耗时：1 到 2 小时

这次实验有两个任务。Part A 要从一批日志里找出所有线索，交一个脚本和它的输出。Part B 要找回一份从分支历史里消失的文件，再合并两个分支。交这一部分时，我们还要看你留下的提交历史。

请先按[环境配置](../docs/00-setup.md)准备好工具。[第 01 讲](../docs/01-bash-and-git.md)可以分两次读，做 Part A 时看 Bash，做 Part B 时再看 Git。Windows 下请用 `MSYS2 UCRT64` 运行命令，保存 `collect.sh` 时把编辑器的换行符设为 `LF`。

## 准备练习目录

如果已经按第 01 讲生成了日志，直接从 Part A 开始。第一次做实验时，在课程根目录运行下面这行命令。

```bash
cd lab0-bash-git && python3 starter/setup_lab0.py
```

脚本会在 `workspace/maze/` 生成日志，在 `workspace/git_rescue/` 创建一个独立的 Git 仓库。这个练习仓库使用本地署名 `Student <student@cpp-gitlet.local>`，不会修改你的全局配置。可以在练习仓库中用 `git config --list --show-origin` 核对。

> ⚠️ **需要从头做时再用 `--force`。** 普通重跑会保留进度。重做时先回到 `lab0-bash-git/`，再运行 `python3 starter/setup_lab0.py --force`。脚本只重建带有有效实验标记的目录，并把原目录完整保存在输出所示的 `workspace.backup-…/workspace/` 中。如果脚本无法识别同名目录，请先核对内容，手动改名保留。重做后记得重新生成 `tokens.txt` 和导出历史。

## Part A · 写一个能处理不同目录的 `collect.sh`

假设你在几个 `.log` 文件里读到了这些行。

```text
[2026-03-10 08:00:01] INFO Boot sequence complete
SECRET_TOKEN:silver-falcon-23
SECRET_TOKEN:amber-beacon-17
SECRET_TOKEN:silver-falcon-23
```

你要留下包含 `SECRET_TOKEN:` 的整行。相同的线索只保留一次，按字典序排列。这一组日志应该输出两行。

```text
SECRET_TOKEN:amber-beacon-17
SECRET_TOKEN:silver-falcon-23
```

在 `lab0-bash-git/` 中新建脚本 `collect.sh`。它接受两个参数，例如 `./collect.sh "my logs" "my tokens.txt"`。

1. `$1` 是输入目录。递归查找其中以 `.log` 结尾的普通文件。其他文件里也可能写着 `SECRET_TOKEN:`，那些行不算。
2. `$2` 是输出文件。按上例写入筛选、排序和去重后的结果（`sort -u`），行首不要附加文件名。输入和输出路径都可能带空格。
3. 没有 `.log` 文件，或者所有日志里都找不到线索时，也要生成空的输出文件，并以退出码 `0` 结束。注意 `grep` 找不到匹配行时会返回 `1`。如果启用了 `set -o pipefail`，要单独考虑这种情况。

> ⚠️ **输出会覆盖同名文件。** 确认 `tokens.txt` 中没有要保留的内容，再给脚本加上执行权限，用刚生成的目录试一次。

```bash
chmod +x collect.sh
./collect.sh workspace/maze tokens.txt
cat tokens.txt
```

默认目录应该得到 8 行不同的线索。测试还会换用随机内容、空目录和带空格的路径。不要把这个目录名、行数或线索写死在脚本里。

## Part B · 找回 `treasure.txt` 并合并分支

[第 01 讲](../docs/01-bash-and-git.md)里“消失的 `treasure.txt`”一节用的就是本题的练习仓库。如果已经跟着讲义做完合并，直接到本节末尾检查提交图，然后自测和交卷。

有人在 `main` 上提交了 `treasure.txt`，提交说明里有 `Add secret treasure`。后来执行了一次 `git reset --hard HEAD~1`，现在从 `main` 往回查已经看不到它了。另一个分支 `feature/shield` 也有一项要合进来的修改。

从 `lab0-bash-git/` 进入练习仓库。如果已经在里面，只运行 `git rev-parse --show-toplevel`。确认输出的路径以 `workspace/git_rescue` 结尾。

```bash
cd workspace/git_rescue && git rev-parse --show-toplevel
```

> ⚠️ **目录不对就先停下。** 如果上一步失败，或输出的是外层课程目录，先用 `pwd` 确认位置。下面的恢复和合并都只在练习仓库里做。

确认当前分支是 `main`，再比较最后两条命令的输出。哪一条还能找到那次提交？

```bash
git status
git log --oneline --graph --all
git reflog
```

### 找回提交

在 `main` 上恢复 `Add secret treasure` 这次提交的改动。可以先用 `git show <commit_id>` 确认内容，再用 `git cherry-pick <commit_id>` 恢复。请使用你自己查到的 ID。恢复后，`treasure.txt` 应由 Git 追踪，内容完整。保留原有提交及其说明，包括 `Initial commit` 和 `Switch mode to production`。

### 合并 `feature/shield`

仍在 `main` 上执行 `git merge feature/shield`。两条分支改了 `config.txt` 的同一处，Git 会停下来等你解决冲突。保留生产模式，启用护盾，删掉 `<<<<<<<`、`=======`、`>>>>>>>` 等冲突标记。最终文件的全部内容应为

```text
APP=gitlet-lab
MODE=production
SHIELD=enabled
```

保存后完成合并，并检查结果。

```bash
git add config.txt && git commit --no-edit
git status
git log --oneline --graph --all
```

当前分支应是 `main`，工作区应当干净。检查提交图，确认合并提交有两个父提交，沿其中一条线可以回到 `feature/shield`。只把文件改成上面的内容还不能证明你合并了分支。

## 自测和交卷

从 `workspace/git_rescue` 执行 `cd ../../..` 回到外层课程根目录。用 `pwd` 确认位置后运行

```bash
python3 scripts/run_tests.py --lab lab0
```

### 把练习历史交到 GitHub

> 📌 **只推送外层代码会漏交 Part B。** 在外层根目录执行下列命令，导出练习仓库的 `main` 和 `feature/shield` 分支。再次导出会更新已有的同名 bundle，导出前请先检查练习仓库中没有个人文件。

```bash
python3 lab0-bash-git/starter/lab0_history.py &&
git add -- lab0-bash-git/collect.sh lab0-bash-git/tokens.txt lab0-bash-git/git_rescue.bundle
```

按[GitHub 交卷指南](../docs/05-submit.md)提交并推送，使用新克隆验证结果。若只完成一部分，指南也给出了分开提交的方法。不要直接提交 `workspace/`。

接下来读[第 02 讲](../docs/02-cpp-from-c-and-oop.md)，准备做 Lab 1。
