#include "Arena.hpp"
#include "Entity.hpp"
#include "Inventory.hpp"

#include <iostream>
#include <memory>
#include <optional>
#include <string>

int main() {
    using namespace dungeon;

    Arena arena;
    arena.addEntity(std::make_unique<Warrior>("Arthur", 60, 14, 4));
    arena.addEntity(std::make_unique<Goblin>("Grik", 45, 9));
    arena.addEntity(std::make_unique<Goblin>("Brik", 30, 8));

    std::cout << "=== Mini Text Dungeon Arena ===\n";
    std::cout << "Starting fighters: " << arena.size() << "\n";
    std::optional<std::string> champion = arena.battleRoyale();
    std::cout << "Champion: " << champion.value_or("None") << "\n";

    Inventory bag;
    bag.addItem("Potion", 2);
    bag.addItem("Elixir", 1);
    std::cout << "Inventory total items: " << bag.totalItems() << "\n";
    return 0;
}
