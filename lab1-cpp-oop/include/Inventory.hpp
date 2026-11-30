#pragma once

#include <map>
#include <string>
#include <utility>
#include <vector>

namespace dungeon {

class Inventory {
public:
    void addItem(const std::string& name, int count = 1);
    bool useItem(const std::string& name);
    int countOf(const std::string& name) const;
    int totalItems() const;
    std::vector<std::pair<std::string, int>> listItems() const;

private:
    std::map<std::string, int> items_;
};

}  // namespace dungeon
