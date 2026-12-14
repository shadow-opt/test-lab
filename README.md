# 竞技机器人队纳新lab（软件方向基础考核）

这里是一套基础知识&C++实操lab，也作为2026年竞技机器人队的纳新考核。
**对于大一（包括降转）同学：必须完成本仓库（基础考核），算法题（进阶考核）不强制要求。**
**对于大二同学：需要完成本仓库（基础考核）+算法题（进阶考核）（算法方向二选一）**

**可以部分完成，但请注意完成度当然是评价标准之一。**

## AI 使用要求

- 禁止：
  - 使用 AI agent 代办基础考核
  - 使用 AI 编写基础考核的代码
- 允许：
  - 向 AI 提问

## 环境要求

不依赖任何第三方 C++ 系统库，仅需以下基础工具：

- C++17 编译器（GCC 9+ 或 Clang 10+）
- CMake 3.16+
- Git 2.28+
- Python 3.10+（用于运行本地自测脚本）

Windows 用户通过 MSYS2（`MSYS2 UCRT64`）一条命令即可配齐以上全部工具，详见 [docs/00-setup.md](docs/00-setup.md)。
Linux用户的环境配置则更加方便（*可能不用配*）

## 目录

| 模块 | 配套讲义 | 实验说明 | 主要内容 |
| :--- | :--- | :--- | :--- |
| 环境配置 | [00-setup.md](docs/00-setup.md) | — | 编译器、CMake、Git、Python 配置与验证 |
| Lab 0 | [01-bash-and-git.md](docs/01-bash-and-git.md) | [lab0-bash-git/README.md](lab0-bash-git/README.md) | Bash 查找管道脚本、Git reflog 恢复与分支合并冲突 |
| Lab 1 | [02-cpp-from-c-and-oop.md](docs/02-cpp-from-c-and-oop.md) | [lab1-cpp-oop/README.md](lab1-cpp-oop/README.md) | 从 C 过渡到 C++17、STL 容器、`std::optional`、轻量面向对象与 `std::unique_ptr` |
| 持久化前置 | [03-cmake-filesystem-persistence.md](docs/03-cmake-filesystem-persistence.md) | — | 命令行参数与错误处理、CMake、`std::filesystem`、纯文本序列化与 SHA-1 |
| Project | [04-gitlet-architecture.md](docs/04-gitlet-architecture.md) | [proj-gitlet/README.md](proj-gitlet/README.md) | C++ Gitlet 版本控制系统（Stage 0–2 必做，Stage 3 `merge` 选做，不含 `remote`） |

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

其中 `--lab gitlet`（或 `--lab all`）在默认模式下会分别报告 Core（必做）与 Bonus（选做）的通过情况；只要必做部分全部通过，整体验收即判定为通过。
