#pragma once

#include <string>

namespace gitlet {

class Repository {
public:
    // Stage 0 (起步里程碑：init, log)
    static void init();
    static void log();

    // Stage 1
    static void add(const std::string& filename);
    static void commit(const std::string& message);
    static void rm(const std::string& filename);
    static void globalLog();
    static void find(const std::string& message);
    static void status();

    // Stage 2
    static void checkoutFile(const std::string& filename);
    static void checkoutCommitFile(const std::string& commitId, const std::string& filename);
    static void checkoutBranch(const std::string& branchName);
    static void branch(const std::string& branchName);
    static void rmBranch(const std::string& branchName);
    static void reset(const std::string& commitId);

    // Stage 3 (Bonus)
    static void merge(const std::string& branchName);
};

}  // namespace gitlet
