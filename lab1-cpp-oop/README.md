# Lab 1: C++17 核心与面向对象（Mini Text Dungeon）

- 预计耗时：1 到 2 天
- 前置阅读：[02. 从 C 到现代 C++17 与面向对象](../docs/02-cpp-from-c-and-oop.md)
- 核心练习内容：类封装、构造函数初始化列表、STL 容器、`const` 正确性、虚函数多态、`std::unique_ptr` 与 `std::move`（请不要使用裸 `new` 和 `delete`）。

---

## 1. 骨架文件导览与建议推进顺序

`lab1-cpp-oop/` 目录结构如下：
- `include/`：类声明头文件（`Inventory.hpp`、`Entity.hpp`、`Arena.hpp`），已提供完整接口，无需修改。
- `src/Inventory.cpp`：背包类实现（`std::map`、`std::vector`）。
- `src/Entity.cpp`：基类 `Entity` 与三个派生类 `Warrior`、`Mage`、`Goblin` 的实现。
- `src/Arena.cpp`：竞技场实现，用 `std::vector<std::unique_ptr<Entity>>` 管理角色所有权并调度决斗。
- `src/main.cpp`：演示程序 `dungeon_demo` 的入口，可直接用来直观查看大乱斗效果。

为了降低上手难度，建议按从简单到复杂的顺序补全 `src/` 中的 `TODO`：
1. 先实现 `src/Inventory.cpp`（只需用到 `std::map` 和 `std::vector`）。
2. 再实现 `src/Entity.cpp`（练习基类/派生类、成员初始化列表与虚函数重写）。
3. 最后实现 `src/Arena.cpp`（练习 `std::unique_ptr` 所有权转移与多态调用）。

---

## 2. 接口规格说明

所有类声明位于 `include/` 目录下，请补全 `src/` 中对应的 `TODO`。

### 2.1 `Inventory`（`src/Inventory.cpp`）

使用 `std::map<std::string, int>` 维护物品名称与数量：
- `addItem(const std::string& name, int count = 1)`：若 `name` 为空或 `count <= 0` 则忽略；否则累加对应物品数量。
- `useItem(const std::string& name)`：若物品存在且数量大于 0，将数量减 1 并返回 `true`（若减至 0，则从 `items_` 中删除该键）；否则返回 `false`。
- `countOf(const std::string& name) const`：返回指定物品数量，不存在则返回 `0`。
- `totalItems() const`：返回所有物品的总件数。
- `listItems() const`：返回按物品名称字典序升序排列的 `std::vector<std::pair<std::string, int>>`。

### 2.2 `Entity` 及派生类（`src/Entity.cpp`）

`src/Entity.cpp` 中已提供 `Entity::setHp(int newHp)` 保护函数（会自动将生命值限制在 `0` 到 `maxHp_` 之间），`takeDamage` 和 `heal` 可以直接调用它来更新血量。

- `Entity`（抽象基类）：
  - `takeDamage(int dmg)`：若 `dmg > 0`，生命值减少 `dmg`，下限为 `0`（可直接调用 `setHp(hp() - dmg)`）；若 `dmg <= 0` 则不扣血。
  - `heal(int amount)`：若角色当前存活（`isAlive()`）且 `amount > 0`，生命值增加 `amount`，上限为 `maxHp_`（可直接调用 `setHp(hp() + amount)`）。已阵亡角色不可被治疗。
  - `describe() const`：返回格式为 `"<role> <name> (HP: <hp>/<maxHp>)"`，例如 `"Warrior Arthur (HP: 100/100)"`。
- `Warrior`：
  - `role()` 返回 `"Warrior"`；`computeDamage()` 返回基础攻击力 `attack()`。
  - 重写 `takeDamage(int dmg)`：若 `dmg <= 0` 不扣血；否则受护甲 `armor_` 减免，实际扣血为 `std::max(1, dmg - armor_)`（任何正伤害至少扣除 1 点生命值）。复用基类扣血逻辑时请显式写成 `Entity::takeDamage(...)`；如果直接写 `takeDamage(...)`，会再次调用 `Warrior::takeDamage` 导致无限递归。
- `Mage`：
  - `role()` 返回 `"Mage"`；`computeDamage()` 返回 `attack()`。
  - `castSpell(Entity& target)`：若 `mana_ >= 10`，消耗 10 点法力，对 `target` 调用 `takeDamage(attack() + spellPower_)` 并返回 `true`；否则不消耗法力也不造成伤害，返回 `false`。
- `Goblin`：
  - `role()` 返回 `"Goblin"`。
  - `computeDamage()`：当生命值严格小于最大生命值的一半（即 `hp() * 2 < maxHp()`）时进入狂暴，返回 `attack() * 2`；否则返回 `attack()`。

### 2.3 `Arena`（`src/Arena.cpp`）

使用 `std::vector<std::unique_ptr<Entity>>` 管理参战者：
- `addEntity(std::unique_ptr<Entity> entity)`：若 `entity` 非空，使用 `std::move` 移入 `entities_`；若为 `nullptr` 则忽略。
- `countAlive() const`：统计当前存活的参战者数量。
- `Arena::duel(Entity& a, Entity& b)`：回合制单挑（最多进行 100 回合）：
  - 若开战前一方已阵亡而另一方存活，直接返回存活者的 `name()`；若双方均已阵亡，返回 `"Draw"`。
  - 每回合：`a` 先对 `b` 造成 `a.computeDamage()` 点伤害；若 `b` 仍存活，则 `b` 反击对 `a` 造成 `b.computeDamage()` 点伤害。
  - 任一方阵亡时立刻结束并返回胜者的 `name()`；若 100 回合结束后双方依然存活，返回 `"Draw"`。
- `battleRoyale()`：反复按 `entities_` 中的存放顺序选取前两位存活者调用 `duel`，直到场上存活人数不超过 1 人。
  - 如果一场决斗后双方依然存活（100 回合僵持平局），为避免反复选取同一对参战者导致死循环，应立即终止大乱斗并返回 `"None"`。注意请检查两位参战者的 `isAlive()` 状态（`a.isAlive() && b.isAlive()`），不要只比较 `duel` 返回字符串是否为 `"Draw"`，否则当某位参战者的名字恰好叫 `"Draw"` 且获胜时会误判。
  - 正常结束时，若恰有 1 位存活者，返回其 `name()`；若没有存活者，返回 `"None"`。

---

## 3. 编译与自测

在仓库根目录运行公开单元测试：

```bash
python3 scripts/run_tests.py --lab lab1
```

如果只想单独运行某一部分测试，可以在编译后向 `lab1_public_tests` 传入测试名过滤关键词（例如只测背包模块）：

```bash
./build/lab1-cpp-oop/lab1_public_tests "Inventory"
```

在 Windows MSVC 环境下，可执行文件位于 `build\lab1-cpp-oop\Debug\lab1_public_tests.exe`（或 `Release` 目录）。

也可以运行附带的演示程序查看运行效果（Windows MSVC 下对应 `build\lab1-cpp-oop\Debug\dungeon_demo.exe`）：

```bash
cmake --build build --target dungeon_demo
./build/lab1-cpp-oop/dungeon_demo
```

全部实现正确时，`dungeon_demo` 的预期输出为：

```text
=== Mini Text Dungeon Arena ===
Starting fighters: 3
Champion: Arthur
Inventory total items: 3
```
