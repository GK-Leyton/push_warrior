#!/bin/bash
# Rehace la pagina de cada capitulo con las versiones ya corregidas.
cd "$(dirname "$0")"
python crear.py persistencia_fase7 --procesos 1 --versiones normal --titulo "Fase 7" 2>&1 | tail -3; rm -f salida/fase_7.html
p(){ ids=$(python -c "
import re,sys; t=open('enemigos/$2.py',encoding='utf8').read(); r=re.findall(r\"^(?:alta|fiera4)\('(\w+)'\",t,re.M)
if '$2'=='salvajes': r+=['elestrellado']
if '$2'=='finales': r+=['persistencia_fase%d'%i for i in range(1,8)]
sys.stdout.write(' '.join(r))"); python crear.py $ids --solo-pagina --titulo "$1" 2>&1 | tail -1; }
p "Tierras Salvajes" salvajes; p "Tierras del Mito" mitos; p "El Bestiario" bestias; p "Engranajes del Tiempo" engranes; p "La Grieta" grieta; p "Senderos de la Patria" patria; p "El Final" finales
