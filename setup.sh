#!/bin/bash
# macOS setup. First install KiCad 10 into /Applications and ngspice (brew install ngspice).
set -euo pipefail
cd "$(dirname "$0")"
[ -d .venv ] || python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
clang -O3 -march=native -ffp-contract=fast -shared -fPIC -w -o buck/core.dylib buck/core.c
# FastHenry is other people's work, so it is fetched here instead of being copied into this repo.
mkdir -p verify/outside
[ -d verify/outside/FastHenry2 ] || git clone https://github.com/ediloren/FastHenry2 verify/outside/FastHenry2
cd verify/outside/FastHenry2
git checkout -q 363e43ed57ad3b9affa11cba5a86624fad0edaa9
mkdir -p bin
cd src/fasthenry
make fasthenry CC=clang CFLAGS="-O2 -DFOUR -std=gnu89 -fcommon -w -Wno-error=implicit-function-declaration -Wno-error=implicit-int -Wno-error=int-conversion -Wno-error=incompatible-function-pointer-types -Wno-error=return-type"
