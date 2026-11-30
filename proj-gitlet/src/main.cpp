#include "Repository.hpp"
#include "Utils.hpp"

#include <string>

int main(int argc, char* argv[]) {
    if (argc < 2) {
        utils::exitWithMessage("Please enter a command.");
    }

    std::string cmd = argv[1];
    using gitlet::Repository;

    if (cmd == "init") {
        if (argc != 2) {
            utils::exitWithMessage("Incorrect operands.");
        }
        Repository::init();
    } else if (cmd == "add") {
        if (argc != 3) {
            utils::exitWithMessage("Incorrect operands.");
        }
        Repository::add(argv[2]);
    } else if (cmd == "commit") {
        if (argc != 3) {
            utils::exitWithMessage("Incorrect operands.");
        }
        Repository::commit(argv[2]);
    } else if (cmd == "rm") {
        if (argc != 3) {
            utils::exitWithMessage("Incorrect operands.");
        }
        Repository::rm(argv[2]);
    } else if (cmd == "log") {
        if (argc != 2) {
            utils::exitWithMessage("Incorrect operands.");
        }
        Repository::log();
    } else if (cmd == "global-log") {
        if (argc != 2) {
            utils::exitWithMessage("Incorrect operands.");
        }
        Repository::globalLog();
    } else if (cmd == "find") {
        if (argc != 3) {
            utils::exitWithMessage("Incorrect operands.");
        }
        Repository::find(argv[2]);
    } else if (cmd == "status") {
        if (argc != 2) {
            utils::exitWithMessage("Incorrect operands.");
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
            utils::exitWithMessage("Incorrect operands.");
        }
    } else if (cmd == "branch") {
        if (argc != 3) {
            utils::exitWithMessage("Incorrect operands.");
        }
        Repository::branch(argv[2]);
    } else if (cmd == "rm-branch") {
        if (argc != 3) {
            utils::exitWithMessage("Incorrect operands.");
        }
        Repository::rmBranch(argv[2]);
    } else if (cmd == "reset") {
        if (argc != 3) {
            utils::exitWithMessage("Incorrect operands.");
        }
        Repository::reset(argv[2]);
    } else if (cmd == "merge") {
        if (argc != 3) {
            utils::exitWithMessage("Incorrect operands.");
        }
        Repository::merge(argv[2]);
    } else {
        utils::exitWithMessage("No command with that name exists.");
    }

    return 0;
}
