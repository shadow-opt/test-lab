#pragma once

#include <filesystem>
#include <string>

namespace capers {

class CapersRepository {
public:
    static std::filesystem::path capersDir();
    static std::filesystem::path dogsDir();
    static std::filesystem::path storyFile();

    static void setupPersistence();
    static void writeStory(const std::string& text);
    static void makeDog(const std::string& name, const std::string& breed, int age);
    static void celebrateBirthday(const std::string& name);
    static void hashFile(const std::string& filepath);
};

}  // namespace capers
