#include "Inventory.hpp"

namespace dungeon {

void Inventory::addItem(const std::string& name, int count) {
    // TODO: Ignore empty name or count <= 0; otherwise add count to items_[name].
    (void)name;
    (void)count;
}

bool Inventory::useItem(const std::string& name) {
    // TODO: Decrement item count if present; erase key when count reaches 0.
    (void)name;
    return false;
}

int Inventory::countOf(const std::string& name) const {
    // TODO: Return count of item or 0 if not present.
    (void)name;
    return 0;
}

int Inventory::totalItems() const {
    // TODO: Return sum of all item counts.
    return 0;
}

std::vector<std::pair<std::string, int>> Inventory::listItems() const {
    // TODO: Return items sorted lexicographically by name.
    return {};
}

}  // namespace dungeon
