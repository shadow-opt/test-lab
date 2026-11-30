# 04. Gitlet 架构设计指南

在前面的 Lab 1 和 Lab 2 中，类的头文件和成员函数大多已经替你搭好了架子，你只需要把函数体填进去。到了最终项目 Gitlet，除了 `src/main.cpp` 的命令行分发和 `include/Repository.hpp` 的命令入口之外，内部用什么数据结构、磁盘文件怎么组织、十几条命令之间怎样维持一致状态，都交给你自己来设计。

动手写第一行代码之前，先花点时间把整套系统的画面在脑子里立起来，再把思路写进 `proj-gitlet/DESIGN.md`。

---

## 1. 先看整体画面：从单链表到提交树

为了看清 Gitlet 到底在管理什么，我们先从最简单的情形想起。

假设你的项目里只有一个文件 `wug.txt`。你编辑了它，做了一次提交；过一会儿又改了它，再做一次提交；接着改第三次，再提交一次。现在历史里一共保存了三份不同时刻的快照，我们可以把它们画成这样：

```text
[Commit 0: initial] <--- [Commit 1: v1] <--- [Commit 2: v2] <--- [Commit 3: v3]
```

每个提交都保存着指向前一个提交（父提交）的引用。这幅图眼熟吗？没错，它就是一条单链表。有了这条链表，想恢复到第 2 个提交时的文件状态，只要找到节点 2，把里面记录的文件副本写回工作区，再删掉节点 3 里有而节点 2 里没有的文件就行了。

现在假设我们真的回退到了节点 2，链表的最前端（节点 3）就不再代表我们当前所在的位置了。为此，我们需要一个指针来记住“当前在哪”——这就是 `HEAD` 指针。平常不断提交时，`HEAD` 一直跟着最新的节点往前走；执行 `reset` 回退时，它就跟着往回指。

如果 Gitlet 只能维护一条直线，那还挺简单。但它还有一个杀手锏：同时维护多条并行的开发路线。想象你在写一个大功能，突然想到 Plan A 和 Plan B 两种完全不同的实现思路，你想把两边都留着、随时切换。于是链表分叉了，长成了一棵提交树（合并之后更准确地说是 DAG）；每个 Commit 里面记着元信息、父提交哈希以及文件名到 Blob 哈希的映射：

![Gitlet 提交树、Blob 快照与分支指针](images/gitlet-commit-tree.svg)

每条分支最前端都有一个分支指针（`master`、`dev`），而 `HEAD` 指向当前活跃的那条分支。顺带一提：在真 Git 里可以只挪动 `HEAD` 进入所谓的 detached HEAD 状态，但 Gitlet 做了简化——`checkout <branch>` 切换分支、`reset <id>` 会连同当前分支指针一起移动，所以 Gitlet 中永远不会出现 detached HEAD。

最后记住一条核心性质：提交树里的节点是不可变的。一个 Commit 一旦创建，就永远不会再被修改或删除；我们只能不断往图里加入新节点、挪动分支指针。

---

## 2. 内部结构与磁盘布局

回忆我们在第 1 讲里看到的 Git 底层数据模型：所有数据归根结底就是不可变的 `objects` 和可变的 `references`。Gitlet 沿用了完全相同的架构，只是比真 Git 简化了三处：

- 不处理子目录，把 `tree` 直接融进 `Commit` 里，只管理当前工作目录（CWD）下的普通文件；
- 合并提交最多只有 2 个父提交（真 Git 允许任意多个）；
- Commit 的元信息只保留 `timestamp` 和 `message`。

和 Git 一样，每一个 Blob（文件原始字节）和每一个 Commit 都用自己内容的 SHA-1 哈希（40 位小写十六进制字符串）作为全局唯一的 ID。这带来两个立竿见影的好处：第一，直接拿 40 位哈希当文件名存进 `.gitlet/`，内容完全相同的两份文件自动共用同一个 Blob，不浪费空间；第二，想判断两个文件版本内容是否一致，只要比对它们的 SHA-1 字符串是否相等就行。（理论上两个不同内容撞出同一个 SHA-1 的概率大约是 $2^{-160}$，约等于 $10^{-48}$——所以这套系统在理论上存在极微小的碰撞可能，在实践中可以直接忽略。）

据此，整个 `.gitlet/` 目录在磁盘上只需要这几个文件和文件夹：

```text
.gitlet/
├── HEAD                   # 纯文本，内容为当前分支名，如 "master"
├── index                  # 纯文本，保存暂存区的 addition 映射和 removal 集合
├── refs/
│   └── heads/
│       ├── master         # 纯文本，内容为该分支最新的 40 位 Commit ID
│       └── dev            # 纯文本，另一个分支的 40 位 Commit ID
├── commits/
│   └── <commit_id>        # 纯文本，序列化后的 Commit 对象
└── blobs/
    └── <blob_id>          # 二进制，文件的原始字节内容
```

把 Commit 和 Blob 分别放进 `commits/` 和 `blobs/` 两个目录，既清爽又天然避免了对象类型混淆。

在代码组织上，你可以把 `Commit` 和 `StagingArea` 直接写成 `src/Repository.cpp` 里的结构体，也可以把它们拆成 `include/Commit.hpp`、`src/Commit.cpp` 等独立文件（记得把新增的 `.cpp` 加进 `proj-gitlet/CMakeLists.txt`）。

---

## 3. 先打通 Stage 0：单个 Commit 的跨进程读写

很多同学做 Gitlet 时容易一口气写完十个命令再第一次编译测试，结果连最基本的 Commit 存盘读盘都有 Bug，十几个报错混在一起根本无从查起。

更好的做法是先拿下 Stage 0 起步里程碑：只实现 `Commit` 的序列化/反序列化，以及 `init` 和 `log` 两条命令。

- 进程 1 运行 `./gitlet init`，构造初始 Commit（`message = "initial commit"`，`timestamp = utils::formatUtcTimestamp(0)`，无父提交、无文件），写入 `.gitlet/commits/<id>`，把该 ID 写入 `refs/heads/master`，把 `"master"` 写入 `HEAD`。
- 进程 2 运行 `./gitlet log`，从磁盘读回 `HEAD` -> `master` -> `commits/<id>`，反序列化出 `Commit` 对象并打印日志。

和 Lab 2 的 `Dog` 相比，`Commit` 多了两个棘手的地方：文件名里可能含空格（例如 `my file.txt`），提交说明 `message` 里可能含空格、等号甚至换行符。下面这种纯文本格式能干净地避开这两个坑：

```text
timestamp=Thu Jan 01 00:00:00 1970 +0000
parent_count=1
parent=a0da1ea5a15ab533bf08c4688894322e0690f74a
blob_count=2
blob=9f8e7d6c5b4a39281706050403020100ffeeddcc a.txt
blob=1234567890abcdef1234567890abcdef12345678 my file.txt
message_begin
Fix bug in parser
```

注意两个设计细节：第一，在 `blob=<hash> <filename>` 里把定长 40 位、绝对不含空格的哈希放在前面，把文件名放在后面，读回时只要找第一个空格就能安全切分；第二，把 `message` 放在最后一行的 `message_begin` 之后，读到 `message_begin` 时用 `msg << iss.rdbuf()` 把输入流里剩余的全部字符一次性倒进 `msg`（无论 `message` 里有没有空格、等号甚至换行符，都不会干扰前面字段的解析）。

一份参考写法如下：

```cpp
struct Commit {
    std::string message;
    std::string timestamp;
    std::vector<std::string> parents;
    std::map<std::string, std::string> blobs;  // filename -> blob_id

    std::string serialize() const {
        std::ostringstream oss;
        oss << "timestamp=" << timestamp << "\n";
        oss << "parent_count=" << parents.size() << "\n";
        for (const auto& p : parents) {
            oss << "parent=" << p << "\n";
        }
        oss << "blob_count=" << blobs.size() << "\n";
        for (const auto& [name, hash] : blobs) {
            oss << "blob=" << hash << " " << name << "\n";
        }
        oss << "message_begin\n" << message;
        return oss.str();
    }

    std::string id() const {
        return utils::sha1(serialize());
    }

    static Commit deserialize(const std::string& raw) {
        Commit c;
        std::istringstream iss(raw);
        std::string line;
        while (std::getline(iss, line)) {
            if (!line.empty() && line.back() == '\r') {
                line.pop_back();
            }
            if (line == "message_begin") {
                std::ostringstream msg;
                msg << iss.rdbuf();
                c.message = msg.str();
                break;
            }
            if (line.rfind("timestamp=", 0) == 0) {
                c.timestamp = line.substr(10);
            } else if (line.rfind("parent=", 0) == 0) {
                c.parents.push_back(line.substr(7));
            } else if (line.rfind("blob=", 0) == 0) {
                std::string rest = line.substr(5);
                auto sp = rest.find(' ');
                if (sp != std::string::npos) {
                    c.blobs[rest.substr(sp + 1)] = rest.substr(0, sp);
                }
            }
        }
        return c;
    }
};
```

暂存区 `index` 同样可以用这种“哈希在前、文件名在后”的格式，比如每行写 `ADD <hash> <filename>` 或 `REM <filename>`。

写完 `init` 和 `log` 后立刻运行：

```console
$ python3 scripts/run_tests.py --lab gitlet --stage 0
```

只要这一关绿了，你的对象持久化底座就稳住了。

---

## 4. 必做命令（Stage 1 & Stage 2）里容易想岔的几处细节

具体每条命令的完整规格和报错文案请以 [proj-gitlet/README.md](../proj-gitlet/README.md) 为准。这里只提醒四处实现时最容易写漏或写反的地方。

### `add` 与 `rm` 如何配合维护暂存区

暂存区里有两个成员：`addition`（`std::map<std::string, std::string>`，文件名到 Blob 哈希）和 `removal`（`std::set<std::string>`，待取消追踪的文件名）。

做 `add <file>` 时，如果该文件之前被 `rm` 过（在 `removal` 里），先把它的删除标记取消掉。接着计算工作区文件当前的哈希，和当前 `HEAD` Commit 里该文件的哈希比对：如果两者完全一样，说明文件又被改回了原状，此时**不要**把它放进 `addition`，而且如果它之前已经在 `addition` 里，还要把它移出来——否则接下来 `commit` 就会产生一个毫无改动的空提交。只有内容和 `HEAD` 不同（或未被 `HEAD` 追踪）时，才写 Blob 并存入 `addition`。

做 `rm <file>` 时则要分清两种情况：

- 如果文件只在 `addition` 里（还没被当前 `HEAD` 提交过），只把它从 `addition` 移出，**不要**删掉用户工作区里的文件。
- 如果文件已经被当前 `HEAD` 追踪，就把它加入 `removal`，并调用 `utils::restrictedDelete` 从工作区删除（如果它同时也在 `addition` 里，当然也要一并从 `addition` 移出）。
- 既不在 `addition` 也不在 `HEAD` 里，才输出 `No reason to remove the file.`。

### 切换快照的顺序与未追踪文件保护

`checkout <branch>` 和 `reset <commit_id>` 的核心动作其实完全一样：把工作区从“当前 `HEAD` 快照”切换成“目标 Commit 快照”。把它抽成一个公共函数 `applyCommitToWorkingDir(current, target)` 可以少写很多重复代码，但执行顺序千万不能颠倒：

1. 先扫描当前工作区 `utils::plainFilenamesIn(cwd)`，检查有没有某个文件未被 `current` 追踪（`current.blobs.count(f) == 0`）、却存在于 `target.blobs` 中。只要发现一个，立刻输出未追踪文件保护提示并退出，**一个文件都不要动**，避免把工作区改到一半才中断。
2. 检查全部通过后，再把 `target.blobs` 里的文件逐个写回工作区。
3. 把 `current.blobs` 里有、但 `target.blobs` 里没有的文件用 `utils::restrictedDelete` 删掉。
4. 清空暂存区 `index`。

最后，`checkout <branch>` 更新 `HEAD` 文件，`reset <id>` 更新当前分支的指针文件。顺便注意：单文件检出（`checkout -- <file>` 和 `checkout <id> -- <file>`）只把那一个文件覆写到工作区，不动暂存区，也不动 `HEAD`。

### 短 Commit ID 解析与简单的文件类型检查

`checkout <id> -- <file>` 和 `reset <id>` 需要支持完整 40 位 ID 或不少于 6 位的唯一前缀。解析前先确认输入长度在 6 到 40 之间且全部由小写十六进制字符（`0-9`、`a-f`）组成。长度为 40 时，用 `fs::is_regular_file(commitsDir() / prefix)` 判断它是不是真实存在的 Commit 文件；长度为 6 到 39 时，遍历 `utils::plainFilenamesIn(commitsDir())` 统计前缀匹配数，只有恰好匹配 1 个才算有效（0 个或 2 个以上歧义都按不存在处理）。

分支操作同样顺手做一下简单防护：分支名不能是空串、`.`、`..` 或包含 `/`、`\`，读取分支引用前用 `fs::is_regular_file(headsDir() / branchName)` 检查，防止把子目录误当成分支文件读取。

### 为什么优先用 `std::map` 和 `std::set`

`status` 要求分支列表、暂存文件、移除文件都按标准 ASCII 字典序输出；`Commit::serialize()` 也需要每次遍历 `blobs` 的顺序固定不变。由于 `std::map`、`std::set` 和 `utils::plainFilenamesIn()` 天然按 ASCII 升序排列，直接用它们存储数据就自动满足排序要求，不用再额外操心。

---

## 5. Stage 3（选做 Bonus）：DAG 分叉点与三方合并

Stage 3 的 `merge <branch>` 是选做进阶部分，不影响 Stage 0–2 必做部分的通过判定。如果你准备挑战它，核心难点只有两个：找对分叉点，以及把三方比较写干净。

### 什么是 DAG 上的最新公共祖先

当仓库经过多次合并后，提交历史不再是一棵树，而是一张一般意义上的有向无环图（DAG）。来看一个很容易让入门实现翻车的非对称 DAG：

![非对称 DAG 分叉点示意图](images/gitlet-asymmetric-dag.svg)

图里 `C4` 是一个合并提交，它的两个父提交是 `C0` 和 `C3`；`C3 -> C2 -> C1 -> C0`；`C5 -> C1 -> C0`。

现在要在 `current`（`C4`）上合并 `given`（`C5`）。两者的公共祖先有 `C0` 和 `C1` 两个。如果只按“距 `current` 边数最短”去找，从 `C4` 到 `C0` 只有 1 条边，到 `C1` 却要走 3 条边，于是会错选成更老的 `C0`！但仔细看就会发现，`C0` 是 `C1` 的祖先——`C1` 比 `C0` 更新，它的改动早已被双方共同吸收，真正的分叉点应当是 `C1`。

因此，DAG 上“最新公共祖先（Latest Common Ancestor）”的严谨做法分四步，只需要几次简单的 BFS：

1. 从 `currentId` 出发沿 `parents` 做 BFS，记录每个祖先到 `currentId` 的最短边数 `currentDist[id]`。
2. 从 `givenId` 出发沿 `parents` 做 BFS，收集祖先集合 `givenAncestors`，和 `currentDist` 取交集得到所有公共祖先 `Common`。
3. 排除被覆盖的老祖先：把 `Common` 里每个节点的所有父提交放进队列再做一次遍历，凡是能走到的节点都记入 `dominated`（它们都是某个其他公共祖先的更老祖先）。
4. 从 `Common` 中剔除所有出现在 `dominated` 里的节点，在剩下的最新公共祖先里选出 `currentDist[id]` 最小的那个（例如交叉合并图里有两个互不为祖先的候选时，距离更近者胜出；距离相同可按 ID 字典序打破平局）。

算出 `splitId` 后，先处理两种特殊情况：

- `splitId == givenId`：`given` 已经是当前分支的祖先，无需合并，输出 `Given branch is an ancestor of the current branch.` 结束。
- `splitId == currentId`：快进合并（Fast-Forward），直接调用前面的 `applyCommitToWorkingDir(curCommit, givenCommit)`，把当前分支指针推进到 `givenId`，输出 `Current branch fast-forwarded.` 结束。

### 三方比较与未追踪文件细节

其余情况下，收集 `split`、`current`、`given` 三个 Commit 中出现过的所有文件名并集。对每个文件 `f`，记它在三个快照中的 Blob 哈希为 `s`、`c`、`g`（不存在记为空串 `""`），所有的合并规则其实可以归结成 4 个非常干净的 `if / else` 分支：

1. `c == g`：两侧改成了完全相同的内容、都没动，或者两侧都删掉了它。保持现状，什么都不改。
2. `c == s`（且 `g != s`）：当前分支没动，只有 `given` 改了、新增了或删了。若 `g` 为空就删掉工作区文件并从新提交移除；否则把 `g` 写回工作区并记入新提交。
3. `g == s`（且 `c != s`）：`given` 没动，只有当前分支改了或删了。保留当前分支的状态不变。
4. 其余所有情况（`c != s`、`g != s` 且 `c != g`，涵盖双改不同内容、一改一删、双新增不同内容）：发生冲突！按以下格式拼出冲突内容（被删除的一侧内容为空字符串，结尾是 7 个 `>`），存入新 Blob 并覆盖工作区文件，同时记下 `conflict = true`：
   ```cpp
   std::string merged = "<<<<<<< HEAD\n" + curContent + "=======\n" +
                        givenContent + ">>>>>>>\n";
   ```

最后留意合并前的未追踪文件保护：对于工作区里存在、但未被 `current` 追踪（`c == ""`）的文件 `f`，什么时候合并会真的去碰它？对照上面 4 条分支就能看出来：只有当 `g` 非空且 `g != s` 时（即 `given` 新增了 `f`，或者 `current` 删了而 `given` 改了导致写冲突文件），合并才会覆写工作区的 `f`，需要提前报错拦截；如果 `split` 里曾有 `f`、但 `current` 和 `given` **双方都删除了它**（`c == ""` 且 `g == ""`），合并压根不会碰工作区里的同名未追踪文件，不应当错误拦截。

合并完所有文件后，创建一个拥有两个父提交 `{curId, givenId}`、提交信息为 `"Merged " + givenBranch + " into " + curBranch + "."` 的新提交，更新当前分支指针并清空暂存区；如果出现过冲突，输出 `Encountered a merge conflict.`。

---

## 6. 建议推进顺序与调试办法

按下面四个阶段一步一步推进，每过一关就跑对应的阶段自测：

```console
$ python3 scripts/run_tests.py --lab gitlet --stage 0     # 起步里程碑：Commit 跨进程读写
$ python3 scripts/run_tests.py --lab gitlet --stage 1     # Stage 1 必做：单分支命令
$ python3 scripts/run_tests.py --lab gitlet --stage 2     # Stage 2 必做：分支与时间旅行
$ python3 scripts/run_tests.py --lab gitlet --stage core  # 一次性验收全部必做（Stage 0-2）
$ python3 scripts/run_tests.py --lab gitlet --stage 3     # Stage 3 选做 Bonus：merge
```

遇到某条集成测试失败时，最省时间的方法依然是在 `/tmp` 下建一个空目录，照着失败用例把几条 `./gitlet` 命令手动敲一遍，每敲完一条就用 `cat .gitlet/HEAD`、`cat .gitlet/index` 和 `cat .gitlet/commits/<id>` 亲眼核对磁盘状态。只要磁盘文件里的内容是纯文本，几乎没有任何状态 Bug 能藏过你的眼睛。

现在请先打开 [proj-gitlet/DESIGN.md](../proj-gitlet/DESIGN.md) 写下你的设计文档，再对照 [proj-gitlet/README.md](../proj-gitlet/README.md) 开始编码。
