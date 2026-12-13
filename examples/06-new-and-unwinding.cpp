// Два варианта одинаковой функции: ручное управление памятью и RAII.
// По умолчанию безопасный запуск. Режим leak намеренно теряет память;
// запускайте его отдельно под LeakSanitizer, не в обычном наборе тестов.
#include <iostream>
#include <memory>
#include <stdexcept>
#include <string_view>

void Raw(bool fail) {
    int* ptr = new int{42};
    std::cout << "raw value=" << *ptr << '\n';
    if (fail) {
        throw std::runtime_error("failure before delete");
    }
    delete ptr; // при исключении управление сюда не вернётся
}

void Owned(bool fail) {
    auto ptr = std::make_unique<int>(42);
    std::cout << "owned value=" << *ptr << '\n';
    if (fail) {
        throw std::runtime_error("failure with RAII");
    }
    // unique_ptr освобождает память и при обычном выходе, и при unwinding.
}

int main(int argc, char** argv) {
    const bool leak = argc == 2 && std::string_view(argv[1]) == "leak";
    try {
        if (leak) {
            Raw(true);
        } else {
            Raw(false);
            Owned(true);
        }
    } catch (const std::exception& e) {
        std::cout << "caught: " << e.what() << '\n';
    }
}
