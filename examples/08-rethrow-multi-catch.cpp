// throw; продолжает распространение исходного объекта исключения.
// Соседний catch того же try не рассматривается заново.
#include <iostream>
#include <stdexcept>

int main() {
    try {
        try {
            throw std::runtime_error("disk error");
        } catch (const std::runtime_error& e) {
            std::cout << "log: " << e.what() << '\n';
            throw; // здесь логируем, решение принимает внешний уровень
        } catch (...) {
            std::cout << "not reached\n";
        }
    } catch (const std::exception& e) {
        std::cout << "outer: " << e.what() << '\n';
    }
}
