#pragma once

#include <exception>
#include <functional>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>

namespace minitest {

struct TestCase {
    std::string name;
    std::function<void()> func;
};

struct Failure {
    std::string file;
    int line;
    std::string expr;
    std::string detail;
};

class AbortTestException : public std::exception {};

inline std::vector<TestCase>& registry() {
    static std::vector<TestCase> cases;
    return cases;
}

inline std::vector<Failure>& currentFailures() {
    static std::vector<Failure> failures;
    return failures;
}

struct Registrar {
    Registrar(const std::string& name, std::function<void()> fn) {
        registry().push_back({name, std::move(fn)});
    }
};

template <typename T>
std::string toString(const T& val) {
    std::ostringstream oss;
    oss << val;
    return oss.str();
}

inline std::string toString(bool val) {
    return val ? "true" : "false";
}

inline void recordFailure(const char* file, int line, const char* expr, const std::string& detail = "") {
    currentFailures().push_back({file, line, expr, detail});
}

inline int runAll(int argc = 0, char** argv = nullptr) {
    std::string filter;
    if (argc > 1 && argv != nullptr) {
        filter = argv[1];
    }

    int passed = 0;
    int failed = 0;
    int skipped = 0;

    for (const auto& tc : registry()) {
        if (!filter.empty() && tc.name.find(filter) == std::string::npos) {
            ++skipped;
            continue;
        }
        currentFailures().clear();
        try {
            tc.func();
        } catch (const AbortTestException&) {
            // Failure already recorded by REQUIRE*
        } catch (const std::exception& e) {
            recordFailure(__FILE__, __LINE__, "uncaught std::exception", e.what());
        } catch (...) {
            recordFailure(__FILE__, __LINE__, "uncaught unknown exception", "");
        }

        if (currentFailures().empty()) {
            ++passed;
            std::cout << "[PASS] " << tc.name << "\n";
        } else {
            ++failed;
            std::cout << "[FAIL] " << tc.name << "\n";
            for (const auto& f : currentFailures()) {
                std::cout << "       " << f.file << ":" << f.line << "  (" << f.expr << ")";
                if (!f.detail.empty()) {
                    std::cout << " -> " << f.detail;
                }
                std::cout << "\n";
            }
        }
    }

    std::cout << "----------------------------------------\n";
    std::cout << "Summary: " << passed << " passed, " << failed << " failed";
    if (skipped > 0) {
        std::cout << ", " << skipped << " skipped";
    }
    std::cout << "\n";
    if (!filter.empty() && passed == 0 && failed == 0) {
        std::cout << "[ERROR] No test cases matched filter: \"" << filter << "\"\n";
        return 1;
    }
    return failed == 0 ? 0 : 1;
}

}  // namespace minitest

#define MINITEST_CONCAT_IMPL(a, b) a##b
#define MINITEST_CONCAT(a, b) MINITEST_CONCAT_IMPL(a, b)

#define TEST_CASE(name)                                                                           \
    static void MINITEST_CONCAT(minitest_fn_, __LINE__)();                                        \
    static ::minitest::Registrar MINITEST_CONCAT(minitest_reg_, __LINE__)(                        \
        (name), MINITEST_CONCAT(minitest_fn_, __LINE__));                                         \
    static void MINITEST_CONCAT(minitest_fn_, __LINE__)()

#define CHECK(expr)                                                                               \
    do {                                                                                          \
        if (!(expr)) {                                                                            \
            ::minitest::recordFailure(__FILE__, __LINE__, #expr, "evaluated to false");           \
        }                                                                                         \
    } while (0)

#define REQUIRE(expr)                                                                             \
    do {                                                                                          \
        if (!(expr)) {                                                                            \
            ::minitest::recordFailure(__FILE__, __LINE__, #expr, "evaluated to false");           \
            throw ::minitest::AbortTestException();                                               \
        }                                                                                         \
    } while (0)

#define CHECK_EQ(lhs, rhs)                                                                        \
    do {                                                                                          \
        const auto& _lhs_val = (lhs);                                                             \
        const auto& _rhs_val = (rhs);                                                             \
        if (!(_lhs_val == _rhs_val)) {                                                            \
            ::minitest::recordFailure(                                                            \
                __FILE__, __LINE__, #lhs " == " #rhs,                                             \
                "actual: " + ::minitest::toString(_lhs_val) +                                     \
                    ", expected: " + ::minitest::toString(_rhs_val));                             \
        }                                                                                         \
    } while (0)

#define REQUIRE_EQ(lhs, rhs)                                                                      \
    do {                                                                                          \
        const auto& _lhs_val = (lhs);                                                             \
        const auto& _rhs_val = (rhs);                                                             \
        if (!(_lhs_val == _rhs_val)) {                                                            \
            ::minitest::recordFailure(                                                            \
                __FILE__, __LINE__, #lhs " == " #rhs,                                             \
                "actual: " + ::minitest::toString(_lhs_val) +                                     \
                    ", expected: " + ::minitest::toString(_rhs_val));                             \
            throw ::minitest::AbortTestException();                                               \
        }                                                                                         \
    } while (0)

#define CHECK_THROWS_AS(expr, ex_type)                                                            \
    do {                                                                                          \
        bool _caught = false;                                                                     \
        try {                                                                                     \
            (void)(expr);                                                                         \
        } catch (const ex_type&) {                                                                \
            _caught = true;                                                                       \
        } catch (...) {                                                                           \
            ::minitest::recordFailure(__FILE__, __LINE__, #expr, "threw unexpected exception");   \
            _caught = true;                                                                       \
        }                                                                                         \
        if (!_caught) {                                                                           \
            ::minitest::recordFailure(__FILE__, __LINE__, #expr, "did not throw " #ex_type);      \
        }                                                                                         \
    } while (0)

#ifdef MINITEST_IMPLEMENT_MAIN
int main(int argc, char** argv) {
    return ::minitest::runAll(argc, argv);
}
#endif
