// noexcept(...) в объявлении — спецификатор; noexcept(expr) в выражении
// — оператор, который проверяет потенциальную возможность бросить,
// не выполняя выражение. Учитывает объявленные контракты.
#include <iostream>
#include <type_traits>
#include <utility>

struct Safe {
    Safe() noexcept = default;
};

struct Risky {
    Risky() noexcept(false) {
    }
};

template<class T>
T Make() noexcept(noexcept(T{})) {
    return T{};
}

int main() {
    static_assert(noexcept(Make<Safe>()));
    static_assert(!noexcept(Make<Risky>()));
    std::cout << std::boolalpha << noexcept(Make<Safe>()) << ' '
              << noexcept(Make<Risky>()) << '\n';
}
