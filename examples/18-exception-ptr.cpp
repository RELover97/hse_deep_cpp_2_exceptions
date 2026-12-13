// Исключение не перепрыгивает само из одного потока в другой.
// Сохраняем его в worker, передаём main после join, повторно бросаем.
#include <exception>
#include <iostream>
#include <stdexcept>
#include <thread>

int main() {
    std::exception_ptr error;
    std::thread worker([&] {
        try {
            throw std::runtime_error("worker failed");
        } catch (...) {
            error = std::current_exception();
        }
    });
    worker.join(); // синхронизация: теперь main может безопасно читать error
    if (error) {
        try {
            std::rethrow_exception(error);
        } catch (const std::exception& e) {
            std::cout << "main: " << e.what() << '\n';
        }
    }
}
