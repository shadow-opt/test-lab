# Lab 2: 持久化与工程工具（Capers CLI）

- 预计耗时：1 到 2 天
- 前置阅读：[03. CMake、文件系统与对象持久化](../docs/03-cmake-filesystem-persistence.md)
- 核心练习内容：命令行参数解析、`std::filesystem` 目录与路径操作、纯文本对象序列化/反序列化、`utils::sha1()` 二进制哈希计算。

---

## 1. 背景与磁盘布局

本实验要求实现一个名为 `capers` 的持久化命令行程序。每次运行都在当前工作目录（CWD）下的 `.capers/` 目录中读写数据，使状态得以跨进程保存：

```text
.capers/
├── story            # 累积保存的故事文本
└── dogs/
    └── <dog_name>   # 每只狗对应的纯文本序列化文件
```

---

## 2. 骨架文件与推荐完成顺序

各文件分工如下：
- `src/main.cpp`：已完成命令行参数个数检查、整数校验与命令分发，无需修改。
- `include/Dog.hpp`、`include/CapersRepository.hpp`：类声明头文件，接口已固定。
- `src/CapersRepository.cpp`：已提供 `capersDir()`、`.capers/dogs/` 路径函数 `dogsDir()` 与 `.capers/story` 路径函数 `storyFile()`，你需要补全 `setupPersistence()` 与 4 个命令对应的静态方法。
- `src/Dog.cpp`：负责 `Dog` 对象的文本格式化、生日更新以及向磁盘读写序列化数据。

建议按以下顺序逐步实现并测试：
1. 先实现 `setupPersistence()` 与 `story`（`writeStory()`），打通目录创建与文件追加读取。
2. 再实现 `Dog` 的 `toString()`、`saveDog()`、`fromFile()`（注意 `breed` 可能含空格，建议按行序列化而非按空格分词）。
3. 接着实现 `dog`（`makeDog()`）与 `birthday`（`celebrateBirthday()`、`haveBirthday()`）。
4. 最后实现 `hash`（`hashFile()`），熟悉 `utils::readContents()` 与 `utils::sha1()` 的二进制读取和哈希接口。

---

## 3. 命令规格说明

以下所有正常输出与约定提示信息均打印至 stdout，并以退出码 `0` 结束。

### 3.1 `./capers story <text>`
- 确保 `.capers/` 目录存在。
- 将 `<text>` 与换行符 `\n` 追加写入 `.capers/story`。
- 将 `.capers/story` 的当前全部内容打印到 stdout。

### 3.2 `./capers dog <name> <breed> <age>`
- 确保 `.capers/dogs/` 目录存在。
- 构造 `Dog(name, breed, age)` 对象并持久化写入 `.capers/dogs/<name>`。如果同名文件已存在，直接覆盖保存原文件即可。
- 打印一行（注意空格与标点）：
  ```text
  Woof! My name is <name> and I am a <breed>! I am <age> years old! Woof!
  ```

### 3.3 `./capers birthday <name>`
- 从 `.capers/dogs/<name>` 反序列化加载 `Dog`。
- 如果该文件不存在，打印 `Dog <name> does not exist.` 并退出。
- 调用 `dog.haveBirthday()`：将年龄加 1，打印两行，再将更新后的对象保存回 `.capers/dogs/<name>`：
  ```text
  Woof! My name is <name> and I am a <breed>! I am <new_age> years old! Woof!
  Happy birthday! Woof! Woof!
  ```

### 3.4 `./capers hash <filepath>`
- 如果 `<filepath>` 不存在或不是普通文件，打印 `File does not exist.` 并退出。
- 使用 `utils::readContents()` 以二进制模式读取文件全部字节，调用 `utils::sha1()` 计算 40 位小写十六进制 SHA-1 并打印一行。

### 3.5 参数校验（已在 `src/main.cpp` 中提供）
- 未提供任何命令：`Must have at least one argument.`
- 未知命令：`Unknown command.`
- 参数个数或整数格式错误：`Incorrect operands.`

---

## 4. 完整终端示例与手工排查

因为 `capers` 会在当前工作目录生成 `.capers/`，建议先编译并在临时目录中手工运行验证（Windows MSVC 下可执行文件为 `build\lab2-persistence\Debug\capers.exe`）：

```bash
cmake --build build --target capers
CAPERS_BIN="$(pwd)/build/lab2-persistence/capers"

mkdir -p /tmp/capers_demo && cd /tmp/capers_demo
"$CAPERS_BIN" story "Once upon a time,"
# 输出:
# Once upon a time,

"$CAPERS_BIN" story "there was a C++ puppy."
# 输出:
# Once upon a time,
# there was a C++ puppy.

"$CAPERS_BIN" dog Snoopy "Golden Retriever" 5
# 输出:
# Woof! My name is Snoopy and I am a Golden Retriever! I am 5 years old! Woof!

"$CAPERS_BIN" birthday Snoopy
# 输出:
# Woof! My name is Snoopy and I am a Golden Retriever! I am 6 years old! Woof!
# Happy birthday! Woof! Woof!

printf "hello\n" > hello.txt
"$CAPERS_BIN" hash hello.txt
# 输出:
# f572d396fae9206628714fb2ce00f72e94f2258f
```

如果行为和预期不一致，可以直接查看 `.capers/` 里的实际文件来定位是写入格式还是读取解析出了问题：

```bash
ls -la .capers
cat .capers/story
cat .capers/dogs/Snoopy
```

---

## 5. 编译与自测

回到仓库根目录运行：

```bash
python3 scripts/run_tests.py --lab lab2
```
