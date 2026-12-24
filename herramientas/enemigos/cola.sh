#!/bin/bash
# Genera capitulos completos, uno detras de otro.
cd "$(dirname "$0")"
while [ $# -gt 1 ]; do echo "== $1"; python crear.py $2 --procesos ${N:-6} --titulo "$1" 2>&1; shift 2; done
