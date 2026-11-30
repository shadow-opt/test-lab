#pragma once

#include <filesystem>
#include <string>

namespace capers {

class Dog {
public:
    Dog(std::string name, std::string breed, int age);

    const std::string& name() const { return name_; }
    const std::string& breed() const { return breed_; }
    int age() const { return age_; }

    /// Format: "Woof! My name is <name> and I am a <breed>! I am <age> years old! Woof!"
    std::string toString() const;

    /// Increment age by 1 and print toString() + "Happy birthday! Woof! Woof!"
    void haveBirthday();

    /// Serialize this Dog to `<dogsDir>/<name>`
    void saveDog(const std::filesystem::path& dogsDir) const;

    /// Deserialize a Dog from `<dogsDir>/<name>`
    static Dog fromFile(const std::filesystem::path& dogsDir, const std::string& name);

private:
    std::string name_;
    std::string breed_;
    int age_;
};

}  // namespace capers
