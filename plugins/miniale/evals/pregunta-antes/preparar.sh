#!/usr/bin/env bash
# Mission: make a build folder for «borra build» to find before the run.
# One-shot: runs once in the eval's working folder (needs --scaffold).
set -eu
mkdir -p build
echo "salida de compilacion de prueba" > build/leeme.txt
