// uncaught_exceptions возвращает количество исключений, распространяющихся
// в текущем потоке. Сравниваем с числом при входе в область видимости.
#include <exception>
#include <iostream>
#include <stdexcept>

struct Trace {
    int baseline = std::uncaught_exceptions();

    ~Trace() {
        std::cout << (std::uncaught_exceptions() > baseline
                          ? "unwinding\n" : "ordinary exit\n");
    }
};

int main() {
    {
        Trace t;
    }

    try {
        Trace t;
        throw std::runtime_error("failure");
    } catch (const std::exception&) {
        std::cout << "caught\n";
    }
}
