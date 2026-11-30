#include "CapersRepository.hpp"
#include "Dog.hpp"
#include "Utils.hpp"

#include <filesystem>
#include <iostream>

namespace capers {

namespace fs = std::filesystem;

fs::path CapersRepository::capersDir() {
    return fs::current_path() / ".capers";
}

fs::path CapersRepository::dogsDir() {
    return capersDir() / "dogs";
}

fs::path CapersRepository::storyFile() {
    return capersDir() / "story";
}

void CapersRepository::setupPersistence() {
    // TODO: Ensure .capers/ and .capers/dogs/ directories exist.
}

void CapersRepository::writeStory(const std::string& text) {
    // TODO: Append text + "\n" to .capers/story and print the entire story.
    (void)text;
}

void CapersRepository::makeDog(const std::string& name, const std::string& breed, int age) {
    // TODO: Create Dog, save it to dogsDir(), and print dog.toString().
    (void)name;
    (void)breed;
    (void)age;
}

void CapersRepository::celebrateBirthday(const std::string& name) {
    // TODO: Load Dog from file (if missing, print "Dog <name> does not exist." and exit),
    // call haveBirthday(), and save it back to disk.
    (void)name;
}

void CapersRepository::hashFile(const std::string& filepath) {
    // TODO: If filepath does not exist or is not a regular file, print "File does not exist." and exit.
    // Otherwise read in binary mode and print utils::sha1(content).
    (void)filepath;
}

}  // namespace capers
