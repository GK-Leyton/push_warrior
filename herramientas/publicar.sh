#!/bin/bash
# publicar.sh "mensaje" carpeta_del_repo archivo=nombre_en_repo ...  Sube a push_warrior_assets sin descargar el resto.
set -e
R=C:/push_warrior_assets_tmp/repo; M="$1"; D="$2"; shift 2
git -C $R fetch -q origin; [ "$(git -C $R rev-parse HEAD)" = "$(git -C $R rev-parse origin/main)" ] || { echo "el repo cambio: actualizar antes"; exit 1; }
git -C $R diff --cached --quiet || { echo "hay algo a medio subir"; exit 1; }
for x in "$@"; do h=$(git -C $R hash-object -w --no-filters "$(cygpath -m "$(realpath "${x%%=*}")")"); git -C $R update-index --add --cacheinfo 100644,$h,"$D/${x#*=}"; done
git -C $R diff --cached --stat | tail -1
git -C $R -c user.name="$(git -C C:/push_warrior log -1 --format=%an)" -c user.email="$(git -C C:/push_warrior log -1 --format=%ae)" commit -q -m "$M"
timeout 900 git -C $R push -q origin HEAD:main; git -C $R status -sb | head -1
