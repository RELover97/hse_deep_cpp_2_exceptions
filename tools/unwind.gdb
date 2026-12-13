# Запуск из корня: gdb -q -batch -x tools/unwind.gdb ./build/long_exception
# GNU GDB + libstdc++, сборка Debug. Не требует ручного continue.
set pagination off
set breakpoint pending on
catch throw
commands
    silent
    printf "\n=== THROW: active call stack ===\n"
    bt
    continue
end
break 'Holder::~Holder()'
commands
    silent
    printf "\n=== DESTRUCTOR ===\n"
    print this->name
    bt
    continue
end
catch catch
commands
    silent
    printf "\n=== HANDLER: remaining call stack ===\n"
    bt
    continue
end
run
