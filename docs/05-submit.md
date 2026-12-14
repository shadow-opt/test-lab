# 05. 把自己的实现提交到 GitHub

请在外层 `test-lab` 目录操作。这里能同时看到 `lab0-bash-git/`、`lab1-cpp-oop/`、`proj-gitlet/` 和 `scripts/`。可以分阶段推送，暂时没做的部分跳过即可。

## 1. 确认推送到自己的仓库

在 GitHub 上创建自己的空仓库，先不要勾选初始化 README、许可证或 .gitignore。仓库可见性和助教账号按招新通知执行，使用私有仓库时记得给助教读取权限。已有自己的仓库可以直接用。第一次使用 SSH 请先看[环境配置第 6 节](00-setup.md)。

```bash
git rev-parse --show-toplevel
git remote -v
```

如果从课程仓库克隆，`origin` 通常还指向课程原仓库。保留它，另外添加一个名为 `submission` 的远端。把下面的用户名和仓库名替换成自己的。已经有同名远端时先核对地址，匹配就跳过添加步骤。

```bash
git remote add submission git@github.com:你的用户名/你的仓库名.git
git remote get-url --push submission
```

> 📌 **推送前核对目标。** 如果已有可用的 GitHub HTTPS 推送环境，也可把上面的 SSH 地址换成自己仓库的 HTTPS 地址。不要把令牌写进地址。下面以个人仓库的 `main` 分支为例。

## 2. 导出 Lab 0 并选择需要提交的文件

外层仓库无法自动收进内层 `workspace/git_rescue/.git` 的提交历史。每次完成或修改 Part B 后，先在练习仓库中提交更改、回到 `main`，再回到外层根目录运行以下命令。

```bash
python3 scripts/run_tests.py --lab lab0
python3 lab0-bash-git/starter/lab0_history.py &&
git add -- lab0-bash-git/collect.sh lab0-bash-git/tokens.txt lab0-bash-git/git_rescue.bundle
```

> ⚠️ **导出会更新交卷文件。** 确认导出成功再暂存。`git_rescue.bundle` 保存 `main` 和 `feature/shield` 两个分支及其可达提交，包含提交署名和历史文件。它不包含未提交修改、个人 Git 配置或 reflog。练习仓库只放题目文件，不要放入个人资料。若重新做了 Part B，记得重新导出和提交。

只完成 Part A 时可以直接运行 `git add -- lab0-bash-git/collect.sh lab0-bash-git/tokens.txt`。只完成 Part B 则仅导出并暂存 `lab0-bash-git/git_rescue.bundle`。不要把 `workspace/` 或备份目录加入外层仓库。

Lab 1 和 Gitlet 按实际进度选择对应的行。Gitlet 拆分模块时请一并提交新源文件、头文件和相应的 CMake 配置。

```bash
git add -- lab1-cpp-oop/src
git add -- proj-gitlet/src proj-gitlet/include proj-gitlet/CMakeLists.txt proj-gitlet/DESIGN.md
git status --short
git diff --cached --stat
```

核对清单后再提交。若发现暂存了不该上传的文件，可以用 `git restore --staged -- 文件路径` 取消暂存，磁盘上的文件仍会保留。不要上传构建产物、密钥、口令、个人配置或任何教师端材料。

## 3. 提交并推送

```bash
git commit -m "提交本阶段的实现" && git push submission HEAD:main
git rev-parse HEAD
git ls-remote submission refs/heads/main
```

如果已经提交过且没有新改动，单独运行 `git push submission HEAD:main`。最后两行输出的提交 ID 应相同。在 GitHub 打开自己的 `main` 分支，再核对实现文件和已完成部分。

> ⚠️ **推送被拒绝时先停下。** 检查远端地址、账号和远端已有提交。不要强制推送覆盖已有历史。`git commit` 只保存在本机，推送失败时助教还看不到这次修改。

## 4. 按助教看到的版本检查

用下面整段命令在新临时目录中克隆刚推送的版本。括号内任一步失败就停止，不会切换原终端的工作目录。Windows 请在已配置推送的终端克隆，编译与测试使用 MSYS2 UCRT64。如果两个终端不同，在原终端只执行克隆，再到 UCRT64 打开克隆目录运行自测。

```bash
(
  set -e
  url=$(git remote get-url submission)
  check_dir=$(mktemp -d)
  echo "核对目录 $check_dir"
  git clone --branch main --single-branch "$url" "$check_dir/test-lab"
  cd "$check_dir/test-lab"
  python3 scripts/run_tests.py --lab all
)
```

部分完成时可以把最后一行改成对应的 `--lab lab0`、`--lab lab1` 或 `--lab gitlet --stage 0` 等命令。新克隆里没有 `workspace/` 是正常的，**不要先初始化 Lab 0**。自测会从 bundle 临时还原历史。如果提示缺少 bundle，回到原来的目录重新导出、提交并推送。核对结束后可在文件管理器里确认路径并移走临时副本。

按招新通知提供自己的 GitHub 仓库链接。建议同时注明分支和对应的提交 ID，方便助教核对版本。
