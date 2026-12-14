# 竞技机器人队纳新lab（软件方向基础考核）

这是 2026 年竞技机器人队软件方向的基础考核。**请把自己的实现提交到 GitHub，并确认助教能访问提交的版本。** [交卷指南](docs/05-submit.md) 解释了怎样保留 Lab 0 的 Git 历史，以及怎样验证上传结果。

| 年级 | 考核范围 |
| --- | --- |
| 大一（包括降转） | 本仓库为必做，进阶算法题选做 |
| 大二 | 本仓库和进阶算法题均为必做，算法方向二选一 |

可以提交部分成果，完成度是评价依据之一。基础考核的完整范围为 Lab 0、Lab 1 和 Gitlet Stage 0–2。Stage 3 为选做。自测结果只反映已覆盖的功能，不能代替上传或录取结论。

## 从这里开始

1. 阅读 [环境配置](docs/00-setup.md)，安装工具并克隆公开课程仓库。已有 GitHub 推送环境的同学可跳过重复配置。
2. 先做 Lab 0，再做 Lab 1。第 02 讲从 C 语言的函数、数组、结构体和指针讲起。如果暂时说不清“函数通过指针改了结构体，调用者能看到变化吗”，建议先复习指针和结构体。
3. 先填 [Gitlet 设计文档](proj-gitlet/DESIGN.md)，再按阶段实现。每完成一部分就提交并推送，最后从自己的 GitHub 仓库重新克隆核对。

## AI 使用要求

- 禁止：
  - 使用 AI agent 代办基础考核
  - 使用 AI 编写基础考核的代码
- 允许：
  - 向 AI 提问

## 环境要求

不依赖任何第三方 C++ 系统库，请准备以下工具和 GitHub 账号。Lab 0 用到 Bash、find、grep 和 sort。

- C++17 编译器（GCC 9+ 或 Clang 10+）
- CMake 3.16+
- Git 2.28+
- Python 3.10+（用于运行本地自测脚本）

Windows 用户通过 MSYS2（`MSYS2 UCRT64`）一条命令即可配齐以上全部工具，详见 [docs/00-setup.md](docs/00-setup.md)。
Linux 用户可先检查已安装的版本。

## 目录

| 模块 | 配套讲义 | 实验说明 | 主要内容 |
| :--- | :--- | :--- | :--- |
| 环境配置 | [00-setup.md](docs/00-setup.md) | — | 工具链、克隆课程仓库、GitHub SSH |
| Lab 0 | [01-bash-and-git.md](docs/01-bash-and-git.md) | [lab0-bash-git/README.md](lab0-bash-git/README.md) | Bash 查找管道脚本、Git reflog 恢复与分支合并冲突 |
| Lab 1 | [02-cpp-from-c-and-oop.md](docs/02-cpp-from-c-and-oop.md) | [lab1-cpp-oop/README.md](lab1-cpp-oop/README.md) | 从 C 过渡到 C++17、STL 容器、`std::optional`、轻量面向对象与 `std::unique_ptr` |
| 持久化前置 | [03-cmake-filesystem-persistence.md](docs/03-cmake-filesystem-persistence.md) | — | 命令行参数与错误处理、CMake、`std::filesystem`、纯文本序列化与 SHA-1 |
| Project | [04-gitlet-architecture.md](docs/04-gitlet-architecture.md) | [proj-gitlet/README.md](proj-gitlet/README.md) | C++ Gitlet 版本控制系统（Stage 0–2 必做，Stage 3 `merge` 选做，不含 `remote`） |
| GitHub 交卷 | [05-submit.md](docs/05-submit.md) | — | 导出练习历史、上传实现、重新克隆检查 |

## 构建与自测

在仓库根目录执行以下命令运行各实验的本地公开测试（Windows 请在 `MSYS2 UCRT64` 终端执行）：

```bash
python3 scripts/run_tests.py --lab lab0
python3 scripts/run_tests.py --lab lab1
```

Gitlet 支持按阶段分步自测，也支持一次性检查必做部分与选做 Bonus：

```bash
python3 scripts/run_tests.py --lab gitlet --stage 0     # 起步里程碑：Commit 跨进程落盘与读回
python3 scripts/run_tests.py --lab gitlet --stage 1     # Stage 1 必做：单分支核心命令
python3 scripts/run_tests.py --lab gitlet --stage 2     # Stage 2 必做：分支与时间旅行
python3 scripts/run_tests.py --lab gitlet --stage core  # 全部必做（Stage 0-2）
python3 scripts/run_tests.py --lab gitlet --stage 3     # Stage 3 选做 Bonus：merge
python3 scripts/run_tests.py --lab gitlet               # 同时检查 Core 与 Bonus 并分别报告
```

其中 `--lab gitlet`（或 `--lab all`）在默认模式下会分别报告 Core（必做）与 Bonus（选做）的通过情况；只有所选范围内的必做测试决定默认自测退出码。自测完成后还要按[交卷指南](docs/05-submit.md)上传。
