#include "Dog.hpp"
#include "Utils.hpp"

#include <iostream>
#include <sstream>
#include <stdexcept>
#include <utility>

namespace capers {

Dog::Dog(std::string name, std::string breed, int age)
    : name_(std::move(name)), breed_(std::move(breed)), age_(age) {}

std::string Dog::toString() const {
    // TODO: Return "Woof! My name is <name> and I am a <breed>! I am <age> years old! Woof!"
    return "";
}

void Dog::haveBirthday() {
    // TODO: First increment age_ (++age_), then print toString() and "Happy birthday! Woof! Woof!".
}

void Dog::saveDog(const std::filesystem::path& dogsDir) const {
    // TODO: Serialize name_, breed_, age_ to (dogsDir / name_) using utils::writeContents
    (void)dogsDir;
}

Dog Dog::fromFile(const std::filesystem::path& dogsDir, const std::string& name) {
    // TODO: Read and deserialize Dog from (dogsDir / name) using utils::readContents
    (void)dogsDir;
    return Dog(name, "", 0);
}

}  // namespace capers
