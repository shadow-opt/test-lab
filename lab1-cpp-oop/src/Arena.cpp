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

std::string Arena::duel(Entity& a, Entity& b) {
    // TODO: Turn-based duel (max 100 rounds). Return winner's name or "Draw".
    (void)a;
    (void)b;
    return "Draw";
}

std::string Arena::battleRoyale() {
    // TODO: Repeatedly duel the first two alive entities until <= 1 remains.
    // If both fighters remain alive after a duel (a draw), stop immediately and return "None" to avoid an infinite loop.
    // Otherwise return the last survivor's name, or "None" if no entity survives.
    return "None";
}

}  // namespace dungeon
