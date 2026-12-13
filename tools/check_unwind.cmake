# Проверяем не только успешный exit, но и полный порядок событий.
execute_process(COMMAND "${PROGRAM}" RESULT_VARIABLE result OUTPUT_VARIABLE actual)
set(expected [=[+ main.outer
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
]=])
string(REPLACE "\r\n" "\n" actual "${actual}")
if(NOT result EQUAL 0 OR NOT actual STREQUAL expected)
  message(FATAL_ERROR "Unexpected unwind trace (exit ${result}):\n${actual}")
endif()
