#!/bin/bash
# capitulo.sh "Titulo" modulo procesos [espera]: genera un capitulo entero cuando exista la marca `espera`.
cd "$(dirname "$0")"
[ -n "$4" ] && until [ -e "salida/listos/$4" ]; do sleep 15; done
IDS=$(python -c "
import re,sys; t=open('enemigos/$2.py',encoding='utf8').read(); r=re.findall(r\"^(?:alta|fiera4)\('(\w+)'\",t,re.M)
if '$2'=='finales': r+=['persistencia_fase%d'%i for i in range(1,8)]
sys.stdout.write(' '.join(r))")
python crear.py $IDS --procesos $3 --titulo "$1" 2>&1; R=$?; touch "salida/listos/$2"; exit $R
