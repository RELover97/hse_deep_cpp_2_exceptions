// Исключение — объект: кроме текста ошибки он может нести данные.
// Наследуемся от runtime_error, чтобы поддерживать общий интерфейс what().
#include <iostream>
#include <stdexcept>

class ProductNotFound : public std::runtime_error {
public:
    explicit ProductNotFound(int id)
        : std::runtime_error("product not found"), id_(id) {
    }

    int Id() const {
        return id_;
    }

private:
    int id_; // дополнительная информация о конкретной ошибке
};

int Lookup(int id) {
    if (id != 42) {
        // Создаётся объект исключения, обычный return не выполняется.
        throw ProductNotFound(id);
    }
    return 100;
}

int main() {
    try {
        std::cout << Lookup(0) << '\n';
    } catch (const ProductNotFound& e) {
        // Ссылка на объект исключения: доступны сообщение и идентификатор.
        std::cout << e.what() << "; id=" << e.Id() << '\n';
    }

    try {
        Lookup(7);
    } catch (const std::exception& e) {
        // Тот же производный тип можно поймать через публичную базу.
        // what() — виртуальный интерфейс; Id() в базовом классе нет.
        std::cout << "generic: " << e.what() << '\n';
    }
}
