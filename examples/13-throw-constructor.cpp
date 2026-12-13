// Если конструктор Pair не завершился, ~Pair не вызывается.
// Но уже полностью созданные подобъекты уничтожаются автоматически.
#include <iostream>
#include <stdexcept>
#include <string_view>

struct Holder {
    std::string_view name;

    explicit Holder(std::string_view n) : name(n) {
        std::cout << "+ " << name << '\n';
    }

    ~Holder() {
        std::cout << "- " << name << '\n';
    }
};

struct ThrowHolder {
    Holder inside{"ThrowHolder.inside"};

    ThrowHolder() {
        std::cout << "ThrowHolder body throws\n";
        throw std::runtime_error("construction failed");
    }

    ~ThrowHolder() {
        std::cout << "~ThrowHolder (not reached)\n";
    }
};

struct Pair {
    Holder first{"Pair.first"};
    ThrowHolder second;
    Holder third{"Pair.third"};

    ~Pair() {
        std::cout << "~Pair (not reached)\n";
    }
};

int main() {
    try {
        Pair p;
    } catch (const std::exception& e) {
        std::cout << "caught: " << e.what() << '\n';
    }
}
