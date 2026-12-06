#include "Repository.hpp"

#include <exception>
#include <iostream>
#include <string>

int main(int argc, char* argv[]) {
    if (argc < 2) {
        std::cerr << "Please enter a command.\n";
        return 1;
    }

    std::string cmd = argv[1];
    using gitlet::Repository;

    try {
        if (cmd == "init") {
            if (argc != 2) {
                std::cerr << "Incorrect operands.\n";
                return 1;
            }
            Repository::init();
        } else if (cmd == "add") {
            if (argc != 3) {
                std::cerr << "Incorrect operands.\n";
                return 1;
            }
            Repository::add(argv[2]);
        } else if (cmd == "commit") {
            if (argc != 3) {
                std::cerr << "Incorrect operands.\n";
                return 1;
            }
            Repository::commit(argv[2]);
        } else if (cmd == "rm") {
            if (argc != 3) {
                std::cerr << "Incorrect operands.\n";
                return 1;
            }
            Repository::rm(argv[2]);
        } else if (cmd == "log") {
            if (argc != 2) {
                std::cerr << "Incorrect operands.\n";
                return 1;
            }
            Repository::log();
        } else if (cmd == "status") {
            if (argc != 2) {
                std::cerr << "Incorrect operands.\n";
                return 1;
            }
            Repository::status();
        } else if (cmd == "checkout") {
            if (argc == 4 && std::string(argv[2]) == "--") {
                Repository::checkoutFile(argv[3]);
            } else if (argc == 5 && std::string(argv[3]) == "--") {
                Repository::checkoutCommitFile(argv[2], argv[4]);
            } else if (argc == 3) {
                Repository::checkoutBranch(argv[2]);
            } else {
                std::cerr << "Incorrect operands.\n";
                return 1;
            }
        } else if (cmd == "branch") {
            if (argc != 3) {
                std::cerr << "Incorrect operands.\n";
                return 1;
            }
            Repository::branch(argv[2]);
        } else if (cmd == "reset") {
            if (argc != 3) {
                std::cerr << "Incorrect operands.\n";
                return 1;
            }
            Repository::reset(argv[2]);
        } else if (cmd == "merge") {
            if (argc != 3) {
                std::cerr << "Incorrect operands.\n";
                return 1;
            }
            Repository::merge(argv[2]);
        } else {
            std::cerr << "No command with that name exists.\n";
            return 1;
        }
    } catch (const std::exception& e) {
        std::cerr << e.what() << "\n";
        return 1;
    }

    return 0;
}
