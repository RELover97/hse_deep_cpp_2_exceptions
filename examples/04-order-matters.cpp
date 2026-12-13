// Задача: отдельно обработать скидку вне диапазона 0–100 %,
// а остальные стандартные исключения обработать общим способом.
// Вместо реального вычисления моделируем отказ: throw range_error.
// Catch проверяются сверху вниз, а не по степени конкретности.
#include <iostream>
#include <stdexcept>

int main() {
    // Сначала общий обработчик: он перехватит ошибку диапазона.
    try {
        throw std::range_error("bad range");
    } catch (const std::exception& e) {
        // range_error наследуется от runtime_error, а тот от exception.
        // Этот общий обработчик победил, хотя ошибка более конкретная.
        std::cout << "general first: " << e.what() << '\n';
    } catch (const std::range_error&) {
        // Намеренно недостижимый обработчик: компилятор может предупредить.
        std::cout << "not reached\n";
    }

    // Теперь специальный обработчик стоит перед общим.
    try {
        throw std::range_error("bad range");
    } catch (const std::range_error& e) {
        // Сначала частный случай, потом общий запасной вариант.
        std::cout << "specific first: " << e.what() << '\n';
    } catch (const std::runtime_error&) {
        std::cout << "runtime\n";
    } catch (const std::exception&) {
        std::cout << "general\n";
    } catch (...) {
        std::cout << "unknown\n";
    }

    // Проверяем отдельно: обычные числовые преобразования не применяются.
    try {
        throw 7; // тип объекта исключения — int
    } catch (double) {
        std::cout << "double\n";
    } catch (int n) {
        std::cout << "int: " << n << '\n';
    }
}
