# 05. 把自己的实现提交到 GitHub

考核要求把自己的实现推送到 GitHub。提交的仓库需要包含源码、编译时用到的文件，以及 Lab 0 的练习历史。可以分几次推送，下面只做与本次提交有关的部分。

在项目中运行 `git status` 时，Git 从当前目录向上查找仓库。平时在 `lab1-cpp-oop/src` 里运行它，看到的仍然是整个 `test-lab` 的状态。Lab 0 有一处例外。初始化脚本在 `workspace/git_rescue` 里另建了一个仓库，因而在那里执行的 `commit` 只会记入练习仓库。两个仓库的分支都可以叫 `main`，各自指向不同的提交。

![练习仓库的两个分支导出为一个 bundle，随外层仓库一起推送](images/submission-history.svg)

图中间的 `git_rescue.bundle` 是个普通文件。它包含恢复这两条分支所需的提交和文件内容。在外层仓库提交这一个文件，就能连同源码一起保存 Part B 的结果。只交一份 `treasure.txt` 会丢掉恢复和合并的过程。

以下命令都从**外层 `test-lab` 根目录**开始。运行 `ls` 应该能同时看到 `lab0-bash-git/`、`lab1-cpp-oop/`、`proj-gitlet/` 和 `scripts/`。

Windows 下，如果平时用 Git Bash 推送，请在 Git Bash 里设置远端、提交和推送，在 `MSYS2 UCRT64` 里运行 `python3` 自测和导出历史。两个终端都进入同一份课程目录。如果你在 UCRT64 里就能推送，全程用它即可。

## 1. 确认推送到自己的仓库

在 GitHub 上创建自己的空仓库，先不要勾选初始化 README、许可证或 .gitignore。仓库可见性按招新通知执行。使用私有仓库时，请按通知给指定账号授予读取权限。已有自己的仓库可以直接用。第一次使用 SSH 请先看[环境配置第 6 节](00-setup.md)。

```bash
git rev-parse --show-toplevel
git remote -v
```

第二条命令列出本地保存的远端名称和地址。`(fetch)` 所在的行用于取回代码，`(push)` 所在的行用于推送。若从课程仓库克隆，`origin` 通常还指向课程原仓库。保留它，另外添加一个名为 `submission` 的远端。把下面的用户名和仓库名替换成自己的。已经有同名远端时先核对地址，匹配就跳过添加步骤。

```bash
git remote add submission git@github.com:你的用户名/你的仓库名.git
git remote get-url --push submission
```

检查最后一行输出，地址里的账号和仓库名应当属于你自己的仓库。一个远端的推送地址和取回地址可能不同。下面用 `--push` 读出推送地址，查询提交和重新克隆时都用这个地址。如果已有可用的 GitHub HTTPS 推送环境，也可把上面的 SSH 地址换成自己仓库的 HTTPS 地址。不要把令牌写进地址。下面以个人仓库的 `main` 分支为例。

## 2. 导出 Lab 0 并选择需要提交的文件

### Lab 0 要多交一份历史

导出时，脚本读取练习仓库的 `main` 和 `feature/shield`。如果刚刚解决了 `config.txt` 的冲突，但还没有完成合并提交，导出的 `main` 仍然指向合并之前的位置。

**再次导出会覆盖 `git_rescue.bundle`。** 它保存 `main` 和 `feature/shield` 两个分支及其可达提交，包括署名和历史文件。练习仓库只放题目文件。尚未提交的修改、个人 Git 配置和 reflog 不会随文件导出。

每次修改 Part B 后，先在练习仓库里完成提交，确认当前分支为 `main`。回到外层根目录后，若两部分都已完成，运行以下命令。`&&` 保证导出成功后才会暂存文件。

```bash
python3 scripts/run_tests.py --lab lab0
python3 lab0-bash-git/starter/lab0_history.py &&
git add -- lab0-bash-git/collect.sh lab0-bash-git/tokens.txt lab0-bash-git/git_rescue.bundle
```

如果只交一部分，按下面对应的方式暂存。不要把 `workspace/` 或备份目录加入外层仓库。

- **只交 Part A** 时，运行 `git add -- lab0-bash-git/collect.sh lab0-bash-git/tokens.txt` 即可，无需导出历史。
- **只交 Part B** 时，先运行 `python3 lab0-bash-git/starter/lab0_history.py`。导出成功后，运行 `git add -- lab0-bash-git/git_rescue.bundle`。

### 选择源文件，核对提交清单

Lab 1 和 Gitlet 按实际进度选择对应的行。Gitlet 拆分模块时请一并提交新源文件、头文件和相应的 CMake 配置。

```bash
git add -- lab1-cpp-oop/src
git add -- proj-gitlet/src proj-gitlet/include proj-gitlet/CMakeLists.txt proj-gitlet/DESIGN.md
git status --short
git diff --cached --stat
```

回想第 01 讲里出现过的 `AM a.txt`。如果你看到 `AM lab0-bash-git/collect.sh`，说明暂存之后又改过脚本。想交最新版本，就再执行一次 `git add -- lab0-bash-git/collect.sh`。如果看到 `??` 开头的新源文件，它还没有加入暂存区。

若发现暂存了不该上传的文件，可以用 `git restore --staged -- 文件路径` 取消暂存，磁盘上的文件仍会保留。不要上传构建产物、密钥、口令、个人配置或任何教师端材料。

## 3. 提交并推送

```bash
git commit -m "提交本阶段的实现" && git push submission HEAD:main
git rev-parse HEAD
url=$(git remote get-url --push submission) && git ls-remote "$url" refs/heads/main
```

`HEAD:main` 左边的 `HEAD` 表示本地当前提交，右边的 `main` 是要更新的远端分支。即使本地分支另有名字，远端要核对的仍然是 `main`。如果已经提交过且没有新改动，单独运行 `git push submission HEAD:main`。`git rev-parse HEAD` 显示本地提交 ID，`git ls-remote` 输出的第一列是远端提交 ID。两者应该相同。在 GitHub 打开自己的 `main` 分支，再核对实现文件和已完成部分。

如果推送被拒绝，本机上的提交仍然保留。先检查远端地址、账号和远端已有提交。**不要强制推送覆盖已有历史。** 排除原因后可以重新推送同一次提交。

## 4. 从 GitHub 重新克隆

两个 ID 相同，只能说明远端已有这次提交。假设新建了 `Commit.hpp`，却忘了把它加入 Git，本机编译仍然能找到它。重新克隆得到的目录里只有提交过的文件，编译时就会发现缺少这个头文件。最直接的检查办法是重新克隆一份，在新目录里运行测试。

**推送和编译用同一个 Bash 终端时**，可以整段执行下面的命令。括号内任一步失败就停止，结束后仍在原目录。

```bash
(
  set -e
  url=$(git remote get-url --push submission)
  check_dir=$(mktemp -d)
  echo "核对目录 $check_dir"
  git clone --branch main --single-branch "$url" "$check_dir/test-lab"
  cd "$check_dir/test-lab"
  python3 scripts/run_tests.py --lab all
)
```

**在 Git Bash 推送、在 UCRT64 编译时**，先在 Git Bash 里执行下方这组命令。复制输出的 Windows 路径，在 UCRT64 里用 `cd "替换为输出的路径"` 进入新目录，再运行 `python3 scripts/run_tests.py --lab all`。

```bash
(
  set -e
  url=$(git remote get-url --push submission)
  check_dir=$(mktemp -d)
  git clone --branch main --single-branch "$url" "$check_dir/test-lab"
  cygpath -m "$check_dir/test-lab"
)
```

只完成部分任务时，可以把 `--lab all` 换成 `--lab lab0`、`--lab lab1` 或 `--lab gitlet --stage 0` 等选项。

`--lab lab0` 会同时检查 Part A 和 Part B。只交其中一部分时，另一部分会显示 `FAIL`，请分别查看两项结果。

新克隆里没有 `workspace/` 是正常的。**不要先初始化 Lab 0**。自测会从 `git_rescue.bundle` 临时还原 Part B 的历史。如果你交了 Part B 却收到缺少该文件的提示，回到原来的目录重新导出、提交并推送。核对结束后可在文件管理器里确认路径并移走临时副本。

按招新通知提供自己的 GitHub 仓库链接。建议同时注明分支和对应的提交 ID，便于核对。
