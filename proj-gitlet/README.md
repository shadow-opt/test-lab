# Project: C++ Gitlet

- 预计耗时：集中投入约 5 到 7 天；课余自学建议 1 到 2 周，按阶段推进
- 前置阅读：[04. Gitlet 架构设计指南](../docs/04-gitlet-architecture.md)
- 前置准备：动手编码前请先填写 [DESIGN.md](DESIGN.md)
- 范围说明：本实验按 Stage 0 -> Stage 1 -> Stage 2（必做）与 Stage 3（Bonus 选做）分层验收，不包含 `remote` 相关命令。所有命令仅管理当前工作目录（CWD）下的普通文件，不要求递归处理子目录。

---

## 骨架文件导览

`proj-gitlet/` 目录中各文件分工如下：
- `src/main.cpp`：已完成 13 条命令的参数个数检查与分发，无需修改。
- `include/Repository.hpp`：定义 `Repository` 类及 13 条命令的静态方法接口（签名固定，请勿修改）。
- `src/Repository.cpp`：所有命令的默认实现入口；主要工作在这里完成。如果希望拆分成多个模块（如 `Commit.hpp/.cpp`、`Index.hpp/.cpp`），可以把新增文件加入 `proj-gitlet/CMakeLists.txt` 的 `add_executable(gitlet ...)` 列表中。
- `DESIGN.md`：动手前用于梳理磁盘目录结构、序列化格式与关键边界的设计笔记。

---

## 通用命令行约定

1. 退出码与输出流：下列规格中定义的所有正常结果与错误提示均输出到 stdout（末尾换行），并以退出码 `0` 结束。
2. 通用错误检查（参数分发已在 `src/main.cpp` 中提供）：
   - 无参数：`Please enter a command.`
   - 未知命令：`No command with that name exists.`
   - 参数个数错误：`Incorrect operands.`
   - 执行除 `init` 以外的命令时，当前目录不存在 `.gitlet/`：`Not in an initialized Gitlet directory.`
3. 时间戳格式：统一使用 `utils::formatUtcTimestamp()` / `utils::currentUtcTimestamp()` 生成固定 UTC 时间字符串（如 `Thu Jan 01 00:00:00 1970 +0000`），避免不同操作系统的本地时区缩写导致测试失败。

---

## Stage 0：起步里程碑（必做）

在实现暂存区与分支之前，先打通最基础的跨进程对象持久化：
- 实现 `Commit` 对象的纯文本序列化与反序列化、SHA-1 ID 计算与磁盘读写。
- 实现 `init`（写入初始 Commit、创建 `master` 分支与 `HEAD`）与 `log`（在新进程中读回初始 Commit 并打印）。

完成 Stage 0 后，立即运行以下命令验证底座是否可靠：
```bash
python3 scripts/run_tests.py --lab gitlet --stage 0
```

---

## Stage 1：单分支核心版本控制（必做）

### 1. `./gitlet init`
- 在当前目录创建 `.gitlet/` 仓库并写入初始提交：
  - message：`initial commit`
  - timestamp：Unix epoch 0（`Thu Jan 01 00:00:00 1970 +0000`）
  - 无父提交、无追踪文件
- 创建分支 `master` 指向初始提交，并将 `HEAD` 指向 `master`。
- 若 `.gitlet/` 已存在，输出：`A Gitlet version-control system already exists in the current directory.`

### 2. `./gitlet add <file name>`
- 将工作区文件 `<file name>` 的当前副本加入暂存区（addition）。
- 如果该文件此前被标记为待删除（removal），取消其删除标记。
- 如果该文件的当前内容与当前 `HEAD` Commit 中的版本完全一致，则不将其加入 addition（如果它已在 addition 中，则移出）。
- 若工作区不存在该文件，输出：`File does not exist.`

### 3. `./gitlet commit <message>`
- 基于当前 `HEAD` Commit 的文件映射，应用暂存区的 addition 与 removal，创建新提交（父提交为当前 `HEAD`，时间戳为当前 UTC 时间），更新当前分支指针并清空暂存区。
- 缺少参数直接运行 `./gitlet commit` 时，已由 `src/main.cpp` 输出 `Incorrect operands.`；如果传入空字符串 `./gitlet commit ""`，则应输出 `Please enter a commit message.`。
- 若暂存区没有任何新增或删除记录，输出：`No changes added to the commit.`

### 4. `./gitlet rm <file name>`
- 若文件在 addition 暂存区中，将其移出 addition。
- 若文件被当前 `HEAD` Commit 追踪，将其加入 removal 暂存区，并从工作区中删除该文件（若工作区存在）。
- 若文件既不在 addition 中，也不被当前 `HEAD` Commit 追踪，输出：`No reason to remove the file.`

### 5. `./gitlet log`
- 从当前 `HEAD` 出发，沿第一父提交链一直回溯到初始提交，按如下格式输出：
  ```text
  ===
  commit a0da1ea5a15ab533bf08c4688894322e0690f74a
  Date: Thu Nov 09 17:01:33 2017 +0000
  A commit message.

  ```
- 如果某条提交是合并提交（有 2 个父提交），在 `commit <id>` 和 `Date:` 之间插入 `Merge:` 行（分别取两个父提交 ID 的前 7 位）：
  ```text
  ===
  commit e83c5163316f89bfbde7d9ab23ca2e25604af290
  Merge: 4975af1 2c1ead1
  Date: Thu Nov 09 17:01:33 2017 +0000
  Merged feat into master.

  ```

### 6. `./gitlet global-log`
- 以任意顺序打印 `.gitlet/commits/` 中的所有历史提交，单条格式与 `log` 相同。

### 7. `./gitlet find <commit message>`
- 打印所有提交信息与 `<commit message>` 精确相等的 Commit ID，每行一个。
- 若无任何匹配，输出：`Found no commit with that message.`

### 8. `./gitlet status`
- 按以下区块和标准 ASCII 字典序输出（当前分支名前加 `*`）：
  ```text
  === Branches ===
  *master
  other-branch

  === Staged Files ===
  wug.txt

  === Removed Files ===
  goodbye.txt

  === Modifications Not Staged For Commit ===

  === Untracked Files ===

  ```
- 说明：前三个区块为必测内容；后两个区块（`Modifications Not Staged For Commit` 和 `Untracked Files`）为可选补充，但需保留标题行与空行。

### 终端交互与手工排查示例

在临时目录中按 `init -> add -> commit -> log -> status` 走一遍完整流程，能最快发现格式或持久化问题（Windows MSVC 下对应 `build\proj-gitlet\Debug\gitlet.exe`）：

```bash
cmake --build build --target gitlet
GITLET_BIN="$(pwd)/build/proj-gitlet/gitlet"

mkdir -p /tmp/gitlet_demo && cd /tmp/gitlet_demo
"$GITLET_BIN" init
printf "This is a wug.\n" > wug.txt
"$GITLET_BIN" add wug.txt
"$GITLET_BIN" commit "added wug"
"$GITLET_BIN" log
"$GITLET_BIN" status
```

如果测试失败，可以直接检查 `.gitlet/` 下的实际文件内容（如 `HEAD`、分支指针、暂存区和 Commit 对象文件）来核对每一步写入是否符合预期：

```bash
ls -la .gitlet
cat .gitlet/HEAD
cat .gitlet/refs/heads/master
```

阶段自测：
```bash
python3 scripts/run_tests.py --lab gitlet --stage 1
```

---

## Stage 2：分支与时间旅行（必做）

### 9. `./gitlet checkout`（三种形式）
1. `./gitlet checkout -- <file name>`
   - 将当前 `HEAD` Commit 中的 `<file name>` 写回工作区（覆盖同名文件），不修改暂存区。
   - 若文件不在 `HEAD` Commit 中：`File does not exist in that commit.`
2. `./gitlet checkout <commit id> -- <file name>`
   - 支持完整 40 位 Commit ID 或不少于 6 位的唯一前缀。
   - 非十六进制 Commit ID、或磁盘上对应路径不是普通文件时，均按不存在处理。
   - 若未找到唯一匹配的提交：`No commit with that id exists.`
   - 若该提交不含该文件：`File does not exist in that commit.`
3. `./gitlet checkout <branch name>`
   - 若分支不存在（包括对应路径不是普通文件的情况）：`No such branch exists.`
   - 若目标分支就是当前分支：`No need to checkout the current branch.`
   - 未追踪文件保护：若工作区存在未被当前 `HEAD` Commit 追踪、但会被目标分支覆盖的文件，输出 `There is an untracked file in the way; delete it, or add and commit it first.` 并中止操作。
   - 否则：将目标分支 HEAD Commit 中的全部文件写入工作区，删除当前分支追踪但目标分支不存在的文件，清空暂存区，并将 `HEAD` 更新为 `<branch name>`。

### 10. `./gitlet branch <branch name>`
- 在当前 `HEAD` Commit 上创建新分支（不切换当前分支）。
- 本实验只使用单层简单分支名（不得为空、`.` 或 `..`，且不得包含 `/` 或 `\`）；若传入非法分支名，输出 `Incorrect operands.`。
- 若同名分支已存在：`A branch with that name already exists.`

### 11. `./gitlet rm-branch <branch name>`
- 删除指定分支指针（不删除其指向的历史提交）。
- 若分支不存在：`A branch with that name does not exist.`
- 若试图删除当前所在分支：`Cannot remove the current branch.`

### 12. `./gitlet reset <commit id>`
- 支持短 Commit ID 唯一前缀匹配；非十六进制 Commit ID 或非普通文件均按不存在处理，输出：`No commit with that id exists.`
- 执行未追踪文件保护检查（同 `checkout <branch>`）。
- 按目标 Commit 更新工作区文件并删除不在目标 Commit 中的原追踪文件，移动当前分支指针至该 Commit，清空暂存区。

阶段自测（验证全部必做 Stage 0–2）：
```bash
python3 scripts/run_tests.py --lab gitlet --stage 2
python3 scripts/run_tests.py --lab gitlet --stage core
```

---

## Stage 3：DAG 三方合并（Bonus 选做）

本阶段为选做进阶任务。未完成 Stage 3 不会影响 Stage 0–2 必做部分的验收通过。

### 13. `./gitlet merge <branch name>`

1. 前置检查（按顺序执行）：
   - 暂存区非空：`You have uncommitted changes.`
   - 目标分支不存在：`A branch with that name does not exist.`
   - 目标分支等于当前分支：`Cannot merge a branch with itself.`
2. 计算分叉点（Split Point）：
   - 在提交历史 DAG 中找出当前分支与目标分支的“最新公共祖先”（在所有公共祖先中，排除掉同时作为其他公共祖先之祖先的较老提交；若仍有多个候选，取按边数距离当前分支 HEAD 最近的一个）。
   - 若分叉点等于 `given`：输出 `Given branch is an ancestor of the current branch.` 并结束。
   - 若分叉点等于 `current`：按 `given` 的快照更新工作区（需先检查未追踪文件），将当前分支指针直接推进到 `given`，清空暂存区，输出 `Current branch fast-forwarded.` 并结束。
3. 未追踪文件保护：
   - 若工作区存在未被当前 `HEAD` 追踪且会被本次 merge 覆盖或删除的文件，输出 `There is an untracked file in the way; delete it, or add and commit it first.` 并中止。
   - 注意：如果某文件在分叉点存在，但当前分支与目标分支都已将其删除，本次合并不会触碰工作区中的同名未追踪文件，因此不应拦截。
4. 逐文件三方哈希比较（文件级比较，不做行级 diff）：
   - 仅在 `given` 修改（相对于分叉点）：采用 `given` 版本写入工作区并暂存。
   - 仅在 `current` 修改：保持不变。
   - 两侧改动完全一致（哈希相同，或两侧均已删除）：保持不变。
   - 仅在 `current` 新增：保持不变。
   - 仅在 `given` 新增：采用 `given` 版本写入工作区并暂存。
   - 分叉点存在、`current` 未改、`given` 删除：从工作区删除并标记移除。
   - 分叉点存在、`given` 未改、`current` 删除：保持删除。
   - 冲突（两侧以不同方式修改，包括一改一删或双新增不同内容）：用整文件冲突标记覆盖工作区文件并暂存（若某侧文件为空或被删除，则对应区域为空字符串；结尾标记为 7 个 `>`）：
     ```text
     <<<<<<< HEAD
     (当前分支文件内容，若非空则保留原有内容)=======
     (目标分支文件内容，若非空则保留原有内容)>>>>>>>
     ```
5. 生成合并提交：
   - 自动创建一个包含两个父提交（`[current_id, given_id]`）的新提交，提交信息为 `Merged <given branch name> into <current branch name>.`，清空暂存区。
   - 如果本次合并出现过至少一处冲突，输出：`Encountered a merge conflict.`

Bonus 专项测试与全量分层测试：
```bash
python3 scripts/run_tests.py --lab gitlet --stage 3
python3 scripts/run_tests.py --lab gitlet
```
