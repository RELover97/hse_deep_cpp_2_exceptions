// reserve(capacity()+1) гарантированно требует перераспределения.
// Два одинаковых типа отличаются контрактом move. Копирование умеет
// имитировать отказ на второй копии, чтобы показать rollback vector.
#include <iostream>
#include <stdexcept>
#include <string>
#include <type_traits>
#include <utility>
#include <vector>

template<bool SafeMove>
struct Holder {
    std::string value;
    static inline int copies = 0;
    static inline int moves = 0;
    static inline bool fail_copy = false;

    explicit Holder(std::string s) : value(std::move(s)) {
    }

    Holder(const Holder& other) : value(other.value) {
        std::cout << "copy " << value << '\n';
        ++copies;
        if (fail_copy && copies == 2) {
            throw std::runtime_error("second copy failed");
        }
    }

    Holder(Holder&& other) noexcept(SafeMove) : value(std::move(other.value)) {
        ++moves; // не вызываем потенциально бросающий I/O внутри noexcept move
        // В учебном типе false означает отсутствие обещания, а не то,
        // что этот конкретный вызов обязательно бросит исключение.
    }
};

template<bool SafeMove>
int Demo() {
    using T = Holder<SafeMove>;
    std::vector<T> v;
    v.reserve(2);
    v.emplace_back("A");
    v.emplace_back("B");
    T::copies = 0;
    T::moves = 0;
    T::fail_copy = true;
    const auto old_capacity = v.capacity();
    std::cout << "nothrow move=" << std::boolalpha
              << std::is_nothrow_move_constructible_v<T> << '\n';
    try {
        v.reserve(old_capacity + 1);
        std::cout << "reserve succeeded\n";
    } catch (const std::exception& e) {
        std::cout << "caught: " << e.what() << '\n';
        if (v.capacity() != old_capacity) {
            return 1;
        }
    }
    std::cout << "moves=" << T::moves << ", copies=" << T::copies << '\n';
    std::cout << "vector: " << v[0].value << ' ' << v[1].value << '\n';
    return v.size() == 2 && v[0].value == "A" && v[1].value == "B" ? 0 : 1;
}

int main() {
    // move_if_noexcept возвращает ссылку, не выполняет перемещение.
    static_assert(std::is_same_v<
        decltype(std::move_if_noexcept(std::declval<Holder<true>&>())),
        Holder<true>&&>);
    static_assert(std::is_same_v<
        decltype(std::move_if_noexcept(std::declval<Holder<false>&>())),
        const Holder<false>&>);
    if (Demo<true>() != 0) {
        return 1;
    }
    return Demo<false>();
}
