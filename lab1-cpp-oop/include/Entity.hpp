#pragma once

#include <string>

namespace dungeon {

class Entity {
public:
    Entity(std::string name, int maxHp, int attack);
    virtual ~Entity() = default;

    const std::string& name() const { return name_; }
    int hp() const { return hp_; }
    int maxHp() const { return maxHp_; }
    int attack() const { return attack_; }
    bool isAlive() const { return hp_ > 0; }

    virtual void takeDamage(int dmg);
    void heal(int amount);

    virtual int computeDamage() const = 0;
    virtual std::string role() const = 0;
    std::string describe() const;

protected:
    void setHp(int newHp);

private:
    std::string name_;
    int hp_;
    int maxHp_;
    int attack_;
};

class Warrior : public Entity {
public:
    Warrior(std::string name, int maxHp, int attack, int armor);

    int armor() const { return armor_; }
    void takeDamage(int dmg) override;
    int computeDamage() const override;
    std::string role() const override;

private:
    int armor_;
};

class Goblin : public Entity {
public:
    Goblin(std::string name, int maxHp, int attack);

    int computeDamage() const override;
    std::string role() const override;
};

}  // namespace dungeon
