# C++ 软件工程与 Gitlet 实验课程

这是一套面向具备基础 C 语言语法的本科低年级学生设计的 C++17 软件工程实验课程，包含自包含的中文讲义、三个前置实验和一个 Gitlet 综合项目。

## 环境要求

本课程不依赖任何第三方 C++ 系统库，仅需以下基础工具：

- C++17 编译器（GCC 9+、Clang 10+ 或 MSVC 2019+）
- CMake 3.16+
- Git 2.28+（Windows 建议使用 Git for Windows 自带的 Git Bash）
- Python 3.10+（用于运行本地自测脚本）

详细安装与验证步骤见 [docs/00-setup.md](docs/00-setup.md)。

## 课程目录

| 模块 | 配套讲义 | 实验说明 | 主要内容 |
| :--- | :--- | :--- | :--- |
| 环境配置 | [00-setup.md](docs/00-setup.md) | — | 编译器、CMake、Git、Python 配置与验证 |
| Lab 0 | [01-bash-and-git.md](docs/01-bash-and-git.md) | [lab0-bash-git/README.md](lab0-bash-git/README.md) | Bash 查找管道脚本、Git reflog 恢复与分支合并冲突 |
| Lab 1 | [02-cpp-from-c-and-oop.md](docs/02-cpp-from-c-and-oop.md) | [lab1-cpp-oop/README.md](lab1-cpp-oop/README.md) | 从 C 过渡到 C++17、STL 容器、继承多态、RAII 与 `std::unique_ptr` |
| Lab 2 | [03-cmake-filesystem-persistence.md](docs/03-cmake-filesystem-persistence.md) | [lab2-persistence/README.md](lab2-persistence/README.md) | 命令行参数、CMake、`std::filesystem`、纯文本序列化与 SHA-1 |
| Project | [04-gitlet-architecture.md](docs/04-gitlet-architecture.md) | [proj-gitlet/README.md](proj-gitlet/README.md) | C++ Gitlet 版本控制系统（Stage 0–2 必做，Stage 3 `merge` 选做，不含 `remote`） |

## 构建与自测

在仓库根目录执行以下命令运行各实验的本地公开测试：

```bash
python3 scripts/run_tests.py --lab lab0
python3 scripts/run_tests.py --lab lab1
python3 scripts/run_tests.py --lab lab2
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
