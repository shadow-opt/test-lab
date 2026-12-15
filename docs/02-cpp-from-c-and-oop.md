# 02. 从 C 到 C++17

这一讲假定你写过 C 的函数，会用结构体和指针，能读懂 `p->count` 和 `&a`。第一次接触 C++ 时，先看 [Lab 1 的演示程序](../lab1-cpp-oop/src/main.cpp) 最后几行。

```cpp
Inventory bag;
bag.addItem("Potion", 2);
bag.addItem("Elixir", 1);
std::cout << "Inventory total items: " << bag.totalItems() << "\n";
```

按 [Lab 1 题面](../lab1-cpp-oop/README.md)开头的命令编译并运行初始代码，最后一行是

```text
Inventory total items: 0
```

这行输出分三次写成。`std::cout` 是 C++ 标准库提供的输出流，通常连到终端。第一个 `<<` 把引号里的文字写给它，第二个写入 `bag.totalItems()` 返回的整数，第三个写入换行符。和 C 里的 `printf` 相比，这里不用另写 `%d`，编译器根据右边表达式的类型选择怎样输出。

`Inventory bag;` 声明了一个叫 `bag` 的背包。接下来的两行各调用一次 `addItem`，分别放入两瓶药水和一瓶灵药。照此计算，最后应当得到 3。打开 [Inventory.cpp](../lab1-cpp-oop/src/Inventory.cpp)，可以看到 `addItem` 还没有保存任何东西，`totalItems` 直接返回 0。要改的是这两个函数，打印结果的那行可以原样保留。

调用者只需提供物品的名字和数量。实验在 [Inventory.hpp](../lab1-cpp-oop/include/Inventory.hpp) 里已经选好用 `std::map` 保存这些数据。先看只有一种物品的情形，再看为什么需要这张表。

## 两个背包

暂时只保留药水这一种物品。这样，每个背包只需一个整数。用 C 可以把数据和修改数据的函数写成下面这样。

```c
#include <assert.h>

struct Bag {
    int potions;
};

void add(struct Bag* bag, int n) {
    bag->potions += n;
}

int main(void) {
    struct Bag a = {0};
    struct Bag b = {0};
    add(&a, 2);
    assert(a.potions == 2);
    assert(b.potions == 0);
}
```

最后两行是断言。按通常的编译设置，`assert` 会检查括号里的条件。条件不成立时，程序会报告失败的位置并停止。这里两条断言都通过，程序正常结束，没有输出。

`add` 的第一个参数是指针。传入 `&a` 后，`bag->potions` 就是 `a.potions`。如果改成按值传递整个结构体，函数修改的是副本，返回后 `a.potions` 仍然为 0，第一条断言会失败。第二条断言记录了另一个要求，改动 `a` 时，`b` 的数量应当保持原值。

C++ 允许把操作背包的函数和背包的数据写在同一个类型定义里。这样的类型叫作类，按这个定义创建的 `a` 和 `b` 各是一个对象。下面的程序和刚才的 C 程序做相同的事。

```cpp
#include <cassert>

class Bag {
public:
    Bag() : potions_(0) {}

    void add(int n) {
        potions_ += n;
    }

    int count() const {
        return potions_;
    }

private:
    int potions_;
};

int main() {
    Bag a;
    Bag b;
    a.add(2);
    assert(a.count() == 2);
    assert(b.count() == 0);
}
```

在 C 里写 `add(&a, 2)`，指针由调用者显式传入。在 C++ 里写 `a.add(2)`，点号左边的对象决定这一次要修改哪个背包。进入 `add` 以后，可以用名叫 `this` 的指针取得这个对象的地址。于是函数体里的这一行

```cpp
potions_ += n;
```

写全了就是 `this->potions_ += n;`。换成 `b.add(2)`，同一段代码改的就是 `b`。像 `add` 这样属于某个类的函数叫**成员函数**，`potions_` 则是每个背包各自拥有的**成员变量**。末尾的下划线是这份代码给成员变量起名的习惯。

### 构造函数

在上面的 C 代码里，我们写了两次 `{0}`。现在只要写 `Bag a;`，就会调用这个和类同名的函数。

```cpp
Bag() : potions_(0) {}
```

这是**构造函数**。冒号之后是成员初始化列表。进入空的函数体 `{}` 之前，`potions_` 就已经初始化为 0 了。

如果把构造函数改成 `Bag() {}`，局部对象 `a` 里的整数便没有初值。`+=` 需要先读出旧值，再把加法的结果写回。即使某一次运行恰好得到 2，读取这个未初始化的整数在 C++17 中仍然是未定义行为。

### 对数量的限制

药水的数量应当始终大于等于零。假设 `a` 刚刚构造完，在 `main` 里分别尝试下面两种写法。

```cpp
a.potions_ = -3;
a.add(-3);
```

第一行通不过。`potions_` 写在 `private:` 下面，`main` 不能直接给它赋值。第二行调用的是 `public:` 下的方法。参数类型是 `int`，传入负数并不违反类型要求，程序会照常做加法，结果为 −3。

把 `add` 改成只接受正数以后，再考虑刚才那两行。现在外面的代码要改药水数量，得经过我们检查过的入口。以后加一个喝药水的方法，也要保证喝完之后数量还合法。

像“数量总是非负的”这样，在对象建好以后、每次公开操作结束时都应当成立的条件，叫作**不变量**。在 Lab 1 里，我们还会把这个条件再收紧一点。

## 用名字查数量

加入灵药以后，可以再声明一个 `int elixirs_;`。调用 `addItem(name, count)` 时，先比较 `name` 和 `"Potion"`，相等就改 `potions_`，再比较 `name` 和 `"Elixir"`。这段代码对两种物品足够用了。

考虑一下 `totalItems` 里的加法。要是有人在 `addItem` 中加了苹果，却忘了把苹果的数量也加进总数，两个函数对同一个背包就会给出矛盾的回答。更直接的办法是把名称也存进背包。这样，添加一种从未见过的物品，和添加一条数据是同一件事。

[Inventory.hpp](../lab1-cpp-oop/include/Inventory.hpp) 中只有一个私有成员。

```cpp
std::map<std::string, int> items_;
```

`std::string` 是字符串，`int` 是数量。`std::map` 把两者配成一对，给定名字就能查到数量。从前面那个例子走到这里，背包的内容可以画成这样。

```text
刚创建             {}
加两瓶药水         {"Potion": 2}
加一瓶灵药         {"Elixir": 1, "Potion": 2}
再加一瓶药水       {"Elixir": 1, "Potion": 3}
```

请看最后一行。如果现在返回 `items_.size()`，会得到 2 还是 4？

结果是 2。`size()` 数的是表里有几条记录。要知道背包里一共有几瓶药，得把右边的 1 和 3 加起来。`totalItems()` 要做的就是这个加法。

### 下标和查找

下面这段代码可以放在一个普通的 `main` 函数里试。需要的头文件是 `<map>`、`<string>` 和 `<iostream>`。

```cpp
std::map<std::string, int> stock;
stock["Potion"] += 2;
std::cout << stock.size() << "\n";
std::cout << stock["Elixir"] << "\n";
std::cout << stock.size() << "\n";
```

输出依次是 `1`、`0`、`2`。两次询问表的大小之间只有一次对 `stock["Elixir"]` 的读取，表的大小却变了。

在 `map` 上使用 `[]` 时，如果键还不存在，它会先插入这个键。这里的值是 `int`，初值为 0。这个行为对第一句加药水很方便，查库存时却给我们添了麻烦。

现在把背包的不变量说得更准确一些。**表里出现的每一种物品，数量都得大于零。** 用掉最后一瓶灵药，就把整条记录删掉。以后再查灵药，应该得到 0，表里也不该重新出现灵药。

这正是 `find` 派得上用场的地方。沿用上面的 `stock`，这回查一种没有的物品。

```cpp
auto it = stock.find("Apple");
if (it == stock.end()) {
    std::cout << "No apples\n";
} else {
    std::cout << it->first << " " << it->second << "\n";
}
```

`auto` 让编译器推断 `it` 的类型。这里的 `it` 是一个**迭代器**，可以理解为表中某一项的位置。没找到时，返回的是一个特殊位置 `end()`，这里没有可读的条目。找到了，`it->first` 是名称，`it->second` 是数量。需要删除这一项时用 `stock.erase(it)`，删完就不要再通过这个迭代器访问它了。

把 `find("Apple")` 换成 `find("Elixir")`。如果从头运行前面两段，`find` 会成功，得到的条目是 `Elixir 0`。如果删去打印 `stock["Elixir"]` 的那条语句，再从头运行，`find` 就会返回 `end()`。两次运行都没有向背包里添加灵药，区别只在于中途是否打印过数量。

由此可以写一个比“查不到时返回 0”更严格的检查。先记下背包清单，调用几次 `countOf` 查询不存在的物品，再取一次清单。两份清单应当完全相同。只检查返回值，很容易放过前面这种错误。

### 声明中的两处 `const`

回到 `Inventory.hpp`。这里摘了两个声明。

```cpp
void addItem(const std::string& name, int count = 1);
int countOf(const std::string& name) const;
```

C 里给函数传一个结构体，函数通常会得到一份副本。C++ 还可以传**引用**。例如下面的 `other` 是同一个背包的另一个名字。

```cpp
Inventory bag;
Inventory& other = bag;
other.addItem("Potion");
std::cout << bag.countOf("Potion") << "\n";
```

背包写好后，这里应该打印 1。去掉 `&`，改成 `Inventory other = bag;`，输出就变成 0。下图画的是执行完 `other.addItem("Potion")` 的那一刻。左边是程序里用的名字，右边每个方框表示一个背包。

![引用时两个名字指向同一个背包，复制时各有一份物品表](images/cpp-copy-reference.svg)

在上半图中，`bag` 和 `other` 是同一个对象的两个名字。声明引用时要说明它指的是谁，此后这个关系就固定了。在下半图中，`other` 是新建的对象。创建它时，编译器生成的复制构造函数逐个复制 `Inventory` 的成员。这里只有一个 `map`，而复制 `map` 会把其中的条目一并复制。两个背包在复制完成时内容相同，以后的修改互不影响。

如果在声明 `other` 之前先给 `bag` 放入两瓶药水，两幅图的起点就都变了。沿着上图的箭头走，最后只能找到一个数量，值为 3。下图有两个数量，`bag` 中仍为 2，`other` 中为 3。用一个非空背包做这个实验，可以排除“定义 `other` 时总是新建空背包”这种解释。

函数调用时也会遇到同样的选择。下面两个函数都放在 `dungeon` 命名空间里，和 `Inventory` 使用同一份头文件。假设函数调用前背包里有两瓶药水。

```cpp
void pack(Inventory bag) {
    bag.addItem("Potion");
}

void refill(Inventory& bag) {
    bag.addItem("Potion");
}
```

`pack` 的形参是一个独立对象，进入函数时有两瓶，返回之前有三瓶，随即被销毁。调用者仍有两瓶。`refill` 的形参指的就是调用者的背包，返回后调用者有三瓶。两个函数的调用形式分别是 `pack(bag)` 和 `refill(bag)`。在 C++ 中，单看调用处往往不能判断原对象有没有可能改变，需要读函数声明。

再读一遍上面那两个声明。两处 `const std::string& name` 都表示可以借用调用者的字符串，不能通过这个参数改它。`countOf` 右括号外面还有一个 `const`，它约束的是点号前面的背包。

现在你可以解释一条很常见的编译错误了。要是在 `countOf` 里写 `items_[name]`，编译器会抱怨你对一个只读的 `map` 调用了可能修改它的方法。哪怕你确信这次查询的东西一定存在，方括号仍然有插入的能力。刚才试过的 `find` 就没有这个问题。

### 从声明走到定义

在 [Inventory.cpp](../lab1-cpp-oop/src/Inventory.cpp) 里找到对应的函数头。

```cpp
void Inventory::addItem(const std::string& name, int count)
```

这里多了 `Inventory::`，说明正在定义哪个类的成员函数。头文件里的 `= 1` 则没有再写。编译器在调用处见过声明，就知道 `other.addItem("Potion")` 省略的数量是 1。

同样的 `::` 也用来指定命名空间。课程里的类都在 `namespace dungeon` 里，所以在外面要写 `dungeon::Inventory`。演示程序在 `main` 里写了 `using namespace dungeon;`，因此可以直接写 `Inventory`。标准库的名字都带着 `std::`。

`#include "Inventory.hpp"` 让编译器看到这些声明。头文件开头的 `#pragma once` 防止同一个头文件在一次编译中被重复展开。

### 按名称列出物品

假设调用者只想打印背包清单。我们可以把所有条目按顺序放进一个 `std::vector` 交给它。`vector` 像一个可以增长的数组，`push_back` 在末尾添加一项。清单的每项都要同时保存名称和数量，这对值的类型叫 `std::pair<std::string, int>`。

先看看调用者拿到清单后会怎么用。

```cpp
auto entries = bag.listItems();
for (const auto& [name, count] : entries) {
    std::cout << name << " x " << count << "\n";
}
```

这个循环依次访问 `entries` 里的每一项。C++17 的 `[name, count]` 给一对值的两部分各起了一个名字。`const auto&` 表示只读地引用当前这一项。

同样的循环也能遍历 `items_`。这里有个便利之处，默认的 `std::map` 按键的顺序遍历，先放进背包的 `Potion` 反倒排在 `Elixir` 后面。等你写 `listItems` 时，想想还要不要单独排一次序。

`listItems` 返回的是调用那一刻的清单。假设第一次取清单时有两瓶药，随后用掉一瓶，手里的旧清单仍应记着两瓶。再调用一次 `listItems`，新清单才会显示一瓶。可以把这两份清单都留到测试结束时再检查。这个区别和前面复制 `Inventory` 的例子相同，清单有自己的一份数据。

现在可以去写 [Lab 1 的背包部分](../lab1-cpp-oop/README.md)了。试着先在纸上走完这几步，再和[公开测试](../lab1-cpp-oop/tests/test_lab1_public.cpp)对照。

```text
先放入 1 把 Sword，再分两次放入 3 个和 2 个 Apple。
试着放入 0 个 Invalid。取出第一份清单。
用掉 Sword，接着再用一次 Sword。
查询 Sword 的数量，再用掉 1 个 Apple。取出第二份清单。
```

第一份清单里，后放进去的 Apple 排在前面。第二份应该只剩 4 个 Apple。如果最后的清单里还有一条 `Sword: 0`，可以按调用顺序查找原因。第一次使用后看一次清单，第二次使用后再看一次，查询后再看一次。第一次就有这条记录，说明用完时没删。后两次才出现，就去检查刚刚调用的那个方法有没有用方括号查库存。

## 决斗的参数类型

[演示程序](../lab1-cpp-oop/src/main.cpp)先让 Arthur 和 Grik 交手。假设我们只写这一场，决斗函数的开头也许会是这样。

```cpp
void duel(Warrior& a, Goblin& b);
```

现在把入场顺序反过来。哥布林先打，战士后打。你可以再写一个 `duel(Goblin& a, Warrior& b)`。C++ 允许同名函数接受不同类型的参数，这叫**重载**。

如果同一职业的角色也能交手，两种职业就有四种有序组合。加到三种职业，需要九个重载。即便只写一回合，几个版本也会很相似。把检查胜负的部分暂时略去，先看下面的两个函数。

```cpp
void hit(Warrior& a, Goblin& b) {
    b.takeDamage(a.computeDamage());
}

void hit(Goblin& a, Warrior& b) {
    b.takeDamage(a.computeDamage());
}
```

两个函数的函数体逐字相同。两种角色都能给出攻击伤害，也都能处理自己受到的伤害。只要把这两个操作列在一个共同的类型里，`hit` 就可以用这个类型声明参数。决斗还要检查角色是否存活，理由一样。

翻到 [Arena.hpp](../lab1-cpp-oop/include/Arena.hpp)。实际的决斗函数只声明了一次。

```cpp
static std::optional<std::string> duel(Entity& a, Entity& b);
```

先看参数。决斗只需要知道角色还活着没有、这次能打出多少伤害、挨打后怎样扣血。至于哥布林什么时候狂暴，战士穿了多厚的护甲，安排回合的人都用不着知道。

### 静态类型和运行时的对象

[Entity.hpp](../lab1-cpp-oop/include/Entity.hpp) 把这些共同的操作放在基类 `Entity` 里。`class Warrior : public Entity` 表示战士是一种 `Entity`，所以接收 `Entity&` 的函数也能接收战士。哥布林同理。

下面是个比决斗更小的函数。我们只想知道一个角色下一次攻击能打出多少伤害。

```cpp
int nextHit(const Entity& fighter) {
    return fighter.computeDamage();
}
```

假设你已经实现了两个职业的方法。我们试着让同一只哥布林先后调用两次 `nextHit`。

```cpp
Goblin grik("Grik", 45, 9);
std::cout << nextHit(grik) << "\n";
grik.takeDamage(23);
std::cout << nextHit(grik) << "\n";
```

第一次打印 9。挨打后它还剩 22 点血，低于 45 的一半，第二次就打印 18。把战士传进这个函数，即使战士也只剩 22 点血，攻击力也不会翻倍。

`nextHit` 的形参声明为 `const Entity&`。检查函数体时，编译器能看到的是 `Entity` 所声明的操作。再看两个类中对应的声明。

```cpp
// Entity 中的声明
virtual int computeDamage() const = 0;

// Goblin 中的声明
int computeDamage() const override;
```

编译器先拿 `Entity` 的声明检查“能不能这么调用”。`virtual` 让程序在运行时根据引用所指的实际对象决定“调用哪一个实现”。这样，同一个函数可以对不同类型的角色做同一件事。这就是**多态**。

把 `nextHit` 的函数体改成 `return fighter.armor();` 会怎样？哪怕你每次都传战士，这段代码也编译不过。`Entity` 的接口中没有 `armor()`。运行时选择实现的前提是调用本身在编译时就得合法。

`override` 能让编译器帮你检查有没有写错签名。比如漏掉末尾的 `const`，就没能重写基类的那个方法。`= 0` 表示纯虚函数，`Entity` 因此是抽象类。你可以声明引用 `Entity&`，却不能单独创建一个 `Entity` 对象。对可以实例化的基类，按值复制派生对象还会丢掉派生类特有的部分，这叫对象切片。

### 在派生类里调用基类的方法

`Entity` 里有一些方法已经写好了。看 [Entity.cpp](../lab1-cpp-oop/src/Entity.cpp) 中战士的构造函数。

```cpp
Warrior::Warrior(std::string name, int maxHp, int attack, int armor)
    : Entity(std::move(name), maxHp, attack), armor_(armor) {}
```

和最早的 `Bag` 一样，这里有一个初始化列表。先构造战士身上属于 `Entity` 的那一部分，再初始化护甲。角色共用的生命值就存放在基类里。`setHp` 用 `std::clamp` 把新的生命值限制在 0 和上限之间。它是 `protected` 的，派生类可以用，`main` 不能直接调用。

假如 Arthur 受到 9 点伤害，护甲抵消 4 点，还得扣 5 点。下面这句看上去很合理，却有个问题。假设它写在 `Warrior::takeDamage` 里面，`reduced` 是刚刚算出的剩余伤害。

```cpp
takeDamage(reduced);
```

这又会调用 `Warrior::takeDamage`。于是战士对剩下的 5 点伤害又算了一次护甲。按题目的最低伤害规则，算到 1 以后每次还是 1，函数就再也回不来了。

如果已经算完减免，只想借用基类的扣血逻辑，就要明确写出 `Entity::takeDamage`。这一次你知道要调用哪个版本。至于传进去的数值，可以用 `<algorithm>` 中的 `std::max` 处理最低伤害。别忘了，原本就是 0 的伤害还有另一条规则。

写 `describe()` 时也可以利用基类已经知道的信息。`role()` 给出职业，`name()` 给出名字，`hp()` 和 `maxHp()` 给出两个整数。把不同类型的值拼成字符串，可以用 `<sstream>` 里的 `std::ostringstream`。

```cpp
std::ostringstream out;
out << "HP: " << 55 << "/" << 60;
std::string text = out.str();  // "HP: 55/60"
```

### 第二回合

现在把这些操作放回 `duel`。演示程序中的 Arthur 有 60 点生命值，攻击力为 14，护甲为 4。Grik 有 45 点生命值，攻击力为 9。第一回合 Arthur 先攻，Grik 还剩 31 点，反击时没有狂暴。Arthur 受了 5 点伤害，还剩 55 点。

下面的图每一列表示一个时刻。同一行从左往右读，可以看到每次调用 `takeDamage` 改了谁的生命值。

![第二回合 Arthur 先攻击，Grik 的生命值降至 17，反击伤害翻倍](images/cpp-duel-round.svg)

如果在回合开始时就算好两个人的攻击力，右上角会得到 50。按题意，轮到 Grik 反击时，它只剩 `31 - 14 = 17` 点血，已经低于上限的一半。这时调用 `computeDamage` 得到 18，Arthur 实际上要掉 `18 - 4 = 14` 点血，还剩 41 点。两个角色各自的伤害函数都可能写对了，差别出在调用的先后次序。

还有一种错误直到第四回合才会出现。第三回合结束时，Arthur 还剩 27 点，Grik 还剩 3 点。第四回合的第一次攻击就足以结束决斗。若循环只在每回合开头检查是否存活，已经阵亡的 Grik 还会多打一次。只看胜者的名字，两种程序都会打印 Arthur。到下一场决斗开始时，Arthur 的生命值却不同。

因此，给 `duel` 写测试时，可以同时检查返回的名字和两个实参的生命值。先补全 [Entity.cpp](../lab1-cpp-oop/src/Entity.cpp)，用本讲末尾的命令分别运行 `Warrior` 和 `Goblin` 测试。等这两个类单独工作以后，再用上面的数值核对决斗。

## 竞技场里的对象

决斗的两个参数是引用，函数返回后角色仍然在原处，血量却已经变了。赢了的人还要接着打下一场。把角色一直保存到比赛结束，是竞技场的事。

```cpp
std::vector<std::unique_ptr<Entity>> fighters;
fighters.push_back(std::make_unique<Warrior>("Arthur", 60, 14, 4));

std::unique_ptr<Entity> goblin = std::make_unique<Goblin>("Grik", 45, 9);
fighters.push_back(std::move(goblin));
```

从内往外读这个类型。`std::unique_ptr<Entity>` 是一个独占所指对象的智能指针，外面的 `vector` 让我们能按入场顺序保存许多这样的指针。`std::make_unique` 负责创建对象。它和 `unique_ptr` 都在 `<memory>` 里。

试着把最后一行的 `std::move(goblin)` 改成 `goblin`。现在 `push_back` 想复制这个指针，编译器会拒绝。假如复制成功，容器和局部变量就都会认为自己负责销毁同一只哥布林。

`std::move` 在 `<utility>` 里。它允许接收方把资源从原对象移走。在上面的调用中，新指针接手了 Grik，原来的 `goblin` 变成空指针 `nullptr`。Grik 自己的血量、名字和所在的内存位置都没变。

![Grik 的所有权从局部变量转给容器中的智能指针](images/cpp-unique-ptr-move.svg)

`countAlive` 只需要访问现有角色。如果把遍历物品清单时的循环照搬过来，循环变量的声明会影响程序能否编译。下面两行分别尝试。

```cpp
for (auto e : fighters) { /* ... */ }
for (const auto& e : fighters) { /* ... */ }
```

第一种又试图复制指针了。第二种借用容器中的指针，可以用 `e->isAlive()` 检查角色。

回到 [Arena.cpp](../lab1-cpp-oop/src/Arena.cpp)，这里的容器叫 `entities_`。在 `battleRoyale` 中找到第一位存活者时，可以用 `Entity* first = e.get();` 暂时记下它。找齐两位后，再用 `*first` 把第一个角色传给 `duel`。这个普通指针不负责释放角色。角色销毁以后，就不能再通过它访问角色了。

当 `fighters` 被销毁，里面的智能指针也会被销毁，进而释放各自拥有的角色。`Entity` 的析构函数写成 `virtual ~Entity() = default;`，这样通过基类指针销毁角色时，派生类也能正确析构。这里的 `= default` 表示让编译器生成默认实现。

函数执行到右花括号时，局部对象会依次结束生命期。把资源的释放交给对象的析构函数，这种做法叫 RAII。即使函数从中间返回，局部的 `fighters` 也会执行同样的清理。实验里不用手写 `new` 和 `delete`。

### 返回值和没有胜者的情况

还剩 `duel` 声明的前半截。`static` 说明调用它并不需要某个具体的竞技场，所以公开测试可以直接写 `Arena::duel(a, b)`。它没有 `this` 指针，用到的两名角色都由参数传进来。

```cpp
std::optional<std::string> winner = Arena::duel(a, b);
```

假设有人给自己的战士起名叫 Draw。用字符串 `"Draw"` 表示平局的话，他每次赢了都会被误判成平局。

`<optional>` 里的 `std::optional<std::string>` 可以装一个名字，也可以什么都不装。打满 100 回合仍然平局，或者双方开场前都已阵亡时，决斗返回 `std::nullopt`。有值时 `winner.has_value()` 为真，这时才能用 `*winner` 取出名字。整场比赛的结果也用同一个类型表示。演示程序最后用 `champion.value_or("None")` 把没有冠军的情况显示成 `None`。

考虑两个攻击力都是 0 的战士。根据受伤规则，传入 0 时不会扣血，所以打完 100 回合，双方的生命值都没有改变。`duel` 可以在这里结束。若 `battleRoyale` 忽略这次返回的空值，回到容器的开头查找存活者，它会找到原来的两个人。下一场比赛仍将以同样的方式结束。

这也说明了为什么 [Arena.hpp](../lab1-cpp-oop/include/Arena.hpp) 中的两个函数都要能表示没有胜者。一次决斗结束时，如果有一人阵亡，下一次查找时存活者就少了一位。如果没有分出胜负，本题规定整场比赛在这里结束。靠限制一场决斗的回合数，无法单独保证整场比赛会结束。

## 单独运行战士的测试

在课程根目录运行下面三行。第三行只选名称里有 `Warrior` 的测试。第一次写时如果看见 `FAIL`，先读它报错的那条断言。

```bash
cmake -S . -B build/lab1 -DCOURSE_LAB=lab1
cmake --build build/lab1 --target lab1_public_tests
./build/lab1/lab1-cpp-oop/lab1_public_tests "Warrior"
```

这个测试的名字里写着护甲，第一条断言却在检查 `describe()` 的返回值。测试期望的生命值是 100，演示程序用的却是 60。打开[测试代码](../lab1-cpp-oop/tests/test_lab1_public.cpp)，你会发现它自己创建了另一位 Arthur，生命值为 100，护甲为 5。

修好一处以后重新编译，再看看下一条失败的断言。要运行整个实验的测试，用 `python3 scripts/run_tests.py --lab lab1`。完整规则见 [Lab 1 题面](../lab1-cpp-oop/README.md)。

## 怎样挑一组能看出错误的数据

假设你和同伴各写了一份 `duel`。一份在回合开始时就算好双方的伤害，另一份等先手攻击结束，再计算反击伤害。拿两个战士试，打多少次都看不出区别。战士的攻击力和剩余生命值无关。

把后手换成哥布林，让它恰好在第一轮挨打时进入狂暴。下面这两名角色就够了。

```cpp
Warrior a("A", 6, 6, 0);
Goblin b("B", 10, 3);
```

A 先打掉 B 的 6 点血。B 还剩 4 点，反击能打出 6 点伤害，正好让 A 阵亡。如果提前算好了反击伤害，A 只会掉 3 点血，下一轮就能击败 B。两份程序给出的胜者恰好相反。

再看整场比赛。按下表顺序放入三名战士，护甲都是 0。

| 出场顺序 | 生命值 | 攻击力 |
| --- | --- | --- |
| A | 10 | 5 |
| B | 10 | 6 |
| C | 10 | 4 |

第一场结束时 A 还剩多少血？第二场先出手的是谁？先在纸上算出冠军，再让程序跑一遍。按题意，A 带着 4 点血迎战 C，C 会在第一次反击时获胜。如果程序每次决斗前都重新创建满血角色，最后赢的就会是 A。

这两场比赛都在公开测试里。按上一节的步骤重新编译后，运行 `./build/lab1/lab1-cpp-oop/lab1_public_tests "Arena"`，就能看到竞技场各项测试的结果。
