#include "Repository.hpp"
#include "Utils.hpp"

namespace gitlet {

// Stage 0: init, log
void Repository::init() {
    utils::exitWithMessage("TODO: implement init");
}

void Repository::log() {
    utils::exitWithMessage("TODO: implement log");
}

// Stage 1
void Repository::add(const std::string& filename) {
    (void)filename;
    utils::exitWithMessage("TODO: implement add");
}

void Repository::commit(const std::string& message) {
    (void)message;
    utils::exitWithMessage("TODO: implement commit");
}

void Repository::rm(const std::string& filename) {
    (void)filename;
    utils::exitWithMessage("TODO: implement rm");
}

void Repository::globalLog() {
    utils::exitWithMessage("TODO: implement global-log");
}

void Repository::find(const std::string& message) {
    (void)message;
    utils::exitWithMessage("TODO: implement find");
}

void Repository::status() {
    utils::exitWithMessage("TODO: implement status");
}

// Stage 2
void Repository::checkoutFile(const std::string& filename) {
    (void)filename;
    utils::exitWithMessage("TODO: implement checkout -- <file>");
}

void Repository::checkoutCommitFile(const std::string& commitId, const std::string& filename) {
    (void)commitId;
    (void)filename;
    utils::exitWithMessage("TODO: implement checkout <id> -- <file>");
}

void Repository::checkoutBranch(const std::string& branchName) {
    (void)branchName;
    utils::exitWithMessage("TODO: implement checkout <branch>");
}

void Repository::branch(const std::string& branchName) {
    (void)branchName;
    utils::exitWithMessage("TODO: implement branch");
}

void Repository::rmBranch(const std::string& branchName) {
    (void)branchName;
    utils::exitWithMessage("TODO: implement rm-branch");
}

void Repository::reset(const std::string& commitId) {
    (void)commitId;
    utils::exitWithMessage("TODO: implement reset");
}

// Stage 3 (Bonus)
void Repository::merge(const std::string& branchName) {
    (void)branchName;
    utils::exitWithMessage("TODO: implement merge");
}

}  // namespace gitlet
