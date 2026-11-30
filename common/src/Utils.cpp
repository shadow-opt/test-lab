#include "Utils.hpp"

#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <stdexcept>

namespace utils {

namespace {

inline uint32_t leftRotate(uint32_t value, unsigned int bits) {
    return (value << bits) | (value >> (32U - bits));
}

class Sha1Hasher {
public:
    Sha1Hasher() { reset(); }

    void reset() {
        h_[0] = 0x67452301U;
        h_[1] = 0xEFCDAB89U;
        h_[2] = 0x98BADCFEU;
        h_[3] = 0x10325476U;
        h_[4] = 0xC3D2E1F0U;
        totalBytes_ = 0;
        bufferLen_ = 0;
    }

    void update(const uint8_t* data, std::size_t len) {
        totalBytes_ += static_cast<uint64_t>(len);
        std::size_t offset = 0;

        if (bufferLen_ > 0) {
            std::size_t toCopy = std::min(len, 64 - bufferLen_);
            std::copy(data, data + toCopy, buffer_.begin() + static_cast<std::ptrdiff_t>(bufferLen_));
            bufferLen_ += toCopy;
            offset += toCopy;
            if (bufferLen_ == 64) {
                processBlock(buffer_.data());
                bufferLen_ = 0;
            }
        }

        while (offset + 64 <= len) {
            processBlock(data + offset);
            offset += 64;
        }

        if (offset < len) {
            std::size_t remaining = len - offset;
            std::copy(data + offset, data + len, buffer_.begin());
            bufferLen_ = remaining;
        }
    }

    std::string finalHex() {
        uint64_t totalBits = totalBytes_ * 8ULL;

        uint8_t padStart = 0x80;
        update(&padStart, 1);

        uint8_t zero = 0x00;
        while (bufferLen_ != 56) {
            update(&zero, 1);
        }

        uint8_t lenBytes[8];
        for (int i = 0; i < 8; ++i) {
            lenBytes[i] = static_cast<uint8_t>((totalBits >> (56 - i * 8)) & 0xFFU);
        }
        update(lenBytes, 8);

        std::ostringstream oss;
        oss << std::hex << std::setfill('0');
        for (uint32_t word : h_) {
            oss << std::setw(8) << word;
        }
        return oss.str();
    }

private:
    void processBlock(const uint8_t block[64]) {
        uint32_t w[80];
        for (int i = 0; i < 16; ++i) {
            w[i] = (static_cast<uint32_t>(block[i * 4]) << 24) |
                   (static_cast<uint32_t>(block[i * 4 + 1]) << 16) |
                   (static_cast<uint32_t>(block[i * 4 + 2]) << 8) |
                   static_cast<uint32_t>(block[i * 4 + 3]);
        }
        for (int i = 16; i < 80; ++i) {
            w[i] = leftRotate(w[i - 3] ^ w[i - 8] ^ w[i - 14] ^ w[i - 16], 1);
        }

        uint32_t a = h_[0];
        uint32_t b = h_[1];
        uint32_t c = h_[2];
        uint32_t d = h_[3];
        uint32_t e = h_[4];

        for (int i = 0; i < 80; ++i) {
            uint32_t f = 0;
            uint32_t k = 0;
            if (i < 20) {
                f = (b & c) | ((~b) & d);
                k = 0x5A827999U;
            } else if (i < 40) {
                f = b ^ c ^ d;
                k = 0x6ED9EBA1U;
            } else if (i < 60) {
                f = (b & c) | (b & d) | (c & d);
                k = 0x8F1BBCDCU;
            } else {
                f = b ^ c ^ d;
                k = 0xCA62C1D6U;
            }

            uint32_t temp = leftRotate(a, 5) + f + e + k + w[i];
            e = d;
            d = c;
            c = leftRotate(b, 30);
            b = a;
            a = temp;
        }

        h_[0] += a;
        h_[1] += b;
        h_[2] += c;
        h_[3] += d;
        h_[4] += e;
    }

    uint32_t h_[5]{};
    uint64_t totalBytes_ = 0;
    std::array<uint8_t, 64> buffer_{};
    std::size_t bufferLen_ = 0;
};

}  // namespace

std::string sha1(const std::string& data) {
    Sha1Hasher hasher;
    hasher.update(reinterpret_cast<const uint8_t*>(data.data()), data.size());
    return hasher.finalHex();
}

std::string sha1(const std::vector<std::string>& chunks) {
    Sha1Hasher hasher;
    for (const auto& chunk : chunks) {
        hasher.update(reinterpret_cast<const uint8_t*>(chunk.data()), chunk.size());
    }
    return hasher.finalHex();
}

std::string readContents(const std::filesystem::path& path) {
    std::error_code ec;
    if (!std::filesystem::is_regular_file(path, ec)) {
        throw std::runtime_error("Path is not a regular file: " + path.string());
    }
    std::ifstream ifs(path, std::ios::in | std::ios::binary);
    if (!ifs) {
        throw std::runtime_error("Failed to open file for reading: " + path.string());
    }
    std::ostringstream oss;
    oss << ifs.rdbuf();
    if (ifs.bad()) {
        throw std::runtime_error("Failed while reading file: " + path.string());
    }
    return oss.str();
}

void writeContents(const std::filesystem::path& path, const std::string& content) {
    if (path.has_parent_path()) {
        std::filesystem::create_directories(path.parent_path());
    }
    std::ofstream ofs(path, std::ios::out | std::ios::binary | std::ios::trunc);
    if (!ofs) {
        throw std::runtime_error("Failed to open file for writing: " + path.string());
    }
    ofs.write(content.data(), static_cast<std::streamsize>(content.size()));
    if (!ofs) {
        throw std::runtime_error("Failed to write contents to file: " + path.string());
    }
}

std::vector<std::string> plainFilenamesIn(const std::filesystem::path& dir) {
    std::vector<std::string> names;
    if (!std::filesystem::exists(dir) || !std::filesystem::is_directory(dir)) {
        return names;
    }
    for (const auto& entry : std::filesystem::directory_iterator(dir)) {
        if (entry.is_regular_file()) {
            names.push_back(entry.path().filename().string());
        }
    }
    std::sort(names.begin(), names.end());
    return names;
}

bool restrictedDelete(const std::filesystem::path& path) {
    if (std::filesystem::exists(path) && std::filesystem::is_regular_file(path)) {
        return std::filesystem::remove(path);
    }
    return false;
}

std::string formatUtcTimestamp(std::time_t timestamp) {
    static const char* kDays[] = {"Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"};
    static const char* kMonths[] = {
        "Jan", "Feb", "Mar", "Apr", "May", "Jun",
        "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"
    };

    std::tm utcTm{};
#if defined(_WIN32)
    gmtime_s(&utcTm, &timestamp);
#else
    gmtime_r(&timestamp, &utcTm);
#endif

    std::ostringstream oss;
    oss << kDays[utcTm.tm_wday % 7] << ' '
        << kMonths[utcTm.tm_mon % 12] << ' '
        << std::setfill('0') << std::setw(2) << utcTm.tm_mday << ' '
        << std::setw(2) << utcTm.tm_hour << ':'
        << std::setw(2) << utcTm.tm_min << ':'
        << std::setw(2) << utcTm.tm_sec << ' '
        << (utcTm.tm_year + 1900) << " +0000";
    return oss.str();
}

std::string currentUtcTimestamp() {
    return formatUtcTimestamp(std::time(nullptr));
}

[[noreturn]] void exitWithMessage(const std::string& message) {
    std::cout << message << '\n';
    std::exit(0);
}

}  // namespace utils
