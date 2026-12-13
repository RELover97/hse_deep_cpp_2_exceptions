# Errors in C++ · исключения и безопасность программы


Сборка:

```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Debug
cmake --build build -j4
ctest --test-dir build --output-on-failure
```

Для практикума GDB используйте Debug-сборку и Linux x86-64; на macOS см. LLDB во втором README. Для намеренной утечки `run.sh ... leak` завершится с ненулевым кодом, если её обнаружит LSan.

Для бенчмарка: `cmake -S . -B build-release -DCMAKE_BUILD_TYPE=Release && cmake --build build-release --target performance`.

[Расширенный самоучитель](details/README.md) · `SEMINAR.html` — автономная версия для проектора.

### Порядок просмотра программ

Все исходники находятся в `examples/`, отсортированы по порядку первого появления в слайдах. Номера не являются номерами слайдов. Один файл может использоваться на нескольких слайдах. Цели CMake сохранили прежние имена.

| Файл | Тема | Цель CMake |
|---|---|---|
| [`01-error-flow.cpp`](examples/01-error-flow.cpp) | Коды возврата и исключения | `error_flow` |
| [`02-standard-exception.cpp`](examples/02-standard-exception.cpp) | Объект стандартного исключения | `standard_exception` |
| [`03-exception-object.cpp`](examples/03-exception-object.cpp) | Собственный класс исключения | `exception_object` |
| [`04-order-matters.cpp`](examples/04-order-matters.cpp) | Порядок catch | `order_matters` |
| [`05-long-exception.cpp`](examples/05-long-exception.cpp) | Раскрутка стека | `long_exception` |
| [`06-new-and-unwinding.cpp`](examples/06-new-and-unwinding.cpp) | Утечка и RAII | `new_and_unwinding` |
| [`07-destructors-and-catch.cpp`](examples/07-destructors-and-catch.cpp) | Деструкторы и несовпадающий catch | `destructors_and_catch` |
| [`08-rethrow-multi-catch.cpp`](examples/08-rethrow-multi-catch.cpp) | Повторный throw | `rethrow_multi_catch` |
| [`09-catch-reference-of-value.cpp`](examples/09-catch-reference-of-value.cpp) | Перехват по значению и ссылке | `catch_reference_of_value` |
| [`10-lier.cpp`](examples/10-lier.cpp) | Нарушение noexcept | `lier` |
| [`11-move-noexcept.cpp`](examples/11-move-noexcept.cpp) | Перенос элементов vector | `move_noexcept` |
| [`12-conditional-noexcept.cpp`](examples/12-conditional-noexcept.cpp) | Условный noexcept | `conditional_noexcept` |
| [`13-throw-constructor.cpp`](examples/13-throw-constructor.cpp) | Исключение в конструкторе | `throw_constructor` |
| [`14-bad-destructor.cpp`](examples/14-bad-destructor.cpp) | Исключение в деструкторе | `bad_destructor` |
| [`15-guarantees.cpp`](examples/15-guarantees.cpp) | Гарантии безопасности | `guarantees` |
| [`16-performance.cpp`](examples/16-performance.cpp) | Производительность | `performance` |
| [`17-error-values.cpp`](examples/17-error-values.cpp) | Типы результата | `error_values` |

Дополнительные примеры из второго README:

| Файл | Тема | Цель CMake |
|---|---|---|
| [`18-exception-ptr.cpp`](examples/18-exception-ptr.cpp) | Передача исключений между потоками | `exception_ptr_demo` |
| [`19-uncaught.cpp`](examples/19-uncaught.cpp) | uncaught_exceptions | `uncaught_demo` |


## 01 · Передача ошибки

![01. Задача: рассчитать стоимость покупки](images/seminar/01.svg)

Код для разбора: [`examples/01-error-flow.cpp`](examples/01-error-flow.cpp)

![02. Как организуем решение в программе?](images/seminar/02.svg)

Код для разбора: [`examples/01-error-flow.cpp`](examples/01-error-flow.cpp)

![03. Знакомый инструмент: обычный return](images/seminar/03.svg)

Код для разбора: [`examples/01-error-flow.cpp`](examples/01-error-flow.cpp)

![04. Как сообщить, что товар отсутствует?](images/seminar/04.svg)

Код для разбора: [`examples/01-error-flow.cpp`](examples/01-error-flow.cpp)

![05. Код возврата: передаём ошибку выше](images/seminar/05.svg)

Код для разбора: [`examples/01-error-flow.cpp`](examples/01-error-flow.cpp)

<details>
<summary>Код с этого слайда (копировать)</summary>

C++ · фрагмент

```cpp
int LookupCode(int id) {
    if (id != 42) {
        return -1; // цены нет
    }
    return 100;
}

int TotalCode(int id) {
    int price = LookupCode(id);
    if (price == -1) {
        return -1; // передать ошибку
    }
    return price * 2;
}
```

</details>

![06. main получает сумму или код ошибки](images/seminar/06.svg)

Код для разбора: [`examples/01-error-flow.cpp`](examples/01-error-flow.cpp)

<details>
<summary>Код с этого слайда (копировать)</summary>

examples/01-error-flow.cpp

```cpp
// Фрагмент main, номер товара — id.
const int result = TotalCode(id);
if (result == -1) {
    // Не выводим ошибку как цену.
    std::cout << "code: error\n";
} else {
    std::cout << "code: " << result << '\n';
}
```

</details>

![07. Одна забытая проверка превращает ошибку в цену](images/seminar/07.svg)

Код для разбора: [`examples/01-error-flow.cpp`](examples/01-error-flow.cpp)

<details>
<summary>Код с этого слайда (копировать)</summary>

Намеренно неправильный вариант · для сравнения

```cpp
int TotalWithoutCheck(int id) {
    // Ошибка: не проверили результат LookupCode.
    return LookupCode(id) * 2;
}
```

</details>

![08. Исключение — отдельный способ передать ошибку](images/seminar/08.svg)

Код для разбора: [`examples/01-error-flow.cpp`](examples/01-error-flow.cpp)

![09. Какие классы исключений уже есть в C++?](images/seminar/09.svg)

Код для разбора: [`examples/01-error-flow.cpp`](examples/01-error-flow.cpp) · [`examples/02-standard-exception.cpp`](examples/02-standard-exception.cpp)

![10. Создаём объект ошибки из готового класса](images/seminar/10.svg)

Код для разбора: [`examples/02-standard-exception.cpp`](examples/02-standard-exception.cpp)

<details>
<summary>Код с этого слайда (копировать)</summary>

examples/02-standard-exception.cpp

```cpp
#include <iostream>
#include <stdexcept>

int main() {
    // Создаём обычный объект класса.
    std::runtime_error error("product not found");

    // what() возвращает сообщение объекта.
    std::cout << error.what() << '\n';
}
```

</details>

![11. Три конструкции: throw, try и catch](images/seminar/11.svg)

Код для разбора: [`examples/01-error-flow.cpp`](examples/01-error-flow.cpp)

![12. Исключение передаёт ошибку до обработчика](images/seminar/12.svg)

Код для разбора: [`examples/01-error-flow.cpp`](examples/01-error-flow.cpp)

<details>
<summary>Код с этого слайда (копировать)</summary>

C++ · фрагмент

```cpp
int Lookup(int id) {
    if (id != 42) {
        throw std::runtime_error("product not found");
    }
    return 100;
}

int Total(int id) {
    return Lookup(id) * 2;
}
```

</details>

![13. try и catch: граница обработки ошибки](images/seminar/13.svg)

Код для разбора: [`examples/01-error-flow.cpp`](examples/01-error-flow.cpp)

<details>
<summary>Код с этого слайда (копировать)</summary>

C++ · фрагмент

```cpp
// Внутри main, id — номер товара.
try {
    const int total = Total(id);
    std::cout << total << '\n';
} catch (const std::runtime_error& e) {
    // Здесь формируем ответ об ошибке.
    std::cout << e.what() << '\n';
}
```

</details>

![14. Ошибка проходит через те же три уровня](images/seminar/14.svg)

Код для разбора: [`examples/01-error-flow.cpp`](examples/01-error-flow.cpp)

![15. Свой тип ошибки хранит номер товара](images/seminar/15.svg)

Код для разбора: [`examples/03-exception-object.cpp`](examples/03-exception-object.cpp)

<details>
<summary>Код с этого слайда (копировать)</summary>

C++ · фрагмент

```cpp
class ProductNotFound : public std::runtime_error {
public:
    explicit ProductNotFound(int id)
        : std::runtime_error("product not found"),
          id_(id) {
    }

    int Id() const {
        return id_; // данные ошибки
    }

private:
    int id_;
};
```

</details>

![16. Обработчик получает объект с данными](images/seminar/16.svg)

Код для разбора: [`examples/03-exception-object.cpp`](examples/03-exception-object.cpp)

<details>
<summary>Код с этого слайда (копировать)</summary>

C++ · фрагмент

```cpp
int Lookup(int id) {
    if (id != 42) {
        throw ProductNotFound(id);
    }
    return 100;
}

// В main:
try {
    Lookup(0);
} catch (const ProductNotFound& e) {
    std::cout << e.what() << "; id=" << e.Id();
}
```

</details>

![17. Выбрать нужный обработчик](images/seminar/17.svg)

Код для разбора: [`examples/04-order-matters.cpp`](examples/04-order-matters.cpp)

![18. Выбирается первый подходящий catch](images/seminar/18.svg)

Код для разбора: [`examples/04-order-matters.cpp`](examples/04-order-matters.cpp)

<details>
<summary>Код с этого слайда (копировать)</summary>

Неудачный порядок

```cpp
try {
    throw std::range_error("bad range");
} catch (const std::exception& e) {
    // Общий обработчик уже подходит.
    std::cout << "general first: "
              << e.what() << '\n';
} catch (const std::range_error&) {
    // Недостижим: первый catch победил.
    std::cout << "not reached\n";
}
```

Сначала конкретный тип

```cpp
try {
    throw std::range_error("bad range");
} catch (const std::range_error& e) {
    // Сначала специальная реакция.
    std::cout << "specific first: "
              << e.what() << '\n';
} catch (const std::exception&) {
    // Общий запасной обработчик.
    std::cout << "general\n";
}
```

</details>

## 02 · Раскрутка и RAII

![19. Увидеть, как исключение покидает функции](images/seminar/19.svg)

Код для разбора: [`examples/05-long-exception.cpp`](examples/05-long-exception.cpp)

![20. Holder делает время жизни видимым](images/seminar/20.svg)

Код для разбора: [`examples/05-long-exception.cpp`](examples/05-long-exception.cpp)

<details>
<summary>Код с этого слайда (копировать)</summary>

C++ · фрагмент

```cpp
struct Holder {
    std::string_view name;

    explicit Holder(std::string_view n) : name(n) {
        std::cout << "+ " << name << '\n';
    }

    ~Holder() {
        const bool unwinding =
            std::uncaught_exceptions() > 0;
        std::cout << "- " << name
            << (unwinding ? " [unwinding]"
                          : " [normal]") << '\n';
    }
};
```

</details>

![21. Какие функции вызываются?](images/seminar/21.svg)

Код для разбора: [`examples/05-long-exception.cpp`](examples/05-long-exception.cpp)

<details>
<summary>Код с этого слайда (копировать)</summary>

Foo — источник, Bar — посредник

```cpp
void Foo() {
    Holder first{"Foo.first"};
    Holder second{"Foo.second"};
    // Исключение вместо return.
    throw std::runtime_error("failure");
}

void Bar() {
    Holder bar{"Bar"};
    Foo();
    // Эта строка не выполнится.
    Holder never{"never"};
}
```

main — обработчик

```cpp
int main() {
    // Вне try: живёт до конца main.
    Holder outer{"main.outer"};

    try {
        Holder inner{"main.inner"};
        Bar();
    } catch (const std::exception& e) {
        std::cout << "caught: "
                  << e.what() << '\n';
    }
    std::cout << "continue main\n";
}
```

</details>

![22. 1. В момент throw все пять объектов живы](images/seminar/22.svg)

Код для разбора: [`examples/05-long-exception.cpp`](examples/05-long-exception.cpp)

![23. 2. Функция Foo покинута](images/seminar/23.svg)

Код для разбора: [`examples/05-long-exception.cpp`](examples/05-long-exception.cpp)

![24. 3. Функция Bar покинута](images/seminar/24.svg)

Код для разбора: [`examples/05-long-exception.cpp`](examples/05-long-exception.cpp)

![25. 4. В main начался обработчик](images/seminar/25.svg)

Код для разбора: [`examples/05-long-exception.cpp`](examples/05-long-exception.cpp)

![26. Запуск подтверждает порядок деструкторов](images/seminar/26.svg)

Код для разбора: [`examples/05-long-exception.cpp`](examples/05-long-exception.cpp)

<details>
<summary>Код с этого слайда (копировать)</summary>

Фактический вывод

```text
+ main.outer
+ main.inner
+ Bar
+ Foo.first
+ Foo.second
- Foo.second [unwinding]
- Foo.first [unwinding]
- Bar [unwinding]
- main.inner [unwinding]
caught: failure
continue main
- main.outer [normal]
```

</details>

![27. GDB: наблюдаем кадры и деструкторы](images/seminar/27.svg)

Код для разбора: [`examples/05-long-exception.cpp`](examples/05-long-exception.cpp) · [`tools/unwind.gdb`](tools/unwind.gdb)

<details>
<summary>Код с этого слайда (копировать)</summary>

Debug-сборка · команды наблюдения GDB

```text
(gdb) catch throw
(gdb) catch catch
(gdb) break 'Holder::~Holder()'

# После старта под отладчиком:
(gdb) bt

# На каждой следующей остановке:
(gdb) continue
(gdb) bt
# Только внутри деструктора:
(gdb) print this->name
```

</details>

![28. Не потерять память при исключении](images/seminar/28.svg)

Код для разбора: [`examples/06-new-and-unwinding.cpp`](examples/06-new-and-unwinding.cpp)

![29. Сырой указатель не освобождает память](images/seminar/29.svg)

Код для разбора: [`examples/06-new-and-unwinding.cpp`](examples/06-new-and-unwinding.cpp)

<details>
<summary>Код с этого слайда (копировать)</summary>

examples/06-new-and-unwinding.cpp

```cpp
void Raw(bool fail) {
    int* ptr = new int{42};
    std::cout << "raw value=" << *ptr << '\n';
    if (fail) {
        throw std::runtime_error(
            "failure before delete");
    }
    delete ptr; // пропущено при throw
}
```

</details>

![30. RAII: ресурс принадлежит объекту](images/seminar/30.svg)

Код для разбора: [`examples/06-new-and-unwinding.cpp`](examples/06-new-and-unwinding.cpp)

<details>
<summary>Код с этого слайда (копировать)</summary>

Та же задача · другой владелец

```cpp
void Owned(bool fail) {
    auto ptr = std::make_unique<int>(42);
    std::cout << "owned value=" << *ptr << '\n';
    if (fail) {
        throw std::runtime_error(
            "failure with RAII");
    }
    // ~unique_ptr() освободит память.
}
```

</details>

![31. Обработчик не подходит по типу](images/seminar/31.svg)

Код для разбора: [`examples/07-destructors-and-catch.cpp`](examples/07-destructors-and-catch.cpp)

![32. Владелец IntHolder содержит unique_ptr](images/seminar/32.svg)

Код для разбора: [`examples/07-destructors-and-catch.cpp`](examples/07-destructors-and-catch.cpp)

<details>
<summary>Код с этого слайда (копировать)</summary>

C++ · фрагмент

```cpp
class IntHolder {
public:
    explicit IntHolder(int value)
        : ptr_(std::make_unique<int>(value)) {
    }

    ~IntHolder() {
        std::cout << "~IntHolder\n";
    }

private:
    std::unique_ptr<int> ptr_;
};
```

</details>

![33. RAII работает без подходящего catch](images/seminar/33.svg)

Код для разбора: [`examples/07-destructors-and-catch.cpp`](examples/07-destructors-and-catch.cpp)

<details>
<summary>Код с этого слайда (копировать)</summary>

C++ · фрагмент

```cpp
void MakeHolder() {
    IntHolder holder{42};
    throw std::runtime_error("failure");
}

void Wrapper() {
    try {
        MakeHolder();
    } catch (const std::logic_error&) {
        // Не подходит по типу.
    }
}

// В main:
try {
    Wrapper();
} catch (const std::runtime_error& e) {
    std::cout << e.what() << '\n';
}
```

</details>

![34. Записать ошибку и передать её выше](images/seminar/34.svg)

Код для разбора: [`examples/08-rethrow-multi-catch.cpp`](examples/08-rethrow-multi-catch.cpp)

![35. throw; повторно бросает исходное исключение](images/seminar/35.svg)

Код для разбора: [`examples/08-rethrow-multi-catch.cpp`](examples/08-rethrow-multi-catch.cpp)

<details>
<summary>Код с этого слайда (копировать)</summary>

C++ · фрагмент

```cpp
try {
    try {
        throw std::runtime_error("disk error");
    } catch (const std::runtime_error& e) {
        std::cout << e.what() << '\n';
        throw; // тот же объект
    } catch (...) {
        // Повторный throw сюда не попадёт.
    }
} catch (const std::exception& e) {
    std::cout << e.what() << '\n';
}
```

</details>

![36. Сохранить конкретный тип исключения](images/seminar/36.svg)

Код для разбора: [`examples/09-catch-reference-of-value.cpp`](examples/09-catch-reference-of-value.cpp)

![37. Свой класс переопределяет виртуальный what()](images/seminar/37.svg)

Код для разбора: [`examples/09-catch-reference-of-value.cpp`](examples/09-catch-reference-of-value.cpp)

<details>
<summary>Код с этого слайда (копировать)</summary>

examples/09-catch-reference-of-value.cpp

```cpp
class SpecialException : public std::exception {
public:
    const char* what() const noexcept override {
        return "SpecialException";
    }
};
```

</details>

![38. Перехват по значению теряет производную часть](images/seminar/38.svg)

Код для разбора: [`examples/09-catch-reference-of-value.cpp`](examples/09-catch-reference-of-value.cpp)

<details>
<summary>Код с этого слайда (копировать)</summary>

По значению · slicing

```cpp
try {
    throw SpecialException{};
} catch (std::exception e) {
    // Копия только базовой части.
    std::cout << e.what() << '\n';
}
```

По ссылке · полиморфизм

```cpp
try {
    throw SpecialException{};
} catch (const std::exception& e) {
    // Ссылка на исходный объект.
    std::cout << e.what() << '\n';
}
```

</details>

## 03 · noexcept

![39. Сообщить, что операция не бросает наружу](images/seminar/39.svg)

Код для разбора: [`examples/10-lier.cpp`](examples/10-lier.cpp)

![40. noexcept — обещание, а не запрет throw](images/seminar/40.svg)

Код для разбора: [`examples/10-lier.cpp`](examples/10-lier.cpp)

<details>
<summary>Код с этого слайда (копировать)</summary>

C++ · фрагмент

```cpp
void Fail() {
    throw std::runtime_error("failure");
}

void Foo() noexcept {
    Fail(); // исключение выходит из Foo
}

// В main:
try {
    Foo();
} catch (...) {
    // Не выполнится.
}
```

</details>

![41. Перенести элементы в новый буфер vector](images/seminar/41.svg)

Код для разбора: [`examples/11-move-noexcept.cpp`](examples/11-move-noexcept.cpp)

![42. Если move бросает, откат не всегда возможен](images/seminar/42.svg)

Код для разбора: [`examples/11-move-noexcept.cpp`](examples/11-move-noexcept.cpp)

![43. Небросающий move: перенос можно завершить](images/seminar/43.svg)

Код для разбора: [`examples/11-move-noexcept.cpp`](examples/11-move-noexcept.cpp)

![44. Копирование сохраняет исходные объекты](images/seminar/44.svg)

Код для разбора: [`examples/11-move-noexcept.cpp`](examples/11-move-noexcept.cpp)

![45. Проверяем выбор конструктора vector](images/seminar/45.svg)

Код для разбора: [`examples/11-move-noexcept.cpp`](examples/11-move-noexcept.cpp)

<details>
<summary>Код с этого слайда (копировать)</summary>

C++ · фрагмент

```cpp
// Holder<SafeMove> — учебный тип.
Holder(Holder&& other) noexcept(SafeMove)
    : value(std::move(other.value)) {
    ++moves;
}

Holder(const Holder& other)
    : value(other.value) {
    ++copies;
    if (fail_copy && copies == 2) {
        throw std::runtime_error("second copy failed");
    }
}
```

</details>

![46. reserve запускает перенос существующих элементов](images/seminar/46.svg)

Код для разбора: [`examples/11-move-noexcept.cpp`](examples/11-move-noexcept.cpp)

<details>
<summary>Код с этого слайда (копировать)</summary>

C++ · фрагмент

```cpp
// v содержит два объекта: A и B.
const auto old_capacity = v.capacity();
try {
    // Новый буфер обязателен.
    v.reserve(old_capacity + 1);
} catch (const std::exception& e) {
    std::cout << e.what() << '\n';
}
// Сравниваем счётчики moves и copies.
```

</details>

![47. Объявить контракт шаблонной функции](images/seminar/47.svg)

Код для разбора: [`examples/12-conditional-noexcept.cpp`](examples/12-conditional-noexcept.cpp)

![48. Два значения одного слова noexcept](images/seminar/48.svg)

Код для разбора: [`examples/12-conditional-noexcept.cpp`](examples/12-conditional-noexcept.cpp)

<details>
<summary>Код с этого слайда (копировать)</summary>

examples/12-conditional-noexcept.cpp

```cpp
template<class T>
T Make() noexcept(noexcept(T{})) {
    return T{};
}
```

</details>

## 04 · Безопасность

![49. Конструктор не завершился](images/seminar/49.svg)

Код для разбора: [`examples/13-throw-constructor.cpp`](examples/13-throw-constructor.cpp)

![50. Уничтожаются только завершённые подобъекты](images/seminar/50.svg)

Код для разбора: [`examples/13-throw-constructor.cpp`](examples/13-throw-constructor.cpp)

<details>
<summary>Код с этого слайда (копировать)</summary>

examples/13-throw-constructor.cpp · существенное

```cpp
struct ThrowHolder {
    Holder inside{"ThrowHolder.inside"};

    ThrowHolder() {
        throw std::runtime_error(
            "construction failed");
    }
};

struct Pair {
    Holder first{"Pair.first"};
    ThrowHolder second;
    Holder third{"Pair.third"};
};
```

</details>

![51. Деструктор сам сообщает об ошибке](images/seminar/51.svg)

Код для разбора: [`examples/14-bad-destructor.cpp`](examples/14-bad-destructor.cpp)

![52. Исключение из деструктора при раскрутке → terminate](images/seminar/52.svg)

Код для разбора: [`examples/14-bad-destructor.cpp`](examples/14-bad-destructor.cpp)

<details>
<summary>Код с этого слайда (копировать)</summary>

Намеренно ошибочный дизайн · examples/14-bad-destructor.cpp

```cpp
~Holder() noexcept(false) {
    throw std::runtime_error("cleanup failed");
}
```

</details>

![53. Изменить заказ, не испортив его](images/seminar/53.svg)

Код для разбора: [`examples/15-guarantees.cpp`](examples/15-guarantees.cpp)

![54. Basic guarantee: состояние остаётся допустимым](images/seminar/54.svg)

Код для разбора: [`examples/15-guarantees.cpp`](examples/15-guarantees.cpp)

<details>
<summary>Код с этого слайда (копировать)</summary>

C++ · фрагмент

```cpp
void UpdateBasic(Order& order, bool fail) {
    order.quantity = 2;
    // Исходный объект уже изменён.
    if (fail) {
        throw std::runtime_error(
            "cannot update name");
    }
    order.name = "new";
}
```

</details>

![55. Strong guarantee: подготовка и фиксация](images/seminar/55.svg)

Код для разбора: [`examples/15-guarantees.cpp`](examples/15-guarantees.cpp)

<details>
<summary>Код с этого слайда (копировать)</summary>

C++ · фрагмент

```cpp
void Order::Swap(Order& other) noexcept {
    name.swap(other.name); // обычный allocator
    std::swap(quantity, other.quantity);
}

void UpdateStrong(Order& order, bool fail) {
    // Оригинал пока не трогаем.
    Order draft = order;
    UpdateBasic(draft, fail);

    // Все бросающие операции позади.
    order.Swap(draft); // noexcept
}
```

</details>

![56. Три разных гарантии операции](images/seminar/56.svg)

Код для разбора: [`examples/15-guarantees.cpp`](examples/15-guarantees.cpp)

## 05 · Стоимость

![57. Сравнить стоимость двух механизмов](images/seminar/57.svg)

Код для разбора: [`examples/16-performance.cpp`](examples/16-performance.cpp)

![58. Обычный путь и путь ошибки стоят по-разному](images/seminar/58.svg)

Код для разбора: [`examples/16-performance.cpp`](examples/16-performance.cpp)

<details>
<summary>Код с этого слайда (копировать)</summary>

Код возврата

```cpp
int WithCode(int input) noexcept {
    if (input < 0) {
        return -1;
    }
    return input + 1;
}
```

Исключение

```cpp
int WithThrow(int input) {
    if (input < 0) {
        throw std::runtime_error("bad input");
    }
    return input + 1;
}
```

</details>

## 06 · Тип результата

![59. Ожидаемый отказ — часть результата](images/seminar/59.svg)

Код для разбора: [`examples/17-error-values.cpp`](examples/17-error-values.cpp)

![60. Тип результата может описывать ошибку](images/seminar/60.svg)

Код для разбора: [`examples/17-error-values.cpp`](examples/17-error-values.cpp)

![61. Parse возвращает значение либо причину ошибки](images/seminar/61.svg)

Код для разбора: [`examples/17-error-values.cpp`](examples/17-error-values.cpp)

<details>
<summary>Код с этого слайда (копировать)</summary>

Тип результата

```cpp
enum class Error {
    Invalid,
    OutOfRange
};

using Result =
    std::variant<int, Error>;
```

examples/17-error-values.cpp

```cpp
Result Parse(std::string_view text) {
    if (text.empty()) {
        return Error::Invalid;
    }
    int value{};
    auto [end, ec] = std::from_chars(
        text.data(), text.data() + text.size(), value);
    if (ec == std::errc::result_out_of_range) {
        return Error::OutOfRange;
    }
    if (ec != std::errc{} || end != text.data() + text.size()) {
        return Error::Invalid;
    }
    return value;
}
```

</details>

![62. Вызывающий код различает два исхода](images/seminar/62.svg)

Код для разбора: [`examples/17-error-values.cpp`](examples/17-error-values.cpp)

<details>
<summary>Код с этого слайда (копировать)</summary>

C++ · фрагмент

```cpp
const auto result = Parse("42");
if (const auto* n = std::get_if<int>(&result)) {
    std::cout << *n << '\n';
} else {
    // Здесь хранится причина ошибки.
    auto error = std::get<Error>(result);
    std::cout << (error == Error::Invalid
        ? "invalid" : "out of range") << '\n';
}
```

</details>

![63. Ошибка, ресурсы и состояние — разные задачи](images/seminar/63.svg)
