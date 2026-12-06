#pragma once

#include "Entity.hpp"

#include <cstddef>
#include <memory>
#include <optional>
#include <string>
#include <vector>

namespace dungeon {

class Arena {
public:
    void addEntity(std::unique_ptr<Entity> entity);
    std::size_t size() const { return entities_.size(); }
    std::size_t countAlive() const;

    static std::optional<std::string> duel(Entity& a, Entity& b);
    std::optional<std::string> battleRoyale();

private:
    std::vector<std::unique_ptr<Entity>> entities_;
};

}  // namespace dungeon
