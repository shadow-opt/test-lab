# 02. 从 C 到现代 C++17 与面向对象

你已经会写基础 C 语言了：变量、循环、函数、数组、`struct` 和指针。这一讲不打算把整本 C++ 语法手册倒给你，而是沿着你已经熟悉的 C 语言往前走，看看 C++ 怎么解决 C 里那些让人头疼的问题，顺便把做 Lab 1 所需的现代 C++17 特性讲透。

如果觉得篇幅长，可以读完前两节先去写 Lab 1 的 `Inventory`，再回头读后三节完成 `Entity` 和 `Arena`。

---

## 1. 从 C 的 `struct` 到 C++ 的 `class`

在 C 语言里，表达一个带有状态的数据结构（比如一个三角形，或者游戏里的一个角色），我们通常写一个 `struct`，再在外面写一堆以类型名开头的函数，每次调用都把对象地址传进去：

```c
// C 风格写法
struct Triangle {
    double a;
    double b;
    double c;
};

void Triangle_init(struct Triangle* tri, double a, double b, double c) {
    tri->a = a;
    tri->b = b;
    tri->c = c;
}

double Triangle_perimeter(const struct Triangle* tri) {
    return tri->a + tri->b + tri->c;
}

void Triangle_scale(struct Triangle* tri, double s) {
    tri->a *= s;
    tri->b *= s;
    tri->c *= s;
}

int main() {
    struct Triangle t1;
    Triangle_init(&t1, 3, 4, 5);
    Triangle_scale(&t1, 2);
    printf("%f\n", Triangle_perimeter(&t1));
}
```

这套写法能工作，但有三个不太舒服的地方：数据和操作数据的函数彼此分离；调用方很容易忘了调 `Triangle_init` 就直接用未初始化的 `t1`；任何外部代码都可以直接写 `t1.a = -10` 把数据改坏，我们只能靠程序员自觉遵守约定。

C++ 的 `class` 就是针对这三个问题设计的。它把成员变量和成员函数放在一起，用 `private:` 和 `public:` 让编译器强制执行访问控制，并把对象的创建和初始化合二为一：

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
        return this->a_ + this->b_ + this->c_;
    }

    void scale(double s) {
        this->a_ *= s;
        this->b_ *= s;
        this->c_ *= s;
    }
};

int main() {
    Triangle t1(3, 4, 5);
    t1.scale(2);
    std::cout << t1.perimeter() << "\n";   // std::cout 类似 printf，按类型自动输出
}
```

把这两份代码一行一行对照着看，就能瞬间明白 C++ 类里最核心的几个机制。（代码里 `std::cout << ...` 是 C++ 标准库的输出流，作用和 C 里的 `printf` 类似，好处是不用手写 `%d`、`%f`、`%s` 格式占位符，编译器会根据变量类型自动处理。）

首先是隐式的 `this` 指针。在 C 写法里，`Triangle_scale(Triangle* tri, double s)` 显式把对象指针 `tri` 当成第一个参数传进去；在 C++ 里，你写 `t1.scale(2)` 时，编译器在背后默默把 `&t1` 当作一个隐藏指针 `this` 传给了 `scale`。在成员函数里写 `a_` 和写 `this->a_` 完全等价——只要没有同名的局部变量遮住它，通常直接写 `a_` 就行（这也是课程里习惯给成员变量末尾加下划线 `a_` 的原因，一眼就能和参数 `a` 分开）。

其次是写在成员函数末尾的 `const`。回头看看 C 写法里的 `double Triangle_perimeter(const struct Triangle* tri)`：我们在指针前面加了 `const`，表示这个函数只读 `tri`、不修改它。到了 C++ 里，`this` 指针是隐藏的，没地方在参数列表里给它加 `const`，语言就把这个 `const` 放到了参数列表的后面：`double perimeter() const`。它让隐式的 `this` 变成了 `const Triangle*`，这样只读的 `const Triangle` 对象才能调用它：

```cpp
const Triangle t1(3, 4, 5);
std::cout << t1.perimeter() << "\n";  // 合法：perimeter() 承诺不修改对象
t1.scale(2);                          // 编译错误：不能在 const 对象上调用非 const 函数
```

访问控制方面，写在 `private:` 下面的成员只能被本类自己的成员函数访问，外部写 `t1.a_ = -10` 会直接编译失败；写在 `public:` 下面的则是对外暴露的接口。此外还有一种 `protected:`，它对外隐藏，但允许子类访问（例如 Lab 1 里 `Entity` 的 `setHp`）。

### 构造函数与成员初始化列表

和类同名、没有返回值类型的函数叫构造函数（比如上面的 `Triangle(double a, double b, double c)`）。创建对象时，C++ 保证会自动调用它，不再需要像 C 那样先声明变量再记着调 `init`。

如果你写过这样的构造函数：

```cpp
// 不太好的写法
class Person {
    std::string name_;
    int age_;
public:
    Person(std::string name, int age) {
        name_ = name;   // 这是赋值，不是初始化
        age_ = age;
    }
};
```

它虽然能编译，但其实做了多余的事。在 C++ 里，进入构造函数的左大括号 `{` 之前，所有成员变量就已经先被默认初始化过一遍了：`name_` 先被构造成了一个空字符串，进入函数体后又执行了一次赋值把新字符串拷贝进去。更麻烦的是，遇到引用成员、`const` 成员，或者子类构造时要初始化基类部分，它们根本不允许“先默认构造再赋值”。

正确的写法是用成员初始化列表——写在参数列表后的冒号 `:` 与函数体 `{}` 之间：

```cpp
class Person {
    std::string name_;
    int age_;
public:
    Person(std::string name, int age)
        : name_(name), age_(age) {}
};
```

成员变量按它们在类中声明的顺序依次在初始化列表里完成构造；若函数体里没有其他检查逻辑，大括号留空即可。

### 头文件、源文件、命名空间与 `::`

真实项目里，类的声明放在头文件（`.hpp`）里，成员函数的具体实现写在对应的源文件（`.cpp`）里。头文件开头写 `#pragma once`，防止同一个头文件被间接 `#include` 多次引发重定义错误。

为了避免不同模块的同名类互相打架，C++ 用 `namespace` 把代码包在命名空间里（标准库在 `std` 里，Lab 1 在 `dungeon` 里）。在 `.cpp` 里实现成员函数时，用作用域运算符 `::` 指明它属于哪个类：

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
void Inventory::addItem(const std::string& name, int count) {
    // ...
}

int Inventory::countOf(const std::string& name) const {
    // ...
}
}
```

这里有两个初学者几乎一定会撞一次的语法规则：

- 头文件里写了默认参数（如 `int count = 1`），在 `.cpp` 的实现里不能再重复写 `= 1`。
- 头文件里声明了 `static` 成员函数（属于整个类本身、不依赖具体对象，调用时写 `Arena::duel(a, b)`），在 `.cpp` 里实现时同样不能再重复写 `static`。

---

## 2. 引用与标准库容器

### 引用：更干净的指针替代品

在 C 语言里，函数想要修改调用方的变量，或者想避免拷贝一个大结构体，都要传指针并在调用方写 `&`、在函数里写 `->`。C++ 提供了引用（Reference）。写 `int& r = x;` 时，`r` 就是 `x` 的别名，两者指向同一块内存。

和指针相比，引用在定义时必须立刻绑定到某个对象，不能是空值，绑定之后也不能改指别的对象，访问成员直接用 `.`。所以在 C++ 里，传参习惯很明确：

- `int`、`double`、`bool` 这样的小类型，直接按值传递。
- `std::string`、`std::vector`、`std::map` 和自定义类，如果函数只需要读它，一律传常引用 `const T&`（零拷贝，编译器又保证不会误改它）。
- 如果函数确实要修改调用方传入的对象（比如 `Mage::castSpell(Entity& target)`），传普通引用 `T&`。

### `std::string`、`std::vector` 与 `std::map`

在 C 里处理字符串要操心缓冲区长度、`'\0'` 和 `strcmp`，处理动态数组要手写 `malloc` 和 `realloc`。现代 C++ 把这些全都交给标准模板库（STL）：

```cpp
#include <iostream>
#include <sstream>
#include <string>
#include <vector>

std::string role = "Warrior";
std::string name = "Arthur";
if (name == "Arthur") {                  // 直接按内容比较，不是比指针地址
    std::ostringstream oss;              // 像 cout 一样拼接混合类型，比 snprintf 安全
    oss << role << " " << name << " (HP: " << 80 << "/" << 80 << ")";
    std::string desc = oss.str();
}
```

`std::string` 内部自己记录长度（`size()`），离开作用域自动释放内存。常用操作还有 `empty()`、`substr(pos, len)`、`find(sub)`（找不到返回 `std::string::npos`），以及判断前缀的 `s.rfind(prefix, 0) == 0`（C++17 尚无 `starts_with`，`rfind(prefix, 0)` 只在下标 0 位置匹配前缀）。

需要变长数组时用 `std::vector<T>`（连续内存，`push_back` 在末尾追加，`size` 看长度，`empty` 判空）。需要键值映射时，Lab 1 的 `Inventory` 和后面的 Gitlet 都大量使用 `std::map<K, V>`。`std::map` 底层是一棵平衡树，查找很快（$O(\log n)$），最大的好处是遍历时永远按键（Key）的顺序严格升序排列——所以 `Inventory::listItems()` 和 Gitlet 的 `status` 天然就是字典序，不用额外排序。类似地，`std::set<T>` 是只存键、不存值的有序去重集合（后面 Gitlet 用来记录待删除的文件名列表）；如果只需要快速判重而不关心顺序（比如图搜索里的 `visited`），则用基于哈希表的 `std::unordered_set` / `std::unordered_map`。

用 `std::map` 时有一个非常隐蔽的坑，来看下面这段试图实现 `Inventory::countOf` 的代码：

```cpp
class Inventory {
    std::map<std::string, int> items_;
public:
    int countOf(const std::string& name) const {
        return items_[name];   // 报错！无法通过编译！
    }
};
```

为什么一行看似无害的 `items_[name]` 会编译报错？因为 `std::map` 的方括号运算符 `[]` 有一个隐藏行为：当 `name` 不在 `map` 里时，它会自动往 `map` 里插入一个默认值为 `0` 的新条目再返回引用！正因为 `[]` 可能会修改 `items_`，它不能在末尾标了 `const` 的 `countOf` 函数里使用（就算能用，查一个不存在的物品却偷偷塞进一条 `0` 记录也是 Bug）。

只读查询应该用 `find()` 返回迭代器（Iterator，可以理解成指向容器里某个元素的广义指针）：

```cpp
int Inventory::countOf(const std::string& name) const {
    auto it = items_.find(name);
    if (it == items_.end()) {
        return 0;
    }
    return it->second;   // 指向 std::pair：it->first 是键（物品名），it->second 是值（数量）
}
```

这里的 `auto` 让编译器自动推导出冗长的迭代器类型 `std::map<std::string, int>::const_iterator`；`items_.end()` 是一个代表“没找到”的哨兵位置。删除条目时同样可以用 `items_.erase(it)`。遍历 `std::map` 时，C++17 支持结构化绑定配合范围 `for`，写起来非常清爽：

```cpp
std::vector<std::pair<std::string, int>> Inventory::listItems() const {
    std::vector<std::pair<std::string, int>> result;
    for (const auto& [name, count] : items_) {
        result.push_back({name, count});   // 也可以写 result.emplace_back(name, count) 直接在末尾构造 pair
    }
    return result;
}
```

另外两个在 Lab 1 里很顺手的标准库函数在 `<algorithm>` 里：`std::clamp(v, lo, hi)` 把 `v` 截断在 `[lo, hi]` 闭区间内，`std::max(a, b)` 取较大值。

---

## 3. 继承与多态

在 Lab 1 的竞技场里，我们有 `Warrior`、`Mage` 和 `Goblin` 三种角色，它们都继承自共同的基类 `Entity`（`class Warrior : public Entity`）。子类构造函数通过初始化列表先调用基类构造函数，再初始化自己的成员：

```cpp
Warrior::Warrior(std::string name, int maxHp, int attack, int armor)
    : Entity(name, maxHp, attack), armor_(armor) {}
```

继承让我们可以在任何期待 `Entity` 的地方传入一个 `Warrior` 或 `Goblin`。但要让这件事真正工作起来，必须通过引用或指针间接访问。看看如果直接按值拷贝会发生什么：

```cpp
class Bird {
protected:
    std::string name_;
public:
    Bird(std::string name) : name_(name) {}
    void talk() const { std::cout << "tweet\n"; }
};

class Chicken : public Bird {
    int eggs_ = 0;
public:
    Chicken(std::string name) : Bird(name) {}
    void talk() const { std::cout << "bawwk\n"; }
};

class Duck : public Bird {
public:
    Duck(std::string name) : Bird(name) {}
    void talk() const { std::cout << "quack\n"; }
};

int main() {
    Chicken myrtle("Myrtle");
    Bird b = myrtle;     // 对象切片！只拷贝了 Bird 部分，eggs_ 被切掉了
}
```

一个 `Chicken` 对象比 `Bird` 对象更大（多了一个 `eggs_` 字段），把它塞进一个按值分配的 `Bird` 变量里，多余的子类字段会被直接切掉——这叫对象切片（Object Slicing）。改用基类引用或指针就可以避免拷贝和切片：

```cpp
Bird& ref = myrtle;
Bird* ptr = &myrtle;
```

### 静态绑定与动态绑定（`virtual`）

现在把一群不同的鸟放进同一个基类指针数组里，让它们依次叫一声：

```cpp
void allTalk(Bird* birds[], int n) {
    for (int i = 0; i < n; ++i) {
        birds[i]->talk();
    }
}

int main() {
    Chicken c("Myrtle");
    Duck d("Donald");
    Bird* arr[] = { &c, &d };
    allTalk(arr, 2);
}
```

运行上面这段代码，输出可能会让你意外：

```console
$ ./birds
tweet
tweet
```

为什么 `Chicken` 和 `Duck` 都叫成了 `tweet`？因为在 `birds[i]->talk()` 这一行里，接收者的静态类型（代码里声明的类型）是 `Bird`，而动态类型（运行时实际指向的对象类型）是 `Chicken` 和 `Duck`。C++ 出于性能考虑，默认采用静态绑定——编译期只看静态类型，直接把调用写死成 `Bird::talk()`。

想要让程序在运行时根据对象的真实动态类型选择函数（动态绑定），只需要在基类的函数声明前加上 `virtual` 关键字：

```cpp
class Bird {
public:
    virtual void talk() const { std::cout << "tweet\n"; }
};
```

`allTalk` 一行代码都不用改，重新编译运行：

```console
$ ./birds
bawwk
quack
```

编译器在背后做的工作很直白：凡是包含 `virtual` 函数的类，编译器都会为它生成一张虚函数表（vtable），记录该类各个虚函数的实际入口地址；每个对象实例里多藏一个指针（vptr）指向自己所属类的虚函数表。调用虚函数时，程序多走一步查表跳转，就找到了动态类型对应的版本：

![对象切片与虚函数表动态派发](images/cpp-slicing-and-vtable.svg)

顺便注意两点：在 `.cpp` 里实现虚函数时，和 `static` 一样，不要在类外定义处重复写 `virtual`；另外，如果基类用于多态，它的析构函数也必须声明为 `virtual`（`virtual ~Entity() = default;`，对象销毁时自动调用的 `~类名()` 叫析构函数，`= default` 表示让编译器生成默认实现），否则通过基类指针 `delete` 一个子类对象时，只会运行基类析构函数而跳过子类析构函数，属于未定义行为。

### `override` 关键字与显式调用基类函数

动态绑定要求子类函数的签名与基类虚函数完全一字不差（包括参数类型和末尾的 `const`）。看一个非常隐蔽的错误：

```cpp
class Chicken : public Bird {
public:
    void talk() {                // 不小心漏写了 const！
        std::cout << "bawwk\n";
    }
};
```

这段代码能顺利通过编译，但通过 `Bird*` 调用 `talk()` 时依然打印 `tweet`！因为少了 `const`，编译器认为 `Chicken::talk()` 是一个签名不同的新函数，并没有重写 `Bird::talk() const`。

为了把这种静默 Bug 提前扼杀在编译期，C++11 引入了 `override` 关键字，告诉编译器“我这里就是要重写基类的虚函数，如果没对上请直接报错”：

```cpp
class Chicken : public Bird {
public:
    void talk() override {
        std::cout << "bawwk\n";
    }
};
```

这次编译器会立刻拦住你，把错因指得清清楚楚：

```text
error: 'void Chicken::talk()' marked 'override', but does not override
```

补上 `const` 写成 `void talk() const override`，问题立刻解决。

另一个在写 Lab 1 时常见的坑是：子类重写了基类的虚函数，但又想在里面复用基类的默认逻辑。比如 `Warrior::takeDamage(int dmg)` 扣除护甲后，要调用基类 `Entity` 的扣血逻辑：

```cpp
void Warrior::takeDamage(int dmg) {
    if (dmg <= 0) return;
    int reduced = std::max(1, dmg - armor_);
    Entity::takeDamage(reduced);   // 必须写 Entity::，否则会无限递归调用自己直到栈溢出！
}
```

### 纯虚函数与抽象类

有些函数在基类里写不出合理的默认实现——比如 `Entity` 的 `computeDamage()` 和 `role()`，不同职业算伤害的方式各不相同。在基类里给虚函数末尾写上 `= 0`，它就成了纯虚函数：

```cpp
class Entity {
public:
    virtual ~Entity() = default;
    virtual int computeDamage() const = 0;
    virtual std::string role() const = 0;
};
```

这里的 `= 0` 只是一种语法标记，不是把函数赋值为 0。包含纯虚函数的类叫抽象类，不能直接创建它的实例（`Entity e(...);` 会编译报错），但可以声明 `Entity&` 引用或 `Entity*` / `std::unique_ptr<Entity>` 指针去指向实现了全部纯虚函数的具体子类对象。

---

## 4. 动态内存、RAII 与 `std::unique_ptr`

现在我们回到 Lab 1 的 `Arena`。竞技场需要把 `Warrior`、`Mage`、`Goblin` 装进同一个 `std::vector` 里。因为不能写 `std::vector<Entity>`（抽象类不能实例化，也会对象切片），所以我们必须把各个角色分配在堆上，在 `vector` 里存指针。

在 C 或者旧式 C++ 里，这意味着用 `new` 创建对象，再记得在合适的时机逐个 `delete`。但这非常容易出事故：

```cpp
void simulate() {
    Entity* a = new Warrior("Arthur", 80, 15, 4);
    Entity* b = new Goblin("Grik", 40, 9);

    if (!a->isAlive()) {
        delete a;
        return;       // 忘了 delete b，内存泄漏
    }
    // 如果中间有函数抛出异常，下面的两个 delete 都会被跳过
    delete a;
    delete b;
}
```

现代 C++ 解决这个问题的核心思想叫 RAII（Resource Acquisition Is Initialization，资源获取即初始化）。名字很学术，道理却极其朴素：C++ 保证，任何栈上的局部对象离开大括号作用域时，不管函数是正常结束、中途提前 `return` 还是抛出了异常，它的析构函数都一定会被调用。于是，只要把堆内存（或文件句柄、锁）的生命周期托管给一个栈对象的构造函数和析构函数，资源就绝不会忘记释放。

其实你早就已经在用 RAII 了：`std::string` 和 `std::vector` 内部都在堆上申请了内存，但你从来不需要手动 `free` 它们，因为它们离开作用域时析构函数会自动清理。

针对堆上的单个对象，标准库 `<memory>` 提供了智能指针 `std::unique_ptr<T>`。它是一个轻量级的栈对象，内部包着一个裸指针，表达“独占所有权”——同一份堆对象只能被一个 `unique_ptr` 拥有；当这个 `unique_ptr` 被销毁时，它的析构函数自动替你执行 `delete`。

创建对象时用 `std::make_unique`，整份代码里完全不需要出现 `new` 和 `delete`：

```cpp
#include <memory>
#include <utility>
#include <vector>

std::vector<std::unique_ptr<Entity>> fighters;
fighters.push_back(std::make_unique<Warrior>("Arthur", 80, 15, 4));
```

如果你先把智能指针存进了一个局部变量，再试图把它传给 `push_back` 或 `arena.addEntity`：

```cpp
std::unique_ptr<Entity> goblin = std::make_unique<Goblin>("Grik", 40, 9);
fighters.push_back(goblin);   // 编译错误！
```

编译器会拒绝你，并报出一段经典错误：

```text
error: use of deleted function 'std::unique_ptr<Entity>::unique_ptr(const std::unique_ptr<Entity>&)'
```

它是在保护你：如果 `unique_ptr` 允许被拷贝，`goblin` 和 `fighters` 里就会同时存着同一个堆地址，等两者先后销毁时会对同一块内存 `delete` 两次，程序直接崩溃。

想要把堆对象的所有权从 `goblin` 移交给容器，用 `std::move` 显式表达“转移所有权”：

```cpp
fighters.push_back(std::move(goblin));
// 此时 goblin 已经变成 nullptr，所有权完全属于 fighters。
// 等 fighters 离开作用域时，里面的每个角色都会按各自真实的子类析构函数自动释放。
```

`std::move` 并没有拷贝整个 `Goblin` 对象，只是把里面的指针地址移交过去，并把原来的 `goblin` 置为空指针（C++ 用关键字 `nullptr` 表示空指针，替代 C 里本质上是整数 `0` 的 `NULL`）：

![std::unique_ptr 独占所有权与 std::move 移交](images/cpp-unique-ptr-move.svg)

顺便一提，`std::move` 也常用来避免拷贝较长的 `std::string`——比如在构造函数初始化列表里写 `: name_(std::move(name))`，就能把按值传进来的字符串内部缓冲区直接转交给成员变量 `name_`。

遍历 `std::vector<std::unique_ptr<Entity>>` 时记得写 `for (const auto& e : entities_)`——如果漏了 `&`，范围 `for` 会试图拷贝每个 `unique_ptr`，同样会触发上面的编译报错。

最后留意接口上的所有权约定：

- 像 `Arena::addEntity(std::unique_ptr<Entity> entity)` 这样接收 `unique_ptr` 的函数，表示它要接管这个对象的生命周期（内部判空 `if (entity)` 后再用 `std::move(entity)` 存进 `entities_`）。
- 像 `Arena::duel(Entity& a, Entity& b)` 这样接收 `Entity&` 的函数，表示它只是临时借用这两个角色打一场架，不接管所有权。在 `Arena::battleRoyale()` 里，可以用 `e.get()` 从 `unique_ptr` 拿到临时的观察指针 `Entity*`，再解引用 `*first` 传给 `duel`（`get()` 只是借看地址，不会交出所有权）。

---

## 5. 遇到编译报错或测试失败时怎么办

C++ 编译器报错有时一屏几十行，其实只要往上翻，专心修好**第一条 `error:`**，后面的连锁报错往往会跟着全部消失。

跑 Lab 1 测试时，除了用 `python3 scripts/run_tests.py --lab lab1` 跑全套测试，你也可以直接运行编译出来的测试程序，并传入一个关键词只跑某一个失败的用例：

```console
$ ./build/lab1-cpp-oop/lab1_public_tests "Warrior"
[PASS] Warrior armor reduces damage with minimum of 1
----------------------------------------
Summary: 1 passed, 0 failed
```

如果程序运行结果不对，随时可以用 `std::cerr << "hp=" << hp_ << "\n";` 打印中间状态排查（排查完记得删掉）。

现在可以打开 [lab1-cpp-oop/README.md](../lab1-cpp-oop/README.md)，动手完成 Lab 1。
