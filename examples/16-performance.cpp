// Сравнение двух способов сообщить об ошибке в одинаковой задаче.
// Никакого I/O внутри измеряемого цикла. Генерация входа вне измерения.
// GCC/Clang: noinline оставляет вызовы видимыми для эксперимента.

#include <chrono>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
#if defined(__GNUC__) || defined(__clang__)
#define NOINLINE __attribute__((noinline))
#else
#define NOINLINE
#endif

NOINLINE int WithCode(int input) noexcept {
    if (input < 0) {
        return -1;
    }
    return input + 1;
}

NOINLINE int WithThrow(int input) {
    if (input < 0) {
        throw std::runtime_error("bad input");
    }
    return input + 1;
}

int main(int argc, char** argv) {
    // percent — доля ошибок в процентах, count — размер входа.
    const int percent = argc > 1 ? std::stoi(argv[1]) : 1;
    const int count = argc > 2 ? std::stoi(argv[2]) : 200000;
    if (percent < 0 || percent > 100 || count <= 0 || count > 10000000) {
        return 2;
    }
    std::vector<int> input;
    input.reserve(count);
    for (int i = 0; i < count; ++i) {
        input.push_back(i % 100 < percent ? -1 : i % 1000);
    }
    using Clock = std::chrono::steady_clock;
    const auto start = Clock::now();
    std::int64_t code_sum = 0;
    int code_errors = 0;
    for (int x : input) {
        int result = WithCode(x);
        if (result == -1) {
            ++code_errors;
        } else {
            code_sum += result;
        }
    }
    const auto middle = Clock::now();
    std::int64_t throw_sum = 0;
    int throw_errors = 0;
    for (int x : input) {
        try {
            throw_sum += WithThrow(x);
        } catch (const std::runtime_error&) {
            ++throw_errors;
        }
    }
    const auto end = Clock::now();
    using Ms = std::chrono::duration<double, std::milli>;
    std::cout << "errors=" << code_errors << '/' << count << '\n'
              << "code ms=" << Ms(middle - start).count() << '\n'
              << "throw ms=" << Ms(end - middle).count() << '\n'
              << "checksums=" << code_sum << ' ' << throw_sum << '\n';
    return code_sum == throw_sum && code_errors == throw_errors ? 0 : 1;
}
