#include "CapersRepository.hpp"
#include "Utils.hpp"

#include <iostream>
#include <string>

int main(int argc, char* argv[]) {
    if (argc < 2) {
        utils::exitWithMessage("Must have at least one argument.");
    }

    std::string cmd = argv[1];
    if (cmd == "story") {
        if (argc != 3) {
            utils::exitWithMessage("Incorrect operands.");
        }
        capers::CapersRepository::writeStory(argv[2]);
    } else if (cmd == "dog") {
        if (argc != 5) {
            utils::exitWithMessage("Incorrect operands.");
        }
        std::string ageStr = argv[4];
        int age = 0;
        try {
            std::size_t pos = 0;
            age = std::stoi(ageStr, &pos);
            if (pos != ageStr.size()) {
                utils::exitWithMessage("Incorrect operands.");
            }
        } catch (...) {
            utils::exitWithMessage("Incorrect operands.");
        }
        capers::CapersRepository::makeDog(argv[2], argv[3], age);
    } else if (cmd == "birthday") {
        if (argc != 3) {
            utils::exitWithMessage("Incorrect operands.");
        }
        capers::CapersRepository::celebrateBirthday(argv[2]);
    } else if (cmd == "hash") {
        if (argc != 3) {
            utils::exitWithMessage("Incorrect operands.");
        }
        capers::CapersRepository::hashFile(argv[2]);
    } else {
        utils::exitWithMessage("Unknown command.");
    }
    return 0;
}
