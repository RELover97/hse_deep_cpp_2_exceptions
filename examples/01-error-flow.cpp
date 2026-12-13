// Одна задача: найти цену товара. Сравниваем явную передачу ошибки
// с исключением. -1 здесь условный код ошибки (цены неотрицательны).
#include <iostream>
#include <stdexcept>

// Цена одной единицы: в учебном каталоге есть только товар №42.
int LookupCode(int id) {
    if (id != 42) {
        return -1;
    }
    return 100;
}

// Расчёт двух единиц: не превращаем код ошибки в цену.
int TotalCode(int id) {
    int price = LookupCode(id);
    if (price == -1) {
        return -1; // каждый промежуточный уровень обязан передать ошибку
    }
    return price * 2;
}

// Намеренно ошибочный вариант: отсутствие проверки даёт -2 вместо -1.
// Это безопасная демонстрация логической ошибки, а не рабочий алгоритм.
int TotalWithoutCheck(int id) {
    return LookupCode(id) * 2;
}

// Та же задача, но сообщаем об отсутствии цены исключением.
int Lookup(int id) {
    if (id != 42) {
        throw std::runtime_error("product not found");
    }
    return 100;
}

int Total(int id) {
    return Lookup(id) * 2; // если Lookup бросил, умножение не выполняется
}

int main() {
    // Проверяем две ситуации: товар найден и товар отсутствует.
    // Ввод с клавиатуры не нужен — тесты воспроизводимы.
    for (int id : {42, 0}) {
        const int result = TotalCode(id);
        if (result == -1) {
            std::cout << "code: error\n";
        } else {
            std::cout << "code: " << result << '\n';
        }

        try {
            const int total = Total(id);
            std::cout << "throw: " << total << '\n';
        } catch (const std::runtime_error& e) {
            std::cout << "throw: " << e.what() << '\n';
        }
    }

    // Контрпример с предыдущего слайда: забытая проверка.
    // В рабочем коде не используем этот способ расчёта.
    const int wrong = TotalWithoutCheck(0);
    std::cout << "without check: " << wrong << '\n';
    return wrong == -2 ? 0 : 1;
}
