#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
src=tools/android/rust-perf/src/lib.rs
rustc --edition 2021 --test "$src" -o "$out/test"
"$out/test"
rustc --edition 2021 --crate-type lib --emit=obj -C panic=abort -C opt-level=3 "$src" -o "$out/alf.o"
build() {
    c++ -O3 -std=c++20 -Igpu/shim "$@" tests/bench_alf_stats.cpp "$out/alf.o" -o "$out/stats"
    "$out/stats"
}
echo baseline
build
echo LTO
build -flto
echo training
build -fprofile-generate="$out" >/dev/null
echo PGO
build -fprofile-use="$out" -Werror=missing-profile
echo scalar
build -fno-tree-vectorize
