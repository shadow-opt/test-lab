# 02. 从 C 到 C++17 · 背包和竞技场

Lab 1 有三个源文件。写 `Inventory.cpp` 时，你要按名称查找物品。写 `Entity.cpp` 时，战士和哥布林要用不同的规则计算伤害。到了 `Arena.cpp`，你还要让两种角色在同一个容器里参加比赛。

如果你熟悉 C 的结构体、函数和指针，可以从下面的例子开始。第 1、2 节足够你先试着写背包。写到角色和竞技场时，再回来看继承和所有权。

## 1. 从 C 的 `struct` 到 C++ 的 `class`

先看一个和背包无关的小例子。给定三条边，怎样在 C 里表示一个三角形并求出周长？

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

使用这段代码时，调用者得记得先调用 `Triangle_init`，以后也能直接修改任意一条边。在 C++ 中，可以让构造函数在对象创建时初始化三条边，再用 `private` 限制外部代码能怎样改动它们。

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

试着把这几行和前面的 C 函数对起来。

```cpp
Triangle t1(3, 4, 5);
t1.scale(2);
double length = t1.perimeter();  // 24
```

- 创建 `t1` 时，构造函数用 `: a_(a), b_(b), c_(c)` 初始化成员。这叫**成员初始化列表**。进入函数体时，三个成员已经有值了。这里用下划线区分成员名 `a_` 和参数名 `a`。
- 调用 `t1.scale(2)` 时，函数里的 `this` 指向 `t1`。写 `a_` 就是在访问 `this->a_`。C 版本中要显式传入的结构体指针，现在由成员函数调用提供。
- `perimeter() const` 末尾的 `const` 和 C 版本里的 `const struct Triangle*` 作用相似。通过只读的三角形可以求周长，却不能调用会改变边长的 `scale`。

外部代码可以调用 `public` 下的方法，不能直接给 `private` 下的 `t1.a_` 赋值。Lab 1 还用到 `protected`。例如战士可以在自己的成员函数里调用继承来的 `setHp`，竞技场却不能随意调用它。

### 从头文件找到要写的方法

打开 [Inventory.hpp](../lab1-cpp-oop/include/Inventory.hpp) 和 [Inventory.cpp](../lab1-cpp-oop/src/Inventory.cpp)。头文件给出类声明，源文件给出成员函数定义。下面只摘出两个方法，省略了其余成员。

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

`#pragma once` 防止同一头文件被重复包含。`namespace dungeon` 把实验里的名字放在一起，标准库则使用 `std`。作用域运算符 `::` 告诉编译器去哪里找名字。`std::string` 属于标准库，`Inventory::addItem` 属于背包类。

对照两段代码，默认参数 `count = 1` 只在声明里写一次，`countOf` 末尾的 `const` 却要在两处都写。后面遇到 `static` 成员函数时也留意这一点。`static` 只在类内声明时写。这样的函数没有 `this`，所以不用先创建竞技场就能调用 `Arena::duel(a, b)`。

## 2. 看懂背包的参数和返回值

### `const std::string& name` 中的 `&`

C++ 的引用 `T&` 为已有对象起了另一个名字。定义时就要绑定对象，用 `.` 访问成员。看看 Lab 1 里这三种传参方式。

| 参数 | 调用时发生什么 |
| --- | --- |
| `int count` | 复制一个整数。改变局部的 `count` 不影响传入的变量 |
| `const std::string& name` | 只读地使用调用者的字符串，传参时不用复制整个字符串 |
| `Entity& a` | 使用调用者的角色。决斗中扣掉的生命值，调用者也看得到 |

当需要表示“没有指向任何对象”时，可以使用值为 `nullptr` 的指针。普通引用需要绑定到有效对象。

### `std::string`、`std::vector`、`std::map` 与 `std::set`

在 `Entity::describe` 中，你要把角色名和两个整数拼成一行。可以用 `std::ostringstream` 把各部分依次写入内存，再用 `str()` 取出结果。下面假设 `role` 和 `name` 是两个字符串变量。

```cpp
#include <sstream>
#include <string>

std::ostringstream oss;   // 用 << 把不同类型依次写入内存字符串流，类似动态版 sprintf
oss << role << " " << name << " (HP: " << 80 << "/" << 80 << ")";
std::string desc = oss.str();
```

`std::cout`（需要 `#include <iostream>`）也是类似的流对象，区别在于它把 `<<` 写入的内容打印到终端屏幕。`std::string` 最常用的几个成员函数是 `empty()`（是否为空）、`size()`（字节数）、`substr(pos, len)`（截取子串）和 `find(sub)`（查找子串位置，找不到时返回 `std::string::npos`）。

选容器时，先看你要怎样取出数据。

- `std::vector<T>`：连续内存的动态数组（`push_back`、`size`、`empty`）。
- `std::map<K, V>`：按键（Key）严格升序排列的键值映射（查找复杂度 `O(log n)`）。Lab 1 的 `Inventory::listItems()` 和 Gitlet 的 `status` 都可以利用这个顺序。
- `std::set<T>`：有序且自动去重的集合（适合 Gitlet 的待删除文件名列表）。
- `std::unordered_set<T>` / `std::unordered_map<K, V>`：基于哈希表的无序集合/映射，适合只需要快速判断“某个元素是否出现过”、不关心排列顺序的场景。

假设背包里没有药水，调用一次 `countOf("Potion")` 之后，清单里应该多一项数量为 0 的药水吗？`items_[name]` 在找不到键时会插入一项，这也解释了为什么它在 `const` 成员函数中无法通过编译。只想查找时可以用 `find()`。

```cpp
int Inventory::countOf(const std::string& name) const {
    auto it = items_.find(name);   // auto 让编译器自动推导变量类型
    if (it == items_.end()) {
        return 0;
    }
    return it->second;
}
```

`it` 是一个迭代器，表示容器中的位置。没找到时，`find` 返回 `items_.end()`。先排除这种情况，再用 `it->first` 取键、`it->second` 取值。在允许修改背包的方法里，还可以用 `items_.erase(it)` 删除找到的条目。

如果需要依次访问每一项，可以用范围 `for` 循环。先看一个整数数组的例子。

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

假设决斗打满 100 回合，双方都还活着。你决定让 `duel` 返回字符串 `"Draw"` 表示平局。可如果有位战士就叫 Draw，他赢了比赛时，调用者该怎样区分这两种结果？

`std::optional<std::string>` 有两种状态。有值时，里面是胜者的名字，哪怕名字恰好是 `"Draw"`。没有胜者时，返回 `std::nullopt`。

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

`has_value()` 为真时才能用 `*winner` 取出名字。如果只想显示结果，可以像演示程序那样写 `winner.value_or("None")`。这里的 `"None"` 只决定屏幕上显示什么。

## 3. 为什么竞技场不用判断角色的种类

战士和哥布林都继承自 `Entity`。以 `class Warrior : public Entity` 为例，战士有角色共有的名字、生命值、攻击力，还多了一项护甲值。构造函数先初始化基类，再初始化护甲。

```cpp
Warrior::Warrior(std::string name, int maxHp, int attack, int armor)
    : Entity(std::move(name), maxHp, attack), armor_(armor) {}
```

决斗中，`a` 的类型是 `Entity&`，代码只写一次 `a.computeDamage()`。如果 `a` 引用的是战士，就调用战士的方法。换成哥布林，就用哥布林的方法。这个行为叫**多态**。

下面用鸟叫声做例子。假设把一只鸭子传给 `allTalk`，它会打印 `tweet` 还是 `quack`？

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
    b.talk();
}
```

```cpp
Duck duck;
allTalk(duck);       // quack
Bird copy = duck;
allTalk(copy);       // tweet
```

第一次调用通过 `Bird&` 引用了原来的鸭子。第二次传入的是新建的 `Bird` 对象，它只复制了鸭子里的基类部分。这叫**对象切片**。要保留原对象的类型，可以通过基类引用或指针访问它。

再打开 [Entity.hpp](../lab1-cpp-oop/include/Entity.hpp)，看几处声明。

- `virtual` 让程序根据实际对象选择实现。派生类写上 `override` 后，编译器会检查它是否真的重写了基类的方法。例如漏掉末尾的 `const` 就会报错。两者都不需要在类外的定义中重复写。
- `virtual int computeDamage() const = 0;` 声明了纯虚函数。`Entity` 是抽象类，不能直接创建实例。战士和哥布林各自实现了它。
- `virtual ~Entity() = default;` 要求编译器生成默认析构函数。这里的 `virtual` 保证了通过基类指针销毁角色时，也会调用派生类的析构函数。

战士受到攻击时要先减去护甲，再沿用基类的扣血逻辑。在 `Warrior::takeDamage` 中，要写 `Entity::takeDamage(reduced)`。少了 `Entity::`，调用的就是正在执行的那个函数。

## 4. 谁负责释放竞技场中的角色

决斗只需要临时访问两名角色，竞技场却要把他们一直保存到比赛结束。怎样让这两种关系在代码中看得出来？

`std::unique_ptr<T>` 表示独占所有权。管理对象销毁时，它负责释放所持有的资源。这种把资源的使用期限和对象的生命周期绑在一起的做法叫 RAII。局部对象在正常返回或异常展开时都会析构，无须在每个返回点手动清理。

把不同角色放在同一个容器里时，可以让容器保存 `std::unique_ptr<Entity>`。用 `std::make_unique` 创建角色，再把所有权交给容器。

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

把 `goblin` 移入容器之后，`goblin` 已经是空指针。角色仍然活着，由 `fighters` 中的智能指针持有。遍历时用 `for (const auto& e : entities_)` 避免复制智能指针，调用 `e->isAlive()` 判断角色是否存活。

回头看 [Arena.hpp](../lab1-cpp-oop/include/Arena.hpp) 的两个接口。

- `addEntity(std::unique_ptr<Entity> entity)` 接管角色。确认指针非空后，用 `std::move` 把它移入 `entities_`。
- `duel(Entity& a, Entity& b)` 只借用两个角色。寻找前两位存活者时，可以用 `Entity* first = e.get();` 暂时记下位置。确认找齐两人后，再用 `*first` 这样的引用传给 `duel`。借用期间要保证角色仍然存在。

## 5. 只检查刚改过的部分

编译失败时，先找第一条 `error:`，看看它指向哪个文件、哪一行。如果编译通过了，刚写完战士的护甲逻辑，可以只运行名称里包含 `Warrior` 的测试。每次改完源码都要重新编译。下面是通过时的输出。

```console
$ cmake -S . -B build/lab1 -DCOURSE_LAB=lab1
$ cmake --build build/lab1 --target lab1_public_tests
$ ./build/lab1/lab1-cpp-oop/lab1_public_tests "Warrior"
[PASS] Warrior armor reduces damage with minimum of 1
----------------------------------------
Summary: 1 passed, 0 failed, 3 skipped
```

回到 [Lab 1 题面](../lab1-cpp-oop/README.md)查看各方法的要求。在课程根目录运行 `python3 scripts/run_tests.py --lab lab1` 可以检查整个实验。
