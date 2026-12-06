#include "Arena.hpp"

namespace dungeon {

void Arena::addEntity(std::unique_ptr<Entity> entity) {
    // TODO: If entity is non-null, move it into entities_.
    (void)entity;
}

std::size_t Arena::countAlive() const {
    // TODO: Count how many entities are currently alive.
    return 0;
}

std::optional<std::string> Arena::duel(Entity& a, Entity& b) {
    // TODO: Turn-based duel (max 100 rounds). Return winner's name, or std::nullopt on a draw.
    (void)a;
    (void)b;
    return std::nullopt;
}

std::optional<std::string> Arena::battleRoyale() {
    // TODO: Repeatedly duel the first two alive entities until <= 1 remains.
    // If a duel ends in a draw (duel returns std::nullopt), stop immediately and return std::nullopt.
    // Otherwise return the last survivor's name, or std::nullopt if no entity survives.
    return std::nullopt;
}

}  // namespace dungeon
