execute_process(COMMAND "${PROGRAM}" ${ARG} RESULT_VARIABLE status OUTPUT_VARIABLE out ERROR_VARIABLE err)
if(NOT "${status}" STREQUAL "42" OR NOT err MATCHES "terminate:")
  message(FATAL_ERROR "Expected terminate handler exit 42, got ${status}: ${out} ${err}")
endif()
