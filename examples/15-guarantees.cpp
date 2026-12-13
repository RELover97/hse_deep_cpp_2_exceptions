// Два способа обновить заказ. Инвариант: количество неотрицательно,
// название непустое. Ошибку имитируем в середине обновления.
#include <iostream>
#include <stdexcept>
#include <string>
#include <utility>

struct Order {
    std::string name;
    int quantity;

    void Swap(Order& other) noexcept {
        name.swap(other.name); // std::string с обычным allocator
        std::swap(quantity, other.quantity);
    }
};

void UpdateBasic(Order& order, bool fail) {
    order.quantity = 2; // состояние уже изменилось, но инвариант сохранён
    if (fail) {
        throw std::runtime_error("cannot update name");
    }
    order.name = "new";
}

void UpdateStrong(Order& order, bool fail) {
    Order draft = order; // все потенциально бросающие действия — с копией
    UpdateBasic(draft, fail);
    order.Swap(draft); // commit: не бросает, исходный заказ до этого не менялся
}

int main() {
    Order basic{"old", 1};
    Order strong{"old", 1};

    try {
        UpdateBasic(basic, true);
    } catch (const std::exception&) {
        std::cout << "basic: " << basic.name << ' ' << basic.quantity << '\n';
    }

    try {
        UpdateStrong(strong, true);
    } catch (const std::exception&) {
        std::cout << "strong: " << strong.name << ' ' << strong.quantity << '\n';
    }

    if (basic.quantity != 2 || strong.quantity != 1 || strong.name != "old") {
        return 1;
    }

    UpdateStrong(strong, false);
    std::cout << "commit: " << strong.name << ' ' << strong.quantity << '\n';
    return strong.name == "new" && strong.quantity == 2 ? 0 : 1;
}
