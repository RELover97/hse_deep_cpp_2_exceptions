// Раскрутка стека: уничтожаются полностью созданные локальные объекты
// выходящих областей видимости, в обратном порядке их создания.
#include <exception>
#include <iostream>
#include <stdexcept>
#include <string_view>

// Один Holder — один наблюдаемый объект с автоматическим временем жизни.
struct Holder {
    std::string_view name;

    explicit Holder(std::string_view n) : name(n) {
        std::cout << "+ " << name << '\n';
    }

    ~Holder() {
        // Отличаем раскрутку при исключении от обычного выхода.
        const bool unwinding = std::uncaught_exceptions() > 0;
        std::cout << "- " << name
                  << (unwinding ? " [unwinding]" : " [normal]") << '\n';
    }
};

void Foo() {
    Holder first{"Foo.first"};
    Holder second{"Foo.second"};
    // Ищем обработчик в вызывающих функциях. Обычного return не будет.
    throw std::runtime_error("failure");
}

void Bar() {
    Holder bar{"Bar"};
    Foo(); // исключение прервёт Bar; bar будет уничтожен
    Holder never{"never"}; // до этой строки управление не дойдёт
}

int main() {
    Holder outer{"main.outer"}; // находится вне try, жив и внутри catch

    try {
        Holder inner{"main.inner"};
        Bar();
    } catch (const std::exception& e) {
        // К этому моменту Foo, Bar и блок try уже покинуты.
        std::cout << "caught: " << e.what() << '\n';
    }

    std::cout << "continue main\n";
}
