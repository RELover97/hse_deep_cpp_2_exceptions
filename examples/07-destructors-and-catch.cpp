// RAII работает и если промежуточная функция не ловит данный тип.
#include <iostream>
#include <memory>
#include <stdexcept>

class IntHolder {
public:
    explicit IntHolder(int value) : ptr_(std::make_unique<int>(value)) {
        std::cout << "IntHolder(" << *ptr_ << ")\n";
    }

    ~IntHolder() {
        std::cout << "~IntHolder\n";
        // После тела деструктора unique_ptr уничтожит int автоматически.
    }

private:
    std::unique_ptr<int> ptr_;
};

void MakeHolder() {
    IntHolder holder{42};
    throw std::runtime_error("failure");
}

void Wrapper() {
    try {
        MakeHolder();
    } catch (const std::logic_error&) {
        std::cout << "not reached\n"; // runtime_error — другая ветвь
    }
}

int main() {
    try {
        Wrapper();
    } catch (const std::runtime_error& e) {
        std::cout << "outer caught: " << e.what() << '\n';
    }
}
