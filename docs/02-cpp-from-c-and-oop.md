# 02. 从 C 到现代 C++17 与轻量面向对象

你已经会写基础 C 语言了：变量、循环、函数、数组、`struct` 和指针。这一讲沿着你熟悉的 C 语言往前走一步，介绍做 Lab 1 所需的现代 C++17 核心工具：类封装、`const`、STL 容器、`std::optional`、基础虚函数多态以及 `std::unique_ptr`。

---

## 1. 从 C 的 `struct` 到 C++ 的 `class`

在 C 语言里，表达一个带状态的数据结构，通常写一个 `struct`，再在外面写一堆接收对象指针的函数：

```c
// C 风格写法
struct Triangle {
    double a, b, c;
};

void Triangle_init(struct Triangle* tri, double a, double b, double c) {
    tri->a = a; tri->b = b; tri->c = c;
}

double Triangle_perimeter(const struct Triangle* tri) {
    return tri->a + tri->b + tri->c;
}
```

这套写法有两个不方便的地方：调用方容易忘了先调用 `init` 就直接使用未初始化的结构体；外部代码也能随便写成 `t1.a = -10` 把内部数据改坏。C++ 的 `class` 把成员变量和成员函数组织在一起，用 `private:` / `public:` 做访问控制，并在创建对象时自动调用构造函数完成初始化：

```cpp
// C++ 风格写法
class Triangle {
private:
    double a_;
    double b_;
    double c_;

public:
    Triangle(double a, double b, double c) : a_(a), b_(b), c_(c) {}

    double perimeter() const {
        return a_ + b_ + c_;
    }

    void scale(double s) {
        a_ *= s;
        b_ *= s;
        c_ *= s;
    }
};
```

对比上面两份代码，关注四个关键语法：

1. **隐式 `this` 指针**：当你写 `t1.scale(2)` 时，编译器在背后悄悄把 `&t1` 当作一个隐藏参数 `this` 传进函数。成员函数里直接写 `a_` 就等价于 `this->a_`。习惯上我们会给成员变量末尾加下划线（`a_`），避免和构造函数参数名（`a`）冲突。
2. **成员函数末尾的 `const`**：对应 C 写法里的 `const struct Triangle* tri`。写成 `double perimeter() const` 表示该函数承诺不修改对象状态；一个只读的 `const Triangle` 对象只能调用末尾带 `const` 的成员函数。
3. **访问控制**：`private:` 下面的成员只能被本类自己的成员函数访问；`public:` 是对外接口；`protected:` 对外隐藏，但允许派生类（即后文第 3 节的子类）访问（例如 Lab 1 里 `Entity` 的 `setHp`）。
4. **成员初始化列表**：构造函数参数列表后面 `: a_(a), b_(b), c_(c)` 叫初始化列表。它会在进入 `{}` 函数体之前直接初始化好所有成员（相比在函数体里写 `a_ = a;` 可以避免“先默认构造再赋值”的多余开销，而且初始化引用成员和基类部分必须用初始化列表）。

### 头文件、源文件、命名空间与 `::`

真实项目里，类的声明放在头文件（`.hpp`）里，成员函数实现放在源文件（`.cpp`）里。头文件开头写 `#pragma once`，防止重复包含触发重定义；代码通常放进 `namespace`（标准库在 `std`，Lab 1 在 `dungeon`）里避免命名冲突。符号 `::` 叫作用域运算符，表示后面的名字属于前面的命名空间或类，比如 `std::string` 表示 `std` 里的 `string`，`Inventory::addItem` 表示 `Inventory` 类里的成员函数 `addItem`。

```cpp
// Inventory.hpp
#pragma once
#include <string>

namespace dungeon {
class Inventory {
public:
    void addItem(const std::string& name, int count = 1);
    int countOf(const std::string& name) const;
};
}
```

```cpp
// Inventory.cpp
#include "Inventory.hpp"

namespace dungeon {
void Inventory::addItem(const std::string& name, int count) { /* ... */ }
int Inventory::countOf(const std::string& name) const { /* ... */ }
}
```

注意两条语法细节：在 `.hpp` 里写了默认参数（`int count = 1`），在 `.cpp` 写实现时**不要再重复写**默认值；另外，如果在成员函数前加了 `static`（例如 `static std::optional<std::string> duel(...)`），表示它属于整个类本身、没有隐式 `this` 指针，无需创建对象即可通过 `Arena::duel(...)` 直接调用，在 `.cpp` 里实现时同样不要再重复写 `static`。

---

## 2. 引用、标准库容器与 `std::optional`

### 引用（Reference）

C++ 的引用 `T&` 可以看作“绑定到已有对象的别名”：定义时必须绑定、不能为 `nullptr`（C++ 里的空指针，用来替代旧 C 代码里本质上是整数 `0` 的 `NULL`）、访问成员直接用 `.`。函数传参按下面三条选即可：

- `int`、`double`、`bool` 这类小类型：按值传递。
- `std::string`、`std::vector`、`std::map` 等大对象，函数只读不改：一律传常引用 `const T&`（零拷贝且禁止误改）。
- 函数需要修改传入对象（例如 `Arena::duel(Entity& a, Entity& b)` 让双方互相扣血）：传普通引用 `T&`。

### `std::string`、`std::vector`、`std::map` 与 `std::set`

现代 C++ 把字符串拼接和动态数组内存管理全部交给标准库（STL），离开作用域自动释放：

```cpp
#include <sstream>
#include <string>

std::ostringstream oss;   // 用 << 把不同类型依次写入内存字符串流，类似动态版 sprintf
oss << role << " " << name << " (HP: " << 80 << "/" << 80 << ")";
std::string desc = oss.str();
```

`std::cout`（需要 `#include <iostream>`）也是类似的流对象，区别在于它把 `<<` 写入的内容打印到终端屏幕。`std::string` 最常用的几个成员函数是 `empty()`（是否为空）、`size()`（字符长度）、`substr(pos, len)`（截取子串）和 `find(sub)`（查找子串位置，找不到时返回 `std::string::npos`）。

本课程高频使用的四个容器：

- `std::vector<T>`：连续内存的动态数组（`push_back`、`size`、`empty`）。
- `std::map<K, V>`：按键（Key）严格升序排列的键值映射（查找复杂度 `O(log n)`）。Lab 1 的 `Inventory::listItems()` 和 Gitlet 的 `status` 都靠它天然输出字典序。
- `std::set<T>`：有序且自动去重的集合（适合 Gitlet 的待删除文件名列表）。
- `std::unordered_set<T>` / `std::unordered_map<K, V>`：基于哈希表的无序集合/映射，适合只需要快速判断“某个元素是否出现过”、不关心排列顺序的场景。

使用 `std::map` 做只读查询时要小心一个经典报错：`items_[name]` 在 `const` 成员函数里无法通过编译。原因是方括号 `[]` 在键不存在时会自动往 `map` 里插入一条默认值，不属于只读操作。只读查询应当改用 `find()`：

```cpp
int Inventory::countOf(const std::string& name) const {
    auto it = items_.find(name);   // auto 让编译器自动推导变量类型
    if (it == items_.end()) {
        return 0;
    }
    return it->second;
}
```

这里的 `it` 叫**迭代器（Iterator）**，初学时可以把它理解成指向容器里某一条记录的指针：`find()` 没找到时会返回末尾哨兵 `items_.end()`；找到了就用 `it->first` 取键、用 `it->second` 取值；需要删除该条目时，可以直接调用 `items_.erase(it)`。

遍历容器时，C++ 提供了简洁的范围 `for` 循环。比如遍历一个整数数组，不需要再手写下标 `i`：

```cpp
std::vector<int> nums = {10, 20, 30};
for (int x : nums) {
    std::cout << x << "\n";
}
```

遍历 `std::map` 时，每一项包含键和值两份数据（`std::pair`），C++17 允许在范围 `for` 里用方括号把它们直接拆成两个名字（`const auto&` 表示只读引用，避免每轮循环拷贝字符串）：

```cpp
for (const auto& [name, count] : items_) {
    result.push_back({name, count});   // {name, count} 会构造一条 std::pair<std::string, int>
}
```

此外，`<algorithm>` 里的 `std::clamp(v, lo, hi)`（将 `v` 限制在 `[lo, hi]` 内）和 `std::max(a, b)` 在 Lab 1 中也会直接用到。

### 用 `std::optional` 表示“可能没有结果”

假设函数 `Arena::duel(Entity& a, Entity& b)` 最多打 100 回合：如果分出胜负，返回胜者名字；如果平局呢？在旧代码里，人常把胜者名和特殊约定混成一个 `std::string`（比如约定平局返回 `"Draw"`）。可万一竞技场里真的有个战士名字就叫 `"Draw"`，调用方立刻分不清他到底是赢了还是打平了。

C++17 提供了 `<optional>` 里的 `std::optional<T>`，专门用类型系统把“正常值”和“空值”分开：

```cpp
#include <optional>
#include <string>

std::optional<std::string> winner = Arena::duel(fighterA, fighterB);
if (winner.has_value()) {
    std::cout << "Winner: " << *winner << "\n";   // 用 *winner 取出 optional 内部的 string 值
} else {
    std::cout << "Draw!\n";
}
```

当平局或没有存活者时，函数直接写 `return std::nullopt;`；当需要给空结果一个默认值打印时，可以直接调用 `winner.value_or("None")`。后续在 Gitlet 里写“查找某个文件或 Commit 是否存在”时，`std::optional` 同样很好用。

---

## 3. 轻量面向对象：继承与多态

在 Lab 1 的竞技场里，我们有 `Warrior`（战士）和 `Goblin`（哥布林）两种角色，它们都继承自共同的抽象基类 `Entity`（`class Warrior : public Entity`）。子类的构造函数必须在初始化列表里先初始化基类部分：

```cpp
Warrior::Warrior(std::string name, int maxHp, int attack, int armor)
    : Entity(name, maxHp, attack), armor_(armor) {}
```

为什么需要多态？假设 `Arena` 要在同一个循环里对所有战士和哥布林调用 `computeDamage()`，但不同职业算伤害的方式完全不同。如果用“基类引用或指针”指向实际创建好的子类对象，并在基类接口上标注 `virtual`，C++ 就会在运行时根据对象的真实类型动态选择对应的函数实现：

```cpp
class Bird {
public:
    virtual ~Bird() = default;
    virtual void talk() const { std::cout << "tweet\n"; }
};

class Chicken : public Bird {
public:
    void talk() const override { std::cout << "bawwk\n"; }
};

class Duck : public Bird {
public:
    void talk() const override { std::cout << "quack\n"; }
};

void allTalk(Bird& b) {
    b.talk();   // 运行时分别输出 bawwk 和 quack
}
```

关于继承和多态，做 Lab 1 只需要记住五条实用规则：

1. **必须通过基类指针或引用触发多态**：如果写成按值赋值 `Duck d; Bird b = d;`，多余的子类字段会被直接裁掉（只保留基类那一半，常称对象切片），动态绑定也会失效。
2. **`virtual` 与 `override`**：在基类声明处加 `virtual`，在子类重写函数末尾加 `override`（这样一旦漏写 `const` 或参数类型不对，编译器会立刻报错提醒，而不是静默失效）。在 `.cpp` 写实现时同样不要重复写 `virtual` 或 `override`。
3. **析构函数也要写 `virtual`**：多态基类几乎总是写 `virtual ~Entity() = default;`（这里的 `= default` 表示让编译器自动生成默认析构实现），保证以后通过基类指针销毁子类对象时，子类的析构逻辑也能正确执行。
4. **纯虚函数与抽象类**：像 `virtual int computeDamage() const = 0;` 这样带 `= 0` 的函数叫纯虚函数（表示基类不提供实现，留给子类各自实现，注意和上面“生成默认实现”的 `= default` 区分）。包含纯虚函数的类叫抽象类，不能直接创建 `Entity` 对象，但可以用 `Entity&` 或 `std::unique_ptr<Entity>` 指向实现了全部纯虚函数的子类。
5. **在子类中复用基类函数**：`Warrior::takeDamage(int dmg)` 减免护甲后想调用基类 `Entity` 的扣血逻辑，必须显式加上类名限定：
   ```cpp
   Entity::takeDamage(reduced);   // 写对：调用基类版本；直接写 takeDamage(...) 会无限递归
   ```

---

## 4. 动态内存、RAII 与 `std::unique_ptr`

回到 `Arena`：因为不能写 `std::vector<Entity>`（抽象类不能实例化），竞技场需要把动态创建的 `Warrior` 和 `Goblin` 放进一个容器里。在旧式 C/C++ 里用裸 `new` / `delete`，只要函数中间提前 `return` 或抛出异常就极易内存泄漏。

现代 C++ 用 **RAII（Resource Acquisition Is Initialization）** 解决这个问题：把堆内存的生命周期绑定到一个栈上的管理对象，C++ 保证栈对象离开大括号作用域时一定自动调用析构函数清理资源（`std::string` 和 `std::vector` 内部就是靠它自动释放内存的）。

针对单个堆对象，标准库 `<memory>` 提供了独占所有权的智能指针 `std::unique_ptr<T>`。创建对象时直接用 `std::make_unique`，全程无需手写 `new` 和 `delete`：

```cpp
#include <memory>
#include <utility>
#include <vector>

std::vector<std::unique_ptr<Entity>> fighters;
fighters.push_back(std::make_unique<Warrior>("Arthur", 80, 15, 4));

std::unique_ptr<Entity> goblin = std::make_unique<Goblin>("Grik", 40, 9);
// fighters.push_back(goblin);             // 编译错误：unique_ptr 禁止拷贝，防止双重释放
fighters.push_back(std::move(goblin));     // 正确：把所有权转移给 fighters，goblin 变为 nullptr
```

![std::unique_ptr 独占所有权与 std::move 移交](images/cpp-unique-ptr-move.svg)

遍历 `std::vector<std::unique_ptr<Entity>>` 时，记得加引用避免拷贝：`for (const auto& e : entities_)`（访问指向的角色成员直接像普通指针一样写 `e->isAlive()`）。至于函数签名上的所有权约定也很直观：

- `Arena::addEntity(std::unique_ptr<Entity> entity)`：接收 `unique_ptr`，表示接管这个对象的生命周期（判空 `if (entity)` 后再 `std::move` 存进 `entities_`）。
- `Arena::duel(Entity& a, Entity& b)`：接收普通引用 `Entity&`，表示只是临时借用两个角色打一场决斗，不接管生命周期。在 `Arena::battleRoyale()` 中需要边遍历边暂存找到的前两位存活者，可以用 `e.get()` 从 `unique_ptr` 取出临时观察指针 `Entity*` 存进局部变量（如 `Entity* first = e.get();`），找齐两位后再解引用 `*first` 传给 `duel`。

---

## 5. 遇到编译报错或测试失败时怎么办

C++ 编译器报错有时一屏几十行，往上翻到**第一条 `error:`** 优先修好它，后面的连锁报错往往会跟着全部消失。

跑 Lab 1 测试时，除了用 `python3 scripts/run_tests.py --lab lab1` 跑全套测试，也可以先重新编译测试程序，再传入关键词单独运行某个用例（注意改完代码后必须先重新编译，否则跑到的还是旧程序）：

```console
$ cmake -S . -B build/lab1 -DCOURSE_LAB=lab1
$ cmake --build build/lab1 --target lab1_public_tests
$ ./build/lab1/lab1-cpp-oop/lab1_public_tests "Warrior"
[PASS] Warrior armor reduces damage with minimum of 1
----------------------------------------
Summary: 1 passed, 0 failed, 3 skipped
```

现在可以打开 [lab1-cpp-oop/README.md](../lab1-cpp-oop/README.md)，动手完成 Lab 1。
