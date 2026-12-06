#include "Repository.hpp"
#include "Utils.hpp"

#include <stdexcept>

namespace gitlet {

// Stage 0: init, log
void Repository::init() {
    throw std::runtime_error("TODO: implement init");
}

void Repository::log() {
    throw std::runtime_error("TODO: implement log");
}

// Stage 1
void Repository::add(const std::string& filename) {
    (void)filename;
    throw std::runtime_error("TODO: implement add");
}

void Repository::commit(const std::string& message) {
    (void)message;
    throw std::runtime_error("TODO: implement commit");
}

void Repository::rm(const std::string& filename) {
    (void)filename;
    throw std::runtime_error("TODO: implement rm");
}

void Repository::status() {
    throw std::runtime_error("TODO: implement status");
}

// Stage 2
void Repository::checkoutFile(const std::string& filename) {
    (void)filename;
    throw std::runtime_error("TODO: implement checkout -- <file>");
}

void Repository::checkoutCommitFile(const std::string& commitId, const std::string& filename) {
    (void)commitId;
    (void)filename;
    throw std::runtime_error("TODO: implement checkout <id> -- <file>");
}

void Repository::checkoutBranch(const std::string& branchName) {
    (void)branchName;
    throw std::runtime_error("TODO: implement checkout <branch>");
}

void Repository::branch(const std::string& branchName) {
    (void)branchName;
    throw std::runtime_error("TODO: implement branch");
}

void Repository::reset(const std::string& commitId) {
    (void)commitId;
    throw std::runtime_error("TODO: implement reset");
}

// Stage 3 (Bonus)
void Repository::merge(const std::string& branchName) {
    (void)branchName;
    throw std::runtime_error("TODO: implement merge");
}

}  // namespace gitlet
