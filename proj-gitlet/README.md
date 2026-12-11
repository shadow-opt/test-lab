# Project: C++ Gitlet

- 预计耗时：集中投入约 5 到 7 天；课余自学建议 1 到 2 周，按阶段推进
- 前置阅读：[03. CMake、文件系统与对象持久化](../docs/03-cmake-filesystem-persistence.md)、[04. Gitlet 架构设计指南](../docs/04-gitlet-architecture.md)
- 前置准备：动手编码前请先填写 [DESIGN.md](DESIGN.md)
- 范围说明：本实验共 10 条命令，按 Stage 0 -> Stage 1 -> Stage 2（必做）与 Stage 3（Bonus 选做）分层验收，不包含 `remote` 相关命令。所有命令仅管理当前工作目录（CWD）下的普通文件，不要求递归处理子目录。

---

## 骨架文件导览

`proj-gitlet/` 目录中各文件分工如下：
- `src/main.cpp`：已完成全部命令的参数个数检查、分发以及顶层异常捕获（出错打印到 `stderr` 并返回 `1`），无需修改。
- `include/Repository.hpp`：定义 `Repository` 类及各命令对应的静态方法接口（签名固定，请勿修改）。
- `src/Repository.cpp`：所有命令的默认实现入口。如果希望拆分成多个模块（如 `Commit.hpp/.cpp`、`StagingArea.hpp/.cpp`），可以把新增源文件加入 `proj-gitlet/CMakeLists.txt` 的 `add_executable(gitlet ...)` 列表中。
- `DESIGN.md`：动手前用于梳理磁盘目录结构、序列化格式与关键边界的设计笔记。

---

## 通用命令行约定

1. 正常输出与退出码：以下规格中的正常结果与状态提示均打印到 `stdout`（`std::cout`），并以退出码 `0` 结束。
2. 错误处理（UNIX 约定）：遇到前置检查失败或非法状态时，向 `stderr` 打印一条简短可读的错误提示并以**非零退出码**结束——在 `Repository` 各函数中直接 `throw std::runtime_error("...");` 即可，[src/main.cpp](src/main.cpp) 会在最外层统一打印到 `std::cerr` 并返回 `1`。
   - 自动化测试只校验出错时返回非零退出码、`stderr` 非空以及仓库/工作区保持完整不变，**不要求逐字背诵英文报错句式**。
3. 通用前置条件：
   - 除 `init` 外的所有命令，在未初始化的目录（不存在 `.gitlet/` 目录）执行时均应报错退出，且不得创建 `.gitlet/`。
   - 若参数缺失、命令名未知或参数个数不对，`src/main.cpp` 已直接向 `stderr` 报错并返回 `1`。
4. 时间戳格式：统一使用 `utils::formatUtcTimestamp()` / `utils::currentUtcTimestamp()` 生成固定 UTC 时间字符串（如 `Thu Jan 01 00:00:00 1970 +0000`），避免本机时区影响输出格式。
5. 文件名与提交信息：`<file name>` 必须是当前工作目录（CWD）下的裸文件名（不能包含 `/`、`\` 或写成 `./a.txt`、`sub/a.txt` 等路径形式）。被追踪的文件名可能包含空格（如 `my file.txt`），提交信息（`<message>`）可能包含空格、`=` 或换行符。请确保纯文本序列化/反序列化不会因此错位。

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
- 创建分支 `master` 指向初始提交，并将 `HEAD` 指向 `master`（注意：前面真实 Git 演练使用 `main`，但本实验为对齐经典 Gitlet 规格与测试，初始分支名固定为 `master`，请勿写成 `main`）。
- 若 `.gitlet/` 已存在：报错退出（例如 `A Gitlet version-control system already exists in the current directory.`）。

### 2. `./gitlet add <file name>`
- 将工作区普通文件 `<file name>` 的当前副本加入暂存区（addition）。
- 如果该文件此前被标记为待删除（removal），取消其删除标记。
- 如果该文件的当前内容与当前 `HEAD` Commit 中的版本完全一致，则不将其加入 addition（如果它已在 addition 中，则移出）。
- 若工作区不存在该普通文件：报错退出（例如 `File does not exist.`）。

### 3. `./gitlet commit <message>`
- 基于当前 `HEAD` Commit 的文件映射，应用暂存区的 addition 与 removal，创建新提交（父提交为当前 `HEAD`，时间戳为当前 UTC 时间），更新当前分支指针并清空暂存区。
- 若传入空提交信息（`./gitlet commit ""`）：报错退出（例如 `Please enter a commit message.`）。
- 若暂存区没有任何新增或删除记录：报错退出（例如 `No changes added to the commit.`）。

### 4. `./gitlet rm <file name>`
- 若文件在 addition 暂存区中：将其移出 addition。
- 若文件被当前 `HEAD` Commit 追踪：将其加入 removal 暂存区，并从工作区中删除该文件（若工作区存在）。注意：如果文件仅仅出现在 addition 中而未被 `HEAD` 追踪，只取消暂存，**不要删除工作区文件**。
- 若文件既不在 addition 中，也不被当前 `HEAD` Commit 追踪：报错退出（例如 `No reason to remove the file.`）。

### 5. `./gitlet log`
- 从当前 `HEAD` 出发，沿第一父提交链一直回溯到初始提交，按如下格式输出到 `stdout`：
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

### 6. `./gitlet status`
- 按以下三个区块输出到 `stdout`：其中各区块内的条目均按条目名称本身（Branches 按不含 `*` 前缀的分支名）的标准 ASCII 字典序升序排列，当前分支名前加 `*`：
  ```text
  === Branches ===
  dev
  *master

  === Staged Files ===
  wug.txt

  === Removed Files ===
  goodbye.txt

  ```

### 终端交互与手工排查示例

在课程仓库外部的临时目录中按 `init -> add -> commit -> log -> status` 走一遍完整流程，能最快发现格式或持久化问题（在 Windows `MSYS2 UCRT64` 中，`/tmp/gitlet_demo` 位于 `<MSYS2安装目录>\tmp\gitlet_demo`，构建出的 `gitlet.exe` 在 MSYS2 Bash 里写成 `gitlet` 或 `gitlet.exe` 均可运行；请不要在 `test-lab` 源码目录内直接执行 `gitlet init`）：

```bash
cmake --build build --target gitlet
GITLET_BIN="$(pwd)/build/proj-gitlet/gitlet"   # $(pwd) 会展开为当前目录的绝对路径

rm -rf /tmp/gitlet_demo && mkdir -p /tmp/gitlet_demo && cd /tmp/gitlet_demo
"$GITLET_BIN" init
printf "This is a wug.\n" > wug.txt
"$GITLET_BIN" add wug.txt
"$GITLET_BIN" commit "added wug"
"$GITLET_BIN" log
"$GITLET_BIN" status
```

如果测试失败，可以直接检查 `.gitlet/` 下的实际文件内容（以下路径为示意，实际文件名以你在 `DESIGN.md` 中设计的磁盘布局为准）来核对每一步写入是否符合预期：

```bash
ls -la .gitlet
cat .gitlet/HEAD
cat .gitlet/refs/heads/master
```

阶段自测（先切回 `test-lab` 仓库根目录再运行）：
```bash
cd -   # 切回上一个所在目录（或手动 cd /path/to/test-lab）
python3 scripts/run_tests.py --lab gitlet --stage 1
```

---

## Stage 2：分支与时间旅行（必做）

### 7. `./gitlet checkout`（三种形式）
1. `./gitlet checkout -- <file name>`
   - 将当前 `HEAD` Commit 中的 `<file name>` 写回工作区（覆盖同名文件），不修改暂存区。
   - 若文件不在 `HEAD` Commit 中：报错退出。
2. `./gitlet checkout <commit id> -- <file name>`
   - 使用完整 40 位十六进制 Commit ID（`0-9`、`a-f`）查找历史提交并将该提交中的 `<file name>` 写回工作区，不修改暂存区。
   - 若对应提交不存在或该提交不含该文件：报错退出。
3. `./gitlet checkout <branch name>`
   - 若分支不存在或目标分支就是当前分支：报错退出。
   - 未追踪文件保护：若工作区存在未被当前 `HEAD` Commit 追踪、但会被目标分支覆盖的文件，报错退出并**保持原状**（先完整检查再写盘，出错时不得改动任何工作区文件、分支指针或暂存区）。
   - 否则：将目标分支 HEAD Commit 中的全部文件写入工作区，删除当前分支追踪但目标分支不存在的文件，清空暂存区，并将 `HEAD` 更新为 `<branch name>`。

### 8. `./gitlet branch <branch name>`
- 在当前 `HEAD` Commit 上创建新分支（不切换当前分支）。
- 本实验只使用单层简单分支名（不得为空、`.` 或 `..`，且不得包含 `/` 或 `\`）；若分支名非法或同名分支已存在，均报错退出。

### 9. `./gitlet reset <commit id>`
- 按完整 40 位十六进制 Commit ID 查找目标提交；若不存在，报错退出。
- 执行未追踪文件保护检查（同 `checkout <branch>`，中止时不改动任何文件与状态）。
- 按目标 Commit 更新工作区文件并删除不在目标 Commit 中的原追踪文件，移动当前分支指针至该 Commit，清空暂存区。

阶段自测（单独验证 Stage 2，或一次性验证全部必做 Stage 0–2）：
```bash
python3 scripts/run_tests.py --lab gitlet --stage 2     # 仅运行 Stage 2 测试
python3 scripts/run_tests.py --lab gitlet --stage core  # 运行全部必做测试（Stage 0-2）
```

---

## Stage 3：DAG 三方合并（Bonus 选做）

本阶段为选做进阶任务。未完成 Stage 3 不会影响 Stage 0–2 必做部分的验收通过。

### 10. `./gitlet merge <branch name>`

1. 前置错误检查（均报错退出且返回非零退出码）：
   - 暂存区非空（`addition` 或 `removal` 非空）。
   - 目标分支不存在。
   - 目标分支等于当前分支（试图与自身合并）。
2. 计算分叉点（Split Point）：
   - 在提交历史 DAG 中用 BFS 找出同时属于当前分支与目标分支的公共祖先（排除同时作为其他公共祖先之父提交的更老节点后），沿父链距离当前分支 HEAD 边数最少的一个（若存在多个等距的最新公共祖先，按 Commit ID 字典序最小者取确定结果即可）。
   - 若分叉点等于 `given`：向 `stdout` 输出 `Given branch is an ancestor of the current branch.` 并以退出码 `0` 结束。
   - 若分叉点等于 `current`：快进合并——按 `given` 的快照更新工作区（需先检查未追踪文件；若被未追踪文件阻挡则报错退出并保持原状），将当前分支指针推进到 `given`，清空暂存区，向 `stdout` 输出 `Current branch fast-forwarded.` 并以退出码 `0` 结束。
3. 未追踪文件保护：
   - 若工作区存在未被当前 `HEAD` 追踪且会被本次 `merge` 覆盖或写入冲突的文件，报错退出并保持原状（先完整检查再动磁盘，出错时不得改动任何文件与状态）。
4. 逐文件三方哈希比较（文件级比较，不做行级 diff）：
   - 仅在 `given` 修改（相对于分叉点）：采用 `given` 版本写入工作区并更新快照。
   - 仅在 `current` 修改：保持不变。
   - 两侧改动完全一致（哈希相同，或两侧均已删除）：保持不变。
   - 仅在 `current` 新增：保持不变。
   - 仅在 `given` 新增：采用 `given` 版本写入工作区并更新快照。
   - 分叉点存在、`current` 未改、`given` 删除：从工作区删除并从快照移除。
   - 分叉点存在、`given` 未改、`current` 删除：保持删除。
   - 冲突（两侧以不同方式修改，包括一改一删或双新增不同内容）：按下面精确公式拼接冲突内容（某侧文件为空或被删除时对应字符串为 `""`，**不要**在 `current_content` 或 `given_content` 后面额外补 `\n`，结尾 `>>>>>>>` 后紧跟一个 `\n`），覆盖工作区文件并记入新提交快照：
     ```cpp
     std::string merged = "<<<<<<< HEAD\n" + current_content + "=======\n" +
                          given_content + ">>>>>>>\n";
     ```
     例如，当 `current` 内容为 `"master-f\n"`、`given` 内容为 `"other-f\n"` 时（原文件自带末尾换行），拼接结果为：
     ```text
     <<<<<<< HEAD
     master-f
     =======
     other-f
     >>>>>>>
     ```
     如果 `current` 为 `"master-f\n"` 而 `given` 删除了该文件（`given_content == ""`），拼接结果则为：
     ```text
     <<<<<<< HEAD
     master-f
     =======
     >>>>>>>
     ```
     （如果原文件内容末尾本身没有 `\n`，`=======` 或 `>>>>>>>` 就会直接紧跟在原内容最后一个字符之后，严格按上述字符串拼接公式实现即可。）
5. 生成合并提交：
   - 自动创建一个包含两个父提交（`[current_id, given_id]`）的新提交，提交信息为 `Merged <given branch name> into <current branch name>.`，清空暂存区。
   - 如果本次合并出现过至少一处冲突，向 `stdout` 输出：`Encountered a merge conflict.`（以退出码 `0` 结束）。

Bonus 专项测试与全量分层测试：
```bash
python3 scripts/run_tests.py --lab gitlet --stage 3
python3 scripts/run_tests.py --lab gitlet
```
