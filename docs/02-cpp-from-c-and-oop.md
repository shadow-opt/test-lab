# 02. 从 C 到 C++17

打开 [Lab 1 的演示程序](../lab1-cpp-oop/src/main.cpp)，从最后几行读起。

```cpp
Inventory bag;
bag.addItem("Potion", 2);
bag.addItem("Elixir", 1);
std::cout << "Inventory total items: " << bag.totalItems() << "\n";
```

即使没写过 C++，你大概也能猜到这几行在做什么。背包里放了两瓶药水，又放了一瓶灵药，最后应该打印 3。

现在打开 [Inventory.cpp](../lab1-cpp-oop/src/Inventory.cpp)。你会发现，程序根本没往背包里放东西。无论加多少次，`totalItems` 都返回 0。按 [Lab 1 题面](../lab1-cpp-oop/README.md)开头的三条命令运行演示程序，先看最后一行。读完这一讲的前半部分，再回来试着让它打印出 3。比赛的事可以稍后再管。

## 一个背包里只有药水

先把灵药拿走。如果游戏里只有药水，只需要一个整数就能记下背包里有几瓶。先用 C 写一版。

```c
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
}
```

最后一行为什么要传 `&a`？如果让 `add` 接收整个结构体，函数改的只是它手里的那份副本。传入 `&a`，函数就能沿着指针改动调用者的背包。最后 `a` 里有两瓶药水，`b` 仍然是空的。

下面把同一件事写成 C++。这个小例子和实验里的 `Inventory` 是两个不同的类，可以单独读。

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

最后两行是**断言**。如果括号里的条件不成立，开启断言的程序就会在这里报错并停下来。为什么要检查两次？假如不小心把数量存在一个全局变量里，第一条断言照样能通过，第二条却过不了。

比较一下 `add(&a, 2)` 和 `a.add(2)`。原来放在括号里的 `a` 跑到点号前面去了。调用 `a.add(2)` 时，`add` 里有一个名叫 `this` 的指针，指向 `a`。所以这一行

```cpp
potions_ += n;
```

写全了就是 `this->potions_ += n;`。换成 `b.add(2)`，同一段代码改的就是 `b`。像 `add` 这样属于某个类的函数叫**成员函数**，`potions_` 则是每个背包各自拥有的**成员变量**。末尾的下划线是这份代码给成员变量起名的习惯。

### 初始的 0 从哪儿来

在上面的 C 代码里，我们写了两次 `{0}`。现在只要写 `Bag a;`，就会调用这个和类同名的函数。

```cpp
Bag() : potions_(0) {}
```

这是**构造函数**。冒号之后是成员初始化列表。进入空的函数体 `{}` 之前，`potions_` 就已经初始化为 0 了。

试着改成 `Bag() {}`，程序很可能仍能编译。但这次局部变量 `a` 里的 `int` 没有得到初值，不能指望第一次调用 `add` 时它恰好是 0。

### 背包里能有负三瓶药水吗

我们希望背包里的药水数量永远不小于零。下面两行里，一行会被编译器拒绝，另一行却能把新背包里的药水变成负数。先猜一下是哪一行。

```cpp
a.potions_ = -3;
a.add(-3);
```

第一行通不过。`potions_` 写在 `private:` 下面，`main` 不能直接给它赋值。第二行调用的是 `public:` 下的方法，当然能通过。问题在我们自己写的 `add` 里，它连负数也照收。

把 `add` 改成只接受正数以后，再考虑刚才那两行。现在外面的代码要改药水数量，得经过我们检查过的入口。以后加一个喝药水的方法，也要保证喝完之后数量还合法。

像“数量总是非负的”这样，在对象建好以后、每次公开操作结束时都应当成立的条件，叫作**不变量**。在 Lab 1 里，我们还会把这个条件再收紧一点。

## 把灵药放回来

如果给 `Bag` 再加一个 `int elixirs_;`，倒也能解决眼下的问题。可是下次加苹果怎么办？游戏里每多一种物品，都要重新改一遍背包类吗？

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

### 查一次库存，背包里多了一种东西

下面这段代码可以放在一个普通的 `main` 函数里试。需要的头文件是 `<map>`、`<string>` 和 `<iostream>`。

```cpp
std::map<std::string, int> stock;
stock["Potion"] += 2;
std::cout << stock.size() << "\n";
std::cout << stock["Elixir"] << "\n";
std::cout << stock.size() << "\n";
```

它依次打印 `1`、`0`、`2`。最后的 2 有点奇怪。我们只问了一下有没有灵药，怎么就多出了一种物品？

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

**试一试。** 把上段中的 `"Apple"` 改成 `"Elixir"`。先把提示文字也改成 `No elixirs`。如果你保留了前一段里打印 `stock["Elixir"]` 的那一行，会走进哪个分支？把那一行删掉再从头运行呢？

### 头文件里两个不同位置的 `const`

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

背包写好后，这里应该打印 1。试着去掉 `&`，改成 `Inventory other = bag;`。这一次 `other` 有自己的一份物品表，给它加药水，`bag` 依然空着。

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

### 把清单拿给别人看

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

现在可以去写 [Lab 1 的背包部分](../lab1-cpp-oop/README.md)了。试着先在纸上走完这几步，再和[公开测试](../lab1-cpp-oop/tests/test_lab1_public.cpp)对照。

```text
先放入 1 把 Sword，再分两次放入 3 个和 2 个 Apple。
试着放入 0 个 Invalid。取出第一份清单。
用掉 Sword，接着再用一次 Sword。
查询 Sword 的数量，再用掉 1 个 Apple。取出第二份清单。
```

第一份清单里，后放进去的 Apple 排在前面。第二份应该只剩 4 个 Apple。如果最后的清单里还有一条 `Sword: 0`，先别急着改 `useItem`。第一次使用后看一次清单，第二次使用后再看一次，查询后再看一次。第一次就有这条记录，说明用完时没删。后两次才出现，就去检查刚刚调用的那个方法有没有用方括号查库存。

## 同一场决斗要写几遍

[演示程序](../lab1-cpp-oop/src/main.cpp)先让 Arthur 和 Grik 交手。假设我们只写这一场，决斗函数的开头也许会是这样。

```cpp
void duel(Warrior& a, Goblin& b);
```

现在把入场顺序反过来。哥布林先打，战士后打。你可以再写一个 `duel(Goblin& a, Warrior& b)`。C++ 允许同名函数接受不同类型的参数，这叫**重载**。

可是两只哥布林也能打，两个战士也能打。我们要写四个函数。以后如果再加一个职业，就得写九个。更麻烦的是，假如有一天发现平局应该在第 100 回合结束后判定，你打算去几处改这个数字？

翻到 [Arena.hpp](../lab1-cpp-oop/include/Arena.hpp)。实际的决斗函数只声明了一次。

```cpp
static std::optional<std::string> duel(Entity& a, Entity& b);
```

先看参数。决斗只需要知道角色还活着没有、这次能打出多少伤害、挨打后怎样扣血。至于哥布林什么时候狂暴，战士穿了多厚的护甲，安排回合的人都用不着知道。

### 谁来算伤害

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

再看 `nextHit` 的函数体。编译器只知道 `fighter` 的类型是 `const Entity&`，凭什么能调用 `Goblin` 的方法？

```cpp
// Entity 中的声明
virtual int computeDamage() const = 0;

// Goblin 中的声明
int computeDamage() const override;
```

编译器先拿 `Entity` 的声明检查“能不能这么调用”。`virtual` 让程序在运行时根据引用所指的实际对象决定“调用哪一个实现”。这样，同一个函数可以对不同类型的角色做同一件事。这就是**多态**。

把 `nextHit` 的函数体改成 `return fighter.armor();` 会怎样？哪怕你每次都传战士，这段代码也编译不过。`Entity` 的接口中没有 `armor()`。运行时选择实现的前提是调用本身在编译时就得合法。

`override` 能让编译器帮你检查有没有写错签名。比如漏掉末尾的 `const`，就没能重写基类的那个方法。`= 0` 表示纯虚函数，`Entity` 因此是抽象类。你可以声明引用 `Entity&`，却不能单独创建一个 `Entity` 对象。对可以实例化的基类，按值复制派生对象还会丢掉派生类特有的部分，这叫对象切片。

### 战士已经挡过一次了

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

**回到决斗。** Grik 还剩 31 点血，马上要挨 Arthur 的第二次攻击。Arthur 的攻击力是 14。假如你在回合开始时就把双方的攻击力都算好，再依次扣血，Arthur 这一回合会少掉几点血？

按回合开始时的血量算，Grik 能打出 9 点伤害，Arthur 扣掉护甲后损失 5 点血。可轮到 Grik 反击时，它只剩 `31 - 14 = 17` 点血，已经狂暴了。Arthur 实际上要掉 `18 - 4 = 14` 点血。即使两个角色单独测试都没问题，把 `computeDamage()` 提前一行也可能改变比赛结果。

现在先补全 [Entity.cpp](../lab1-cpp-oop/src/Entity.cpp)。用本讲末尾的命令检查战士，再把过滤词换成 `Goblin` 检查哥布林。两种角色能各自算对伤害以后，我们再来写竞技场。

## 比赛结束后，谁还在场上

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

现在考虑 `countAlive`。这个方法只想看看每位角色是否存活。下面两种循环，哪一种能编译？

```cpp
for (auto e : fighters) { /* ... */ }
for (const auto& e : fighters) { /* ... */ }
```

第一种又试图复制指针了。第二种借用容器中的指针，可以用 `e->isAlive()` 检查角色。

回到 [Arena.cpp](../lab1-cpp-oop/src/Arena.cpp)，这里的容器叫 `entities_`。在 `battleRoyale` 中找到第一位存活者时，可以用 `Entity* first = e.get();` 暂时记下它。找齐两位后，再用 `*first` 把第一个角色传给 `duel`。这个普通指针不负责释放角色。角色销毁以后，就不能再通过它访问角色了。

当 `fighters` 被销毁，里面的智能指针也会被销毁，进而释放各自拥有的角色。`Entity` 的析构函数写成 `virtual ~Entity() = default;`，这样通过基类指针销毁角色时，派生类也能正确析构。这里的 `= default` 表示让编译器生成默认实现。

把资源交给一个对象，在它析构时自动清理，这种做法叫 RAII。即使函数从中间返回，局部的 `fighters` 也会执行同样的清理。实验里不用手写 `new` 和 `delete`。

### 如果没人赢呢

还剩 `duel` 声明的前半截。`static` 说明调用它并不需要某个具体的竞技场，所以公开测试可以直接写 `Arena::duel(a, b)`。它没有 `this` 指针，用到的两名角色都由参数传进来。

```cpp
std::optional<std::string> winner = Arena::duel(a, b);
```

假设有人给自己的战士起名叫 Draw。用字符串 `"Draw"` 表示平局的话，他每次赢了都会被误判成平局。

`<optional>` 里的 `std::optional<std::string>` 可以装一个名字，也可以什么都不装。打满 100 回合仍然平局，或者双方开场前都已阵亡时，决斗返回 `std::nullopt`。有值时 `winner.has_value()` 为真，这时才能用 `*winner` 取出名字。整场比赛的结果也用同一个类型表示。演示程序最后用 `champion.value_or("None")` 把没有冠军的情况显示成 `None`。

再读一遍 [Arena.hpp](../lab1-cpp-oop/include/Arena.hpp)。现在应该能看出，为什么 `addEntity` 要接收智能指针，`duel` 却接收两个引用，以及为什么 `battleRoyale` 也有可能交不出一个名字。

## 单独运行战士的测试

在课程根目录运行下面三行。第三行只选名称里有 `Warrior` 的测试。第一次写时如果看见 `FAIL`，先读它报错的那条断言。

```bash
cmake -S . -B build/lab1 -DCOURSE_LAB=lab1
cmake --build build/lab1 --target lab1_public_tests
./build/lab1/lab1-cpp-oop/lab1_public_tests "Warrior"
```

这个测试的名字里写着护甲，第一条断言却在检查 `describe()` 的返回值。如果你看到预期的生命值是 100，别急着把演示程序里的 60 改掉。打开[测试代码](../lab1-cpp-oop/tests/test_lab1_public.cpp)，你会发现它自己创建了另一位 Arthur，生命值为 100，护甲为 5。

修好一处以后重新编译，再看看下一条失败的断言。要运行整个实验的测试，用 `python3 scripts/run_tests.py --lab lab1`。完整规则见 [Lab 1 题面](../lab1-cpp-oop/README.md)。
