// Ожидаемые ошибки ввода лучше выразить частью возвращаемого типа.
// C++20: optional теряет причину; variant хранит значение ИЛИ ошибку.
#include <charconv>
#include <iostream>
#include <optional>
#include <string_view>
#include <variant>

enum class Error {
    Invalid,
    OutOfRange
};

using Result = std::variant<int, Error>;

Result Parse(std::string_view text) {
    if (text.empty()) {
        return Error::Invalid;
    }
    int value{};
    auto [end, ec] = std::from_chars(text.data(), text.data() + text.size(), value);
    if (ec == std::errc::result_out_of_range) {
        return Error::OutOfRange;
    }
    if (ec != std::errc{} || end != text.data() + text.size()) {
        return Error::Invalid;
    }
    return value;
}

std::optional<int> ParseOptional(std::string_view text) {
    auto result = Parse(text);
    if (const auto* n = std::get_if<int>(&result)) {
        return *n;
    }
    return std::nullopt;
}

int main() {
    for (std::string_view text : {"42", "oops", "999999999999999999999"}) {
        const auto result = Parse(text);
        if (const auto* n = std::get_if<int>(&result)) {
            std::cout << *n << '\n';
        } else {
            std::cout << (std::get<Error>(result) == Error::Invalid
                              ? "invalid" : "out of range") << '\n';
        }
        std::cout << "optional present=" << ParseOptional(text).has_value() << '\n';
    }
}
