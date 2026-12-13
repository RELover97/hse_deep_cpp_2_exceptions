#!/usr/bin/env bash
set -euo pipefail
# ./run.sh examples/06-new-and-unwinding.cpp leak — намеренный leak (Linux + ASan/LSan)
source_file=${1:?usage: ./run.sh file.cpp [args...]}
shift
compiler=${CXX:-c++}
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
"$compiler" "$source_file" -std=c++20 -O0 -g -fsanitize=address,undefined -fno-omit-frame-pointer -o "$work/demo"
"$work/demo" "$@"
