// Отдельные запуски: исключение из noexcept(false) деструктора при
// обычном выходе можно поймать. При раскрутке стека второе исключение,
// покидающее этот деструктор, вызывает terminate.
#include <cstdlib>
#include <exception>
#include <iostream>
#include <stdexcept>
#include <string_view>

struct Holder {
    ~Holder() noexcept(false) {
        std::cerr << "~Holder throws\n";
        throw std::runtime_error("cleanup failed"); // намеренно плохой дизайн
    }
};

int main(int argc, char** argv) {
    std::set_terminate([] {
        std::cerr << "terminate: destructor during unwinding\n";
        std::_Exit(42);
    });

    const bool unwind = argc == 2 && std::string_view(argv[1]) == "unwind";
    try {
        Holder h;
        if (unwind) {
            throw std::runtime_error("first failure");
        }
    } catch (const std::exception& e) {
        std::cout << "caught: " << e.what() << '\n';
    }
}
