# Lab 1 · Mini Text Dungeon

打开 [src/main.cpp](src/main.cpp)。战士 Arthur 和两只哥布林 Grik、Brik 依次进入竞技场。Arthur 先和 Grik 决斗，胜者再和 Brik 交手。胜者保留上一场结束时的生命值。

在课程根目录运行下面三条命令。每次想看修改后的结果，都可以重新运行这三条。

```bash
cmake -S . -B build/lab1 -DCOURSE_LAB=lab1
cmake --build build/lab1 --target dungeon_demo
./build/lab1/lab1-cpp-oop/dungeon_demo
```

初始程序可以编译。运行结果如下。

```text
=== Mini Text Dungeon Arena ===
Starting fighters: 0
Champion: None
Inventory total items: 0
```

`main` 已经创建了三个角色，不过 `Arena::addEntity` 还没有把他们放入竞技场，因此参赛人数为 0。最后一行的 0 来自另一个类 `Inventory`。背包里的物品不参与比赛，可以先独立完成这一部分。写好背包后再运行一次，最后一行应该变为 `Inventory total items: 3`，上面的比赛结果暂时不变。

请补全 `src/` 中的 `TODO`。[第 02 讲](../docs/02-cpp-from-c-and-oop.md)介绍了会用到的 C++17 语法。类的接口都在 [include/](include/) 中，无需修改。建议按下面的顺序实现这三个文件。

## 1. 背包 · [Inventory.cpp](src/Inventory.cpp)

背包里有两瓶 `Potion` 和一瓶 `Elixir`。此时共有三件物品，按名称排列的清单却只有两项，`Elixir` 排在前面。用掉两瓶 `Potion` 后，清单上就只剩 `Elixir` 了。

请用 `std::map<std::string, int>` 保存名称和数量。各方法的参数和返回类型见 [Inventory.hpp](include/Inventory.hpp)。

| 方法 | 行为 |
| --- | --- |
| `addItem(name, count)` | 累加数量，省略 `count` 时加 1。名称为空或 `count <= 0` 时什么也不做 |
| `useItem(name)` | 有库存时减 1，减到 0 就删除该条目，返回 `true`。没有库存时返回 `false` |
| `countOf(name) const` | 返回该物品的数量，查不到时返回 `0` |
| `totalItems() const` | 返回所有物品的总件数 |
| `listItems() const` | 返回 `std::vector<std::pair<std::string, int>>`，每项是名称和数量，按名称字典序升序排列 |

## 2. 角色 · [Entity.cpp](src/Entity.cpp)

[Entity.hpp](include/Entity.hpp) 里定义了抽象基类 `Entity` 和两个派生类。构造函数和 `role()` 已经写好。先处理所有角色共有的行为，再处理护甲和狂暴。

### 所有角色

- `takeDamage(dmg)` 只在 `dmg > 0` 时扣除相应的生命值，最低为 0。
- `heal(amount)` 只治疗仍然存活的角色，且 `amount` 必须为正。生命值不能超过 `maxHp()`。阵亡的角色不能靠治疗复活。
- `describe() const` 返回 `"<role> <name> (HP: <hp>/<maxHp>)"`。例如，刚入场的 Arthur 应当显示为 `Warrior Arthur (HP: 60/60)`。

已有的 `setHp(int newHp)` 会把生命值限制在 `0` 到 `maxHp_` 之间。

### 战士 Warrior

`role()` 返回 `"Warrior"`，`computeDamage()` 返回基础攻击力 `attack()`。

战士受伤时先看传入的伤害。`dmg <= 0` 时不扣血。正伤害经过护甲减免后，实际扣血量为 `std::max(1, dmg - armor_)`。例如护甲为 4 的 Arthur 受到 3 点伤害，仍要扣 1 点血。

如果战士受到了两次伤害，第一次为 0，第二次为 1，那么这两次合计应当只扣 1 点血。这个例子可以检查最低伤害规则的适用范围。

### 哥布林 Goblin

`role()` 返回 `"Goblin"`。生命值**严格低于一半**时，`computeDamage()` 返回 `attack() * 2`，否则返回 `attack()`。可以用 `hp() * 2 < maxHp()` 判断。

试算一下 Grik 的情况。它的生命值上限是 45，攻击力是 9。还剩 23 点血时它打出 9 点伤害，剩 22 点时就能打出 18 点。若先做整数除法 `45 / 2`，会漏掉哪一种情况？

## 3. 竞技场 · [Arena.cpp](src/Arena.cpp)

[Arena.hpp](include/Arena.hpp) 用 `std::vector<std::unique_ptr<Entity>>` 保存参战者。请用智能指针管理角色，不要手写 `new` 和 `delete`。

- `addEntity(entity)` 收到空指针就忽略，否则用 `std::move` 把角色移入 `entities_`。
- `countAlive() const` 只数还活着的角色。阵亡者即使仍在容器里，也不计入这个数。

### 一场决斗 · `Arena::duel(Entity& a, Entity& b)`

返回类型为 `std::optional<std::string>`。有胜者就返回其 `name()`，没有胜者就返回 `std::nullopt`。

1. 开打前先检查双方。只有一方存活时直接返回其名字，双方都已阵亡时返回 `std::nullopt`。
2. 每回合由 `a` 先攻。用 `a.computeDamage()` 算出攻击伤害，交给 `b` 的 `takeDamage` 处理。若 `b` 阵亡，决斗立即结束。
3. 如果 `b` 还活着，就按**受击后的生命值**用 `b.computeDamage()` 计算反击伤害，交给 `a` 的 `takeDamage` 处理。若 `a` 阵亡，决斗立即结束。
4. 最多打 100 回合。第 100 回合结束后双方仍存活，就算平局。

第一回合，Arthur 把 Grik 的血量从 45 打到 31。Grik 反击时打出 9 点伤害，Arthur 的护甲抵消 4 点，血量从 60 降到 55。

第二回合，Grik 受击后只剩 17 点血，已经进入狂暴。它这次反击打出 18 点伤害，Arthur 实际扣掉 14 点血，还剩 41 点。

### 整场比赛 · `battleRoyale()`

按 `entities_` 的存放顺序找到前两位存活者，依次作为 `a`、`b` 交给 `duel`。决斗结束后保留各自剩余的生命值，从容器开头重新找前两位存活者。

如果一场决斗打平，立即返回 `std::nullopt`。否则下一次还会选中同一对角色。场上只剩一人时返回其名字，无人存活时返回 `std::nullopt`。

## 4. 编译与自测

在课程根目录运行全部 Lab 1 公开测试。

```bash
python3 scripts/run_tests.py --lab lab1
```

刚写完背包时，也可以先只跑名称中带 `Inventory` 的测试。每次修改源码后都要重新编译。

```bash
cmake -S . -B build/lab1 -DCOURSE_LAB=lab1
cmake --build build/lab1 --target lab1_public_tests
./build/lab1/lab1-cpp-oop/lab1_public_tests "Inventory"
```

最后用本页开头的三条命令再跑一次比赛。按照上面的规则，Arthur 应该能活到最后。程序的完整输出应该是

```text
=== Mini Text Dungeon Arena ===
Starting fighters: 3
Champion: Arthur
Inventory total items: 3
```

按[交卷指南](../docs/05-submit.md)保存并推送这一阶段的实现。接下来读[第 03 讲](../docs/03-cmake-filesystem-persistence.md)，准备写 Gitlet。
