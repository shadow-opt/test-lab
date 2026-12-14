# 2026 年竞技机器人队纳新 · 软件方向基础考核

你会先用 Bash 从日志中找出线索，用 Git 找回一次提交。接着，你要用 C++ 写一场回合制比赛。最后一个项目叫 Gitlet，你会把在 Lab 0 里用过的几条版本控制命令自己实现一遍。

## 需要完成哪些题

| 年级 | 考核范围 |
| --- | --- |
| 大一（包括降转） | 本仓库为必做，进阶算法题选做 |
| 大二 | 本仓库和进阶算法题均为必做，算法方向二选一 |

基础考核包括 **Lab 0、Lab 1 和 Gitlet Stage 0–2**。Gitlet Stage 3 的分支合并选做。可以提交部分成果，完成度是评价依据之一。公开测试只检查其中一部分行为，通过自测不代表录取。

**请把自己的实现推送到 GitHub，确认助教能访问你提交的版本。** Lab 0 的练习仓库有独立的提交历史，需要额外导出。具体步骤见[交卷指南](docs/05-submit.md)。

## AI 使用要求

可以向 AI 提问。禁止使用 AI 编写基础考核的代码，也禁止使用 AI agent 代办基础考核。

## 从哪里开始

先看[环境配置](docs/00-setup.md)，取得课程代码。如果已经能编译、运行测试并向自己的 GitHub 仓库推送，可以跳过相应的安装和配置步骤。

| 任务 | 先读什么 | 在哪里动手 |
| --- | --- | --- |
| 用 Bash 筛选日志，用 Git 恢复提交、解决冲突 | [01. Bash 和 Git](docs/01-bash-and-git.md) | [Lab 0](lab0-bash-git/README.md) |
| 实现背包、角色和竞技场 | [02. 从 C 到 C++17](docs/02-cpp-from-c-and-oop.md) | [Lab 1](lab1-cpp-oop/README.md) |
| 保存文件版本，恢复提交，切换分支 | [03. 构建与持久化](docs/03-cmake-filesystem-persistence.md)和[04. Gitlet 设计](docs/04-gitlet-architecture.md) | [Gitlet 题面](proj-gitlet/README.md)和[设计文档](proj-gitlet/DESIGN.md) |
| 上传并核对自己的实现 | [05. GitHub 交卷指南](docs/05-submit.md) | 自己的 GitHub 仓库 |

第 02 讲假定你学过 C 的函数、数组、结构体和指针。如果还不确定函数通过指针修改结构体后调用者能看到什么，建议先复习这部分。读完 Gitlet 题面后，先填设计文档，再写代码。

## 工具和自测

请准备 Bash、find、grep、sort、Git 2.28+、Python 3.10+、CMake 3.16+ 和支持 C++17 的编译器（GCC 9+ 或 Clang 10+）。无需安装第三方 C++ 库。Windows 用户请用 `MSYS2 UCRT64` 运行下面的命令。

在课程根目录选一行运行。这里应该能看到 `scripts/` 和三个实验目录。

```bash
python3 scripts/run_tests.py --lab lab0
python3 scripts/run_tests.py --lab lab1
python3 scripts/run_tests.py --lab gitlet --stage 0     # 初始提交
python3 scripts/run_tests.py --lab gitlet --stage 1     # 暂存和提交
python3 scripts/run_tests.py --lab gitlet --stage 2     # 分支和恢复
python3 scripts/run_tests.py --lab gitlet --stage core  # 全部必做阶段
python3 scripts/run_tests.py --lab gitlet --stage 3     # 选做的合并
python3 scripts/run_tests.py --lab gitlet               # 整个 Gitlet
python3 scripts/run_tests.py --lab all                  # 两个 Lab 和 Gitlet
```

不指定 `--stage` 时，`--lab gitlet` 和 `--lab all` 会分开报告必做（Core）和选做（Bonus）的结果。此时只有所选范围内的必做测试决定退出码。

每完成一部分就可以[提交并推送](docs/05-submit.md)。最后从自己的 GitHub 仓库重新克隆一次，确认助教拿到的版本也能运行。
