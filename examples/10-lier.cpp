// noexcept — обещание не выпускать исключение наружу, а не запрет throw.
// Специальный terminate-handler делает завершение предсказуемым для теста.
#include <cstdlib>
#include <exception>
#include <iostream>
#include <stdexcept>

void Fail() {
    throw std::runtime_error("failure");
}

void Foo() noexcept {
    Fail(); // нарушение контракта, если исключение покидает Foo
}

int main() {
    std::set_terminate([] {
        std::cerr << "terminate: noexcept boundary\n";
        std::_Exit(42); // демонстрация: не возвращаемся из handler
    });
    try {
        Foo();
    } catch (...) {
        std::cout << "not reached\n";
    }
}
