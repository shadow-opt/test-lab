# Lab 0: Bash 命令与 Git 历史恢复

- 预计耗时：1 到 2 小时
- 前置阅读：[00. 配置你的开发环境](../docs/00-setup.md)、[01. Bash 命令行与 Git 版本控制](../docs/01-bash-and-git.md)
- Windows 环境提示：本实验请在 `MSYS2 UCRT64` 终端中执行脚本与 Git 命令；编写 `collect.sh` 时请将编辑器换行符设置为 `LF`（若保存为 `CRLF`，Bash 执行时会报 `$'\r': command not found` 等错误）。

---

## 1. 初始化实验目录

进入 `lab0-bash-git/` 目录，运行初始化脚本：

```bash
python3 starter/setup_lab0.py
```

脚本会在 `lab0-bash-git/workspace/` 下创建两个任务目录：
- `workspace/maze/`：用于 Part A（Bash 查找与排序去重）
- `workspace/git_rescue/`：用于 Part B（Git 历史恢复与冲突合并）

说明：初始化脚本仅为 `workspace/git_rescue` 这个练习仓库写入了仓库级（`--local`）匿名提交身份（`Student <student@cpp-gitlet.local>`），不会修改你的全局 Git 配置，但会覆盖全局身份在该仓库中的继承；如需核对生效配置，可在仓库内运行 `git config --list --show-origin`。

> ⚠️ **重置会换掉当前练习目录。** 普通重跑会保留进度。确实要重做时，先退出练习仓库，回到 `lab0-bash-git/` 运行 `python3 starter/setup_lab0.py --force`。脚本只会重建带有效实验标记的工作区，旧目录会完整保存在输出所示的 `workspace.backup-…/workspace/` 中。遇到未识别的同名目录时先核对内容，手动改名保留。重做后应重新生成 `tokens.txt` 并导出历史。

---

## 2. Part A：编写 `collect.sh` 收集线索行

`workspace/maze/` 包含多层嵌套子目录（其中部分目录名和文件名含空格），散布着 `.log`、`.txt`、`.tmp`、`.md` 等多种文件。其中只有以 `.log` 结尾的普通文件里包含有效线索行，每条有效线索独成一行，格式类似：

```text
SECRET_TOKEN:phoenix-42
```

注意：非 `.log` 文件里存在干扰性的 `SECRET_TOKEN:` 行，必须忽略；不同 `.log` 文件中可能出现重复的线索行。

### 任务要求

在 `lab0-bash-git/` 目录下创建可执行脚本 `collect.sh`：
1. 接收两个位置参数：`$1` 为待扫描的目标目录路径，`$2` 为输出文件路径（两者路径均可能含空格）。
2. 递归查找 `$1` 下所有以 `.log` 结尾的普通文件，筛选其中包含 `SECRET_TOKEN:` 的行（不要附加文件名前缀）。
3. 将筛出的整行去重并按字典序排序（`sort -u`）后写入 `$2`。
4. 当 `$1` 中没有任何 `.log` 文件，或 `.log` 文件中没有任何匹配 `SECRET_TOKEN:` 的行时，也必须正常创建空输出文件 `$2` 并以退出码 `0` 结束（按 [01. Bash 命令行与 Git 版本控制](../docs/01-bash-and-git.md) 中的 `find ... | sort -u > "$2"` 管道写法即可天然满足；注意若脚本开启了 `set -o pipefail`，无匹配时 `grep` 返回 `1` 会导致管道报错退出，需要显式处理如 `|| true`）。
5. 输出重定向会清空同名文件，请先确认 `tokens.txt` 没有需要保留的内容。赋予可执行权限，并对默认迷宫运行一次以生成 `lab0-bash-git/tokens.txt`：
   ```bash
   chmod +x collect.sh
   ./collect.sh workspace/maze tokens.txt
   cat tokens.txt
   ```

请勿在脚本中硬编码默认目录或默认结果。评测时脚本会对包含随机内容、空目录和空格路径的新目录进行调用测试。

### 运行与输出样例

假设某几个 `.log` 文件中有如下内容：

```text
[2026-03-10 08:00:01] INFO Boot sequence complete
SECRET_TOKEN:silver-falcon-23
SECRET_TOKEN:amber-beacon-17
SECRET_TOKEN:silver-falcon-23
```

对上面这些日志文件运行 `./collect.sh` 后，输出文件会按字典序排列并去掉重复项：

```text
SECRET_TOKEN:amber-beacon-17
SECRET_TOKEN:silver-falcon-23
```

对默认迷宫运行 `./collect.sh workspace/maze tokens.txt` 后，用 `cat tokens.txt` 自查应能看到 8 行不重复、按字典序排列的 `SECRET_TOKEN:...` 行。

---

## 3. Part B：恢复 `workspace/git_rescue` 仓库

进入 `workspace/git_rescue`，该仓库包含两个需要处理的问题：
1. 此前有人在 `main` 分支提交了包含 `treasure.txt` 的提交（提交说明包含 `Add secret treasure`），随后执行了 `git reset --hard HEAD~1`，使该提交从当前分支日志中消失。
2. 仓库中另有一个分支 `feature/shield`，修改了 `config.txt`，与 `main` 分支上的 `config.txt` 存在合并冲突。

### 任务要求

动手修改前，建议先在 `workspace/git_rescue` 中用以下命令查看仓库现状（确认当前分支、分支分叉关系以及被 `reset` 掉的提交 hash）：

```bash
cd workspace/git_rescue
git status
git log --oneline --graph --all
git reflog
```

在 `workspace/git_rescue` 的 `main` 分支上完成以下操作（请保留原有历史提交如 `Initial commit`、`Switch mode to production` 及其提交说明完整，不要修改或重写已有历史说明）：
1. 通过 `git reflog` 定位丢失的 `Add secret treasure` 提交，将其恢复到 `main` 分支历史中（例如使用 `git cherry-pick <commit_id>`），确保 `treasure.txt` 被正常追踪且内容完整。
2. 在 `main` 分支上执行 `git merge feature/shield`，手动解决 `config.txt` 的冲突。删除所有冲突标记（`<<<<<<<`、`=======`、`>>>>>>>`）后，期望的 `config.txt` 完整内容为：
   ```text
   APP=gitlet-lab
   MODE=production
   SHIELD=enabled
   ```
3. 执行 `git add config.txt` 并完成合并提交（`git commit --no-edit`，使用 Git 默认的合并提交说明，无需打开编辑器），保证最终状态满足：
   - 当前检出分支为 `main`
   - `git status` 显示工作区干净
   - `feature/shield` 已真正合并为 `main` 的祖先（用 `git log --oneline --graph --all` 可以看到双父合并提交）

---

## 4. 本地自测

从 `workspace/git_rescue` 执行 `cd ../../..` 回到外层课程根目录。用 `pwd` 确认位置后运行

```bash
python3 scripts/run_tests.py --lab lab0
```

## 5. 把练习历史交到 GitHub

> 📌 **只推送外层代码会漏交 Part B。** 在外层根目录执行下列命令，导出练习仓库的 `main` 和 `feature/shield` 分支。再次导出会更新已有的同名 bundle，导出前请先检查练习仓库中没有个人文件。

```bash
python3 lab0-bash-git/starter/lab0_history.py &&
git add -- lab0-bash-git/collect.sh lab0-bash-git/tokens.txt lab0-bash-git/git_rescue.bundle
```

按[GitHub 交卷指南](../docs/05-submit.md)提交并推送，使用新克隆验证结果。若只完成一部分，指南也给出了分开提交的方法。不要直接提交 `workspace/`。

全部通过后，可以继续阅读 [02. 从 C 到现代 C++17 与轻量面向对象](../docs/02-cpp-from-c-and-oop.md)。
