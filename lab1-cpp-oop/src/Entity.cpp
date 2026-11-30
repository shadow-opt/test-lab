#include "Entity.hpp"

#include <algorithm>
#include <sstream>
#include <utility>

namespace dungeon {

Entity::Entity(std::string name, int maxHp, int attack)
    : name_(std::move(name)), hp_(maxHp), maxHp_(maxHp), attack_(attack) {}

void Entity::setHp(int newHp) {
    hp_ = std::clamp(newHp, 0, maxHp_);
}

void Entity::takeDamage(int dmg) {
    // TODO: If dmg > 0, reduce hp by dmg without dropping below 0 (hint: call setHp(hp_ - dmg)).
    (void)dmg;
}

void Entity::heal(int amount) {
    // TODO: If isAlive() and amount > 0, increase hp without exceeding maxHp_ (hint: call setHp(hp_ + amount)).
    (void)amount;
}

std::string Entity::describe() const {
    // TODO: Return "<role> <name> (HP: <hp>/<maxHp>)"
    return "";
}

Warrior::Warrior(std::string name, int maxHp, int attack, int armor)
    : Entity(std::move(name), maxHp, attack), armor_(armor) {}

void Warrior::takeDamage(int dmg) {
    // TODO: If dmg > 0, apply std::max(1, dmg - armor_) damage via Entity::takeDamage(...).
    (void)dmg;
}

int Warrior::computeDamage() const {
    // TODO: Return base attack.
    return 0;
}

std::string Warrior::role() const {
    return "Warrior";
}

Mage::Mage(std::string name, int maxHp, int attack, int mana, int spellPower)
    : Entity(std::move(name), maxHp, attack), mana_(mana), spellPower_(spellPower) {}

bool Mage::castSpell(Entity& target) {
    // TODO: If mana_ >= 10, spend 10 mana, deal (attack() + spellPower_) damage to target, return true.
    (void)target;
    return false;
}

int Mage::computeDamage() const {
    // TODO: Return base attack.
    return 0;
}

std::string Mage::role() const {
    return "Mage";
}

Goblin::Goblin(std::string name, int maxHp, int attack)
    : Entity(std::move(name), maxHp, attack) {}

int Goblin::computeDamage() const {
    // TODO: If hp() * 2 < maxHp(), return attack() * 2; otherwise return attack().
    return 0;
}

std::string Goblin::role() const {
    return "Goblin";
}

}  // namespace dungeon
