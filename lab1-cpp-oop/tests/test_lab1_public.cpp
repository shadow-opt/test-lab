#define MINITEST_IMPLEMENT_MAIN
#include "minitest.hpp"

#include "Arena.hpp"
#include "Entity.hpp"
#include "Inventory.hpp"

#include <memory>

using namespace dungeon;

TEST_CASE("Warrior armor reduces damage with minimum of 1") {
    Warrior w("Arthur", 100, 15, 5);
    CHECK_EQ(w.describe(), std::string("Warrior Arthur (HP: 100/100)"));
    w.takeDamage(12);  // 12 - 5 = 7
    CHECK_EQ(w.hp(), 93);
    w.takeDamage(3);   // max(1, 3 - 5) = 1
    CHECK_EQ(w.hp(), 92);
    w.takeDamage(0);   // 0 damage ignored
    CHECK_EQ(w.hp(), 92);
    w.heal(50);
    CHECK_EQ(w.hp(), 100);
}

TEST_CASE("Goblin enrages below half HP") {
    Goblin g("Grik", 40, 10);
    CHECK_EQ(g.computeDamage(), 10);
    g.takeDamage(20);  // hp == 20, not strictly < 20
    CHECK_EQ(g.computeDamage(), 10);
    g.takeDamage(1);   // hp == 19 < 20 -> enraged!
    CHECK_EQ(g.computeDamage(), 20);
}

TEST_CASE("Inventory add, use, count, and sorted listing") {
    Inventory inv;
    inv.addItem("Sword", 1);
    inv.addItem("Apple", 3);
    inv.addItem("Apple", 2);
    inv.addItem("Invalid", 0);
    CHECK_EQ(inv.countOf("Apple"), 5);
    CHECK_EQ(inv.countOf("Sword"), 1);
    CHECK_EQ(inv.totalItems(), 6);

    auto sorted = inv.listItems();
    REQUIRE_EQ(sorted.size(), static_cast<std::size_t>(2));
    CHECK_EQ(sorted[0].first, std::string("Apple"));
    CHECK_EQ(sorted[1].first, std::string("Sword"));

    CHECK(inv.useItem("Sword"));
    CHECK(!inv.useItem("Sword"));
    CHECK_EQ(inv.countOf("Sword"), 0);
    CHECK(inv.useItem("Apple"));
    CHECK_EQ(inv.countOf("Apple"), 4);
    CHECK_EQ(inv.totalItems(), 4);

    auto items = inv.listItems();
    REQUIRE_EQ(items.size(), static_cast<std::size_t>(1));
    CHECK_EQ(items[0].first, std::string("Apple"));
    CHECK_EQ(items[0].second, 4);
}

TEST_CASE("Arena duel computes the counterattack after the first hit") {
    Warrior a("A", 6, 6, 0);
    Goblin b("B", 10, 3);
    const auto winner = Arena::duel(a, b);
    REQUIRE(winner.has_value());
    CHECK_EQ(*winner, std::string("B"));
    CHECK_EQ(a.hp(), 0);
    CHECK_EQ(b.hp(), 4);
}

TEST_CASE("Arena battleRoyale carries the winner's remaining HP into the next duel") {
    Arena arena;
    arena.addEntity(std::make_unique<Warrior>("A", 10, 5, 0));
    arena.addEntity(std::make_unique<Warrior>("B", 10, 6, 0));
    arena.addEntity(std::make_unique<Warrior>("C", 10, 4, 0));
    // A wins with 4 HP. C's first counterattack ends the second duel.
    const auto winner = arena.battleRoyale();
    REQUIRE(winner.has_value());
    CHECK_EQ(*winner, std::string("C"));
}

TEST_CASE("Arena duel and battleRoyale with polymorphism and std::optional") {
    Warrior tankA("WallA", 100, 0, 5);
    Warrior tankB("WallB", 100, 0, 5);
    auto drawRes = Arena::duel(tankA, tankB);
    CHECK(!drawRes.has_value());

    Arena arena;
    arena.addEntity(std::make_unique<Warrior>("Arthur", 80, 15, 4));
    arena.addEntity(std::make_unique<Goblin>("Grik", 35, 8));
    arena.addEntity(std::make_unique<Goblin>("Brik", 30, 8));
    CHECK_EQ(arena.countAlive(), static_cast<std::size_t>(3));

    auto champ = arena.battleRoyale();
    REQUIRE(champ.has_value());
    CHECK_EQ(*champ, std::string("Arthur"));
    CHECK_EQ(arena.countAlive(), static_cast<std::size_t>(1));
}
