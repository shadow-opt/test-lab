# 04. Gitlet 架构设计指南

在 Lab 1 里，类的头文件和成员函数已经替你搭好了架子；到了最终项目 Gitlet，除了 `src/main.cpp` 的命令行分发和 `include/Repository.hpp` 的命令入口之外，内部用什么数据结构、磁盘文件怎么组织、十条命令之间怎样维持一致状态，都交给你自己来设计。

动手写第一行代码之前，先花点时间把整套系统的画面在脑子里立起来，再把思路写进 `proj-gitlet/DESIGN.md`。

---

## 1. 先看整体画面：从单链表到提交树

为了看清 Gitlet 到底在管理什么，先从最简单的情形想起。

假设你的项目里只有一个文件 `wug.txt`。你编辑并提交了三次，历史里保存了三份不同时刻的快照：

```text
[Commit 0: initial] <--- [Commit 1: v1] <--- [Commit 2: v2] <--- [Commit 3: v3]
```

每个提交都保存着指向前一个提交（父提交）的引用——它本质上就是一条单链表。有了这条链表，想回退到第 2 个提交，只要找到节点 2，把里面记录的文件副本写回工作区，再删掉节点 3 里有而节点 2 里没有的文件就行。此时我们需要一个指针记住“当前在哪”——这就是 `HEAD`。

加上分支功能之后，链表分叉成了一棵提交树（合并后准确地说是 DAG）；每个 Commit 里记录元信息、父提交哈希以及文件名到 Blob 哈希的映射：

![Gitlet 提交树、Blob 快照与分支指针](images/gitlet-commit-tree.svg)

每条分支最前端都有一个分支指针（`master`、`dev`），`HEAD` 指向当前活跃分支。和真 Git 相比，Gitlet 做了一处简化：不支持 detached HEAD——`checkout <branch>` 移动 `HEAD` 指向目标分支，而 `reset <commit_id>` 直接移动当前分支指针，因此 `HEAD` 永远通过一条分支名间接指向某个 Commit。

还要牢记一条不变原则：提交节点一经创建就是不可变的（Immutable）。任何时候都不修改或删除已落盘的 Commit 和 Blob，只往对象库新增内容、挪动分支或 `HEAD` 指针。

---

## 2. 内部结构与磁盘布局

回忆第 1 讲看到的 Git 模型：所有数据归根结底就是不可变的 `objects` 和可变的 `references`。Gitlet 比真 Git 简化了三处：

- 不处理子目录，把快照映射直接存进 `Commit` 里，只管理当前工作目录（CWD）下的普通文件；
- 合并提交最多只有 2 个父提交；
- Commit 的元信息只保留 `timestamp` 和 `message`。

每个 Blob（文件原始字节）和每个 Commit 都用自身内容的 SHA-1 哈希（40 位小写十六进制字符串）作为全局唯一 ID。用哈希当文件名存进 `.gitlet/`，既让内容相同的文件天然共用同一个 Blob，也让“判断两个版本的文件内容是否相同”变成一次 $O(1)$ 字符串比较。

据此，`.gitlet/` 目录可以非常清晰地组织成下面这样：

```text
.gitlet/
├── HEAD                   # 纯文本，当前分支名，如 "master"
├── index                  # 纯文本，暂存区的 addition 映射与 removal 集合
├── refs/
│   └── heads/
│       ├── master         # 纯文本，该分支最新的 40 位 Commit ID
│       └── dev            # 纯文本，另一个分支的 40 位 Commit ID
├── commits/
│   └── <commit_id>        # 纯文本，序列化后的 Commit 对象
└── blobs/
    └── <blob_id>          # 二进制，文件的原始字节内容
```

代码组织上，你可以把 `Commit` 和 `StagingArea` 写成 `src/Repository.cpp` 里的辅助结构体，也可以拆成 `include/Commit.hpp`、`src/Commit.cpp` 等独立文件（别忘了把新 `.cpp` 加进 `proj-gitlet/CMakeLists.txt`）。

---

## 3. 先打通 Stage 0：单个 Commit 的跨进程读写

做大型 CLI 项目最有效率的推进方式是先立住最小垂直切片：先只实现 `Commit` 的序列化/反序列化，以及 `init` 和 `log` 两条命令，立刻验证“进程 1 落盘，进程 2 读回”。

- 进程 1 运行 `./gitlet init`，创建 `.gitlet/` 目录，生成初始 Commit（`message = "initial commit"`，`timestamp = utils::formatUtcTimestamp(0)`，无父提交、无文件），落盘到 `commits/<id>`，把该 ID 写进 `refs/heads/master`，把 `"master"` 写进 `HEAD`。
- 进程 2 运行 `./gitlet log`，从 `HEAD` -> `refs/heads/master` -> `commits/<id>` 逐层读出并反序列化 `Commit`，按规定格式打印到 `stdout`。

在设计 `Commit` 的纯文本序列化格式时，有两处比第 3 讲里的两字段示例更棘手：文件名可能含空格（例如 `my file.txt`），提交说明 `message` 可能含空格、等号甚至换行符。下面这种格式能干净地避开这两个坑：

```text
timestamp=Thu Jan 01 00:00:00 1970 +0000
parent=a0da1ea5a15ab533bf08c4688894322e0690f74a
blob=9f8e7d6c5b4a39281706050403020100ffeeddcc a.txt
blob=1234567890abcdef1234567890abcdef12345678 my file.txt
message_begin
Fix bug in parser
key=value
```

实现 `Commit` 类（结构体）时参考以下三点设计思路：

1. **成员变量**：`message`（`std::string`）、`timestamp`（`std::string`）、`parents`（`std::vector<std::string>`）和 `blobs`（`std::map<std::string, std::string>`，存 `filename -> blob_id`）。
2. **序列化（定长哈希放前面）**：按固定顺序用 `std::ostringstream` 写出 `timestamp=`、每个 `parent=`、每个 `blob=<hash> <name>`，最后一行写 `message_begin\n` 再紧接原始 `message`（末尾不要额外补 `\n`，避免读回时多出一行空行）。把 40 位不含空格的哈希写在文件名之前，读取时只需找第一个 `' '` 就能安全切出带空格的文件名。
3. **反序列化（`rdbuf()` 接管正文）**：用 `std::istringstream` 配合 `while (std::getline(iss, line))` 逐行解析头部，顺手去掉行尾可能存在的 `'\r'`。每行用 `line.rfind("blob=", 0) == 0` 等判断前缀（第二参数 `0` 表示只检查下标 0 处）；一旦读到 `line == "message_begin"`，写：
   ```cpp
   std::ostringstream msg;
   msg << iss.rdbuf();   // rdbuf() 直接导出流里剩余未读的全部字节
   c.message = msg.str();
   break;
   ```
   这样无论 `message` 里有多少换行符和 `=` 都不会解析错位。

暂存区 `index` 同样可以用“哈希在前、文件名在后”的格式，例如每行写 `ADD <hash> <filename>` 或 `REM <filename>`（刚 `init` 完时 `index` 为空或不存在即表示暂存区为空；解析文件名时同样用 `find(' ')` + `substr`，不要用 `iss >>` 按空格拆词）。另外，读写 `HEAD` 和 `refs/heads/<branch>` 时记得去掉尾随 `\r` / `\n`，防止拼路径时混入换行符。

写完 `init` 和 `log` 后立刻运行 Stage 0 自测：

```console
$ python3 scripts/run_tests.py --lab gitlet --stage 0
```

这一关绿了，持久化底座就稳了。

---

## 4. 必做命令（Stage 1 & Stage 2）里容易想岔的细节

完整命令规格请对照 [proj-gitlet/README.md](../proj-gitlet/README.md)。这里重点提示四处最容易写反的逻辑：

### `add` 与 `rm` 如何配合维护暂存区

暂存区里维护两部分状态：`addition`（`std::map<std::string, std::string>`，待提交文件到 Blob 哈希）和 `removal`（`std::set<std::string>`，待取消追踪的文件名）。

做 `add <file>` 时，如果该文件在 `removal` 里，先移除删除标记。接着算出工作区文件当前的哈希，和当前 `HEAD` Commit 里该文件的哈希比对：如果完全一致，说明改动被改回原状，此时**不要**加入 `addition`，而且若它之前在 `addition` 中还要移出来，避免产生空提交；只有内容和 `HEAD` 不同（或未被追踪）时，才写 Blob 并存入 `addition`。

做 `rm <file>` 时必须分清两种身份：

- 若文件**只在 `addition` 里**（尚未进入 `HEAD` 快照）：只把它从 `addition` 移出，**不要**删除工作区里用户刚新建的文件。
- 若文件**已被 `HEAD` 追踪**：将它加入 `removal`（若同时在 `addition` 也一并移出），并调用 `utils::removeRegularFile` 从工作区删除该文件。
- 两者都不是，才通过 `throw std::runtime_error(...)` 报错退出。

### 切换快照的顺序与未追踪文件保护

`checkout <branch>` 和 `reset <commit_id>` 的工作区切换动作完全相同，适合抽成一个公共辅助函数 `applyCommitToWorkingDir(current, target)`，但操作顺序必须严格保证原子性：

1. 扫描工作区普通文件 `utils::plainFilenamesIn(cwd)`，检查是否存在“未被 `current` 追踪、却出现在 `target` 中”的文件。一旦发现，立刻 `throw std::runtime_error(...)` 中止，**在修改任何工作区文件之前退出**。
2. 预检全部通过后，再把 `target` 的所有文件写回工作区。
3. 将 `current` 里有、但 `target` 里没有的文件用 `utils::removeRegularFile` 删掉。
4. 清空暂存区 `index`。

最后，`checkout <branch>` 更新 `HEAD`，`reset <commit_id>` 更新当前分支指针。还要注意：单文件检出（`checkout -- <file>` 和 `checkout <id> -- <file>`）只覆写目标文件到工作区，**不得**清空暂存区，也不移动 `HEAD`。

### Commit ID、分支名、文件名校验与 `std::map`

- 本实验统一使用**完整 40 位小写十六进制 Commit ID**（`0-9`、`a-f`），先校验长度与字符范围，再用 `std::error_code ec; fs::is_regular_file(commitsDir() / id, ec)` 确认对象文件存在。
- 分支名使用单层简单名称（非空、非 `.` 或 `..`、不含 `/` 或 `\`）；检查已有分支是否存在时，建议与 `utils::plainFilenamesIn(headsDir())` 做精确字符串比对，避免在 Windows 大小写不敏感文件系统上把 `MASTER` 误认成 `master`。
- 文件名参数 `<file name>` 只接受当前工作目录（CWD）下的裸文件名（非空、非 `.` / `..` / `.gitlet`，且不含 `/` 或 `\`），避免把 `./a.txt` 和 `a.txt` 当成两个不同的快照键。
- `status` 的三个区块（Branches / Staged Files / Removed Files）要求按标准 ASCII 字典序输出，`Commit` 序列化也需要固定顺序。用 `std::map`、`std::set` 和 `utils::plainFilenamesIn()` 天然就是升序的。

---

## 5. Stage 3（选做 Bonus）：DAG 分叉点与三方合并

Stage 3 的 `merge <branch>` 为选做部分，不影响必做阶段（Stage 0–2）的通过判定。

执行合并前先完成三项前置检查（任一不满足均立即 `throw std::runtime_error(...)` 中止）：暂存区非空、目标分支不存在、或目标分支就是当前分支（不能与自身合并）。

### 寻找公共祖先（Split Point）

合并提交拥有两个父提交，提交历史构成一张有向无环图（DAG）。从两条分支找分叉点只需两次简单的 BFS：

1. 从 `currentId` 出发沿 `parents` 做 BFS，记录每个祖先到 `currentId` 的最短边数 `currentDist[id]`。
2. 从 `givenId` 出发沿 `parents` 做 BFS，收集祖先集合 `givenAncestors`，和 `currentDist` 取交集得到所有公共祖先。
3. 先排除掉同时是另一个公共祖先之父提交的更老节点，再在剩余公共祖先中选出 `currentDist[id]` 最小的一个（距离相同时可按 Commit ID 字典序打破平局）。

拿到 `splitId` 后先处理两种退化情形（均打印提示到 `stdout` 并以退出码 `0` 正常结束）：

- `splitId == givenId`：`given` 本身已是 `current` 的祖先，无需合并，输出 `Given branch is an ancestor of the current branch.` 结束。
- `splitId == currentId`：快进合并（Fast-Forward），调用 `applyCommitToWorkingDir(curCommit, givenCommit)` 并推进当前分支指针到 `givenId`，输出 `Current branch fast-forwarded.` 结束。

### 三方文件合并规则

其余情况需要合并文件改动。在改动任何工作区文件之前，先检查工作区中是否存在未被 `current` 追踪却会被本次 `merge` 覆盖或写入冲突的文件——若有则 `throw std::runtime_error(...)` 原子中止。

之后收集 `split`、`current`、`given` 三个快照的所有文件名并集，记每个文件在三处的 Blob 哈希为 `s`、`c`、`g`（不存在记为空串 `""`），全部合并规则只有 4 个分支：

1. `c == g`：两侧改法一致或均未改/均删除，保持不变。
2. `c == s`（且 `g != s`）：`current` 未动，仅 `given` 改、增或删。若 `g` 为空则删除工作区文件并从快照移除；否则写入 `given` 版本并更新快照。
3. `g == s`（且 `c != s`）：`given` 未动，仅 `current` 改或删，保留现状。
4. 其余情况（`c != s`、`g != s` 且 `c != g`）：发生冲突。用冲突标记拼出新内容（某侧被删除或空文件时对应位置为空串，注意结尾是 7 个 `>`）：
   ```cpp
   std::string merged = "<<<<<<< HEAD\n" + curContent + "=======\n" +
                        givenContent + ">>>>>>>\n";
   ```
   将 `merged` 存为新 Blob、覆写工作区文件并更新新提交快照，同时标记 `conflict = true`。

所有文件处理完毕后，创建包含双父提交 `{curId, givenId}`、信息为 `"Merged " + givenBranch + " into " + curBranch + "."` 的新提交，更新当前分支指针并清空暂存区；若发生过冲突，向 `stdout` 输出 `Encountered a merge conflict.`。

---

## 6. 建议推进顺序与调试办法

按阶段逐步验收：

```console
$ python3 scripts/run_tests.py --lab gitlet --stage 0     # 起步里程碑：init / log
$ python3 scripts/run_tests.py --lab gitlet --stage 1     # Stage 1 必做：单分支核心
$ python3 scripts/run_tests.py --lab gitlet --stage 2     # Stage 2 必做：分支与时间旅行
$ python3 scripts/run_tests.py --lab gitlet --stage core  # 一次性验收全部必做（Stage 0-2）
$ python3 scripts/run_tests.py --lab gitlet --stage 3     # Stage 3 选做 Bonus：merge
```

现在请先打开 [proj-gitlet/DESIGN.md](../proj-gitlet/DESIGN.md) 写下你的设计笔记，再对照 [proj-gitlet/README.md](../proj-gitlet/README.md) 开始编码。
