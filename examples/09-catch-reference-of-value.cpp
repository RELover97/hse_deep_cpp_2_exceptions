// Ловля по значению базового класса обрезает производную часть (slicing).
// Но throw; повторно бросает оригинал, а не локальную копию catch.
#include <exception>
#include <iostream>

class SpecialException : public std::exception {
public:
    const char* what() const noexcept override {
        return "SpecialException";
    }
};

int main() {
    try {
        try {
            throw SpecialException{};
        } catch (std::exception e) { // намеренно плохо: возможен warning
            std::cout << "by value: " << e.what() << '\n';
            throw;
        }
    } catch (const std::exception& e) {
        std::cout << "rethrow by reference: " << e.what() << '\n';
    }

    try {
        throw SpecialException{};
    } catch (const std::exception& e) {
        std::cout << "by reference: " << e.what() << '\n';
    }
}
