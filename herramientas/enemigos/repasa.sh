#!/bin/bash
cd "$(dirname "$0")"; until [ -e salida/listos/finales ]; do sleep 20; done; python repasa.py "$@"
