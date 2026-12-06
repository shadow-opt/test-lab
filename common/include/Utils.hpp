#pragma once

#include <ctime>
#include <filesystem>
#include <string>
#include <vector>

namespace utils {

/// Compute the 40-character lowercase hex SHA-1 digest of raw bytes.
std::string sha1(const std::string& data);

/// Read the entire contents of a file in binary mode.
/// Throws std::runtime_error if the path is not a regular file or cannot be read.
std::string readContents(const std::filesystem::path& path);

/// Write raw bytes to a file in binary mode (creating parent dirs if needed).
/// Throws std::runtime_error if the file cannot be written.
void writeContents(const std::filesystem::path& path, const std::string& content);

/// Return sorted list of regular file names (not full paths) directly inside `dir`.
/// Subdirectories are ignored. Returns empty vector if `dir` does not exist.
std::vector<std::string> plainFilenamesIn(const std::filesystem::path& dir);

/// Delete a regular file if it exists. Returns true if deleted, false otherwise.
bool removeRegularFile(const std::filesystem::path& path);

/// Format a Unix timestamp in fixed UTC format for Gitlet:
/// e.g., "Thu Jan 01 00:00:00 1970 +0000"
std::string formatUtcTimestamp(std::time_t timestamp);

/// Return current Unix timestamp formatted in fixed UTC format.
std::string currentUtcTimestamp();

}  // namespace utils
