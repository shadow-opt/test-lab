# Lab 0: Bash 文本处理与 Git 历史恢复

- 预计耗时：2 到 4 小时
- 前置阅读：[00. 开发环境配置](../docs/00-setup.md)、[01. Bash 命令行与 Git 版本控制](../docs/01-bash-and-git.md)
- Windows 环境提示：本实验需在 Git Bash 中执行脚本与 Git 命令；编写 `collect.sh` 时请将编辑器换行符设置为 `LF`（若保存为 `CRLF`，Bash 执行时会报 `'\r': command not found` 等错误）。

---

## 1. 初始化实验目录

进入 `lab0-bash-git/` 目录，运行初始化脚本：

```bash
python3 starter/setup_lab0.py
```

脚本会在 `lab0-bash-git/workspace/` 下创建两个任务目录：
- `workspace/maze/`：用于 Part A（Bash 查找与文本提取）
- `workspace/git_rescue/`：用于 Part B（Git 历史恢复与冲突合并）

如果操作失误需要重置环境，可运行 `python3 starter/setup_lab0.py --force` 重新生成。

---

## 2. Part A：编写 `collect.sh` 提取日志令牌

`workspace/maze/` 包含多层嵌套子目录（其中部分目录名和文件名含空格），散布着 `.log`、`.txt`、`.tmp`、`.md` 等多种文件。其中只有以 `.log` 结尾的普通文件里包含有效线索行，格式类似：

```text
[2026-03-10 09:10:00] INFO SECRET_TOKEN: phoenix-42
```

注意：非 `.log` 文件里存在干扰性的 `SECRET_TOKEN:` 行，必须忽略；不同 `.log` 文件中可能出现重复的 token，部分行尾可能带有多余空格或 `\r`。

### 任务要求

在 `lab0-bash-git/` 目录下创建可执行脚本 `collect.sh`：
1. 接收两个位置参数：`$1` 为待扫描的目标目录路径，`$2` 为输出文件路径（两者路径均可能含空格）。
2. 递归查找 `$1` 下所有以 `.log` 结尾的普通文件。
3. 筛选包含 `SECRET_TOKEN:` 的行，只提取 `SECRET_TOKEN:` 之后的 token 内容，去掉首尾空白字符与 `\r`。
4. 对提取结果去重，并按标准 ASCII 字典序（`LC_ALL=C sort -u`）排序后每行一个写入 `$2`。
5. 当 `$1` 中没有任何 `.log` 文件，或 `.log` 文件中没有任何匹配 `SECRET_TOKEN:` 的行时，也必须正常创建空输出文件 `$2` 并以退出码 `0` 结束（如果使用了 `set -euo pipefail`，注意 `grep` 在无匹配时会返回 `1`，可参考 [01. Bash 命令行与 Git 版本控制](../docs/01-bash-and-git.md) 中 `{ ... || true; }` 的处理方式）。
6. 赋予可执行权限，并对默认迷宫运行一次以生成 `lab0-bash-git/tokens.txt`：
   ```bash
   chmod +x collect.sh
   ./collect.sh workspace/maze tokens.txt
   cat tokens.txt
   ```

请勿在脚本中硬编码默认目录或默认结果。评测时脚本会对包含随机内容、空目录和空格路径的新目录进行调用测试。

### 运行与输出样例

假设某几个 `.log` 文件中有如下内容（包含重复项、行尾空格与 `\r`）：

```text
[2026-03-10 09:10:00] INFO SECRET_TOKEN: silver-falcon-23  
[2026-03-10 09:20:00] AUDIT SECRET_TOKEN: amber-beacon-17
[2026-03-10 09:30:00] AUDIT SECRET_TOKEN: silver-falcon-23
```

对上面这几行日志运行 `./collect.sh` 后，输出文件会按字典序排列并去掉重复与多余空白：

```text
amber-beacon-17
silver-falcon-23
```

对默认迷宫运行 `./collect.sh workspace/maze tokens.txt` 后，用 `cat tokens.txt` 自查应能看到 8 行不重复、按字典序排列的 token（形如 `amber-beacon-17`）。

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

在 `workspace/git_rescue` 的 `main` 分支上完成以下操作：
1. 通过 `git reflog` 定位丢失的 `Add secret treasure` 提交，将其恢复到 `main` 分支历史中（例如使用 `git cherry-pick <commit_id>`），确保 `treasure.txt` 被正常追踪且内容完整。
2. 在 `main` 分支上执行 `git merge feature/shield`，手动解决 `config.txt` 的冲突。删除所有冲突标记（`<<<<<<<`、`=======`、`>>>>>>>`）后，期望的 `config.txt` 完整内容为：
   ```text
   APP=gitlet-lab
   MODE=production
   SHIELD=enabled
   ```
3. 执行 `git add config.txt` 并完成合并提交（`git commit`），保证最终状态满足：
   - 当前检出分支为 `main`
   - `git status` 显示工作区干净
   - `feature/shield` 已真正合并为 `main` 的祖先（用 `git log --oneline --graph --all` 可以看到双父合并提交）

---

## 4. 本地自测

回到仓库根目录运行：

```bash
python3 scripts/run_tests.py --lab lab0
```
