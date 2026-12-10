# Gitlet 设计文档

动手写代码前，请用 15 到 30 分钟简要记录你的设计方案（写清数据结构、磁盘格式和关键边界即可，不必冗长）。

## 1. 类与模块划分

- `Commit`：包含哪些字段？如何序列化与计算 Commit ID？
- `StagingArea / Index`：如何分别记录 addition 与 removal？
- `Repository`：各命令之间可以复用哪些公共辅助函数（例如加载当前 HEAD、校验 Commit ID 与分支名、未追踪文件保护检查）？

## 2. `.gitlet/` 目录结构与纯文本格式

画出你的 `.gitlet/` 目录树，并举例写出 `Commit` 与 `Index` 的纯文本序列化格式：

```text
.gitlet/
├── ...
```

## 3. 分阶段引导问题

### Stage 0：持久化底座（`init`、`log`）
- `.gitlet/HEAD` 存分支名还是直接存 Commit ID？如果存分支名，每次 `commit` 时只需要更新哪个文件？
- 如果提交信息（message）里包含空格、等号或换行符，或者文件名里包含空格，你的纯文本序列化格式怎样保证反序列化不会错位？

### Stage 1：暂存区与提交状态流转（`add`、`commit`、`rm`、`status`）
- 如果一个文件先被 `rm` 标记为待删除，随后工作区又放回了一个与 `HEAD` 中内容完全一致的同名文件并执行 `add`，暂存区（addition 与 removal）最终应该是什么状态？
- 如果对一个刚 `add` 过、但尚未被 `HEAD` 提交过的新文件执行 `rm`，暂存区和工作区文件分别应该怎么处理？

### Stage 2：分支切换与时间旅行（`checkout`、`branch`、`reset`）
- 为什么单文件检出（`checkout -- <file>` 和 `checkout <id> -- <file>`）不能清空暂存区，而 `checkout <branch>` 与 `reset <id>` 切换完成后必须清空暂存区？
- 在 `checkout <branch>` 与 `reset <commit id>` 中，如果检查到未追踪文件会被覆盖，你的代码顺序如何保证报错中止后，其他工作区文件、分支指针和暂存区全部保持原状？

### Stage 3（选做）：DAG 分叉点与三方合并（`merge`）
- 在带历史合并的 DAG 中，如何用 BFS 找出 `current` 与 `given` 真正有效的分叉点（既排除掉更老的祖先，又在平级公共祖先中选出离当前分支最近的一个）？
- 发生冲突时（包括一侧修改一侧删除），整文件冲突标记的起止格式是什么？合并提交的两个父提交顺序如何确定？
