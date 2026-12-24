# Genera todos los capitulos, uno tras otro. Uso: bash tandas.sh [capitulo ...]
cd "$(dirname "$0")"
declare -A T=(
[1]="Pradera Esmeralda|slime goblin birdman lizardman tantun golem trex reaper dragon"
[2]="Tierras Salvajes|zombie steve fantasma hachi vanhellsing masterchief hojadevida elestrellado doom eduardo admin"
[3]="Tierras del Mito|madremonte hojarasquin mohan senorlaguna llorona silbon torocandela condoralmas patasola tunjo guardianeldorado madreculebras sombreron espiritumonserrate jaguarsolar bachue bochica serpientefinrio"
[4]="Bestiario|erizo arana murcielago chaman cangrejo duelista mimico nucleoigneo hidra golemescarcha corredorrelampago senorniebla reinacolmena titan alfamanada titantormenta"
[5]="Engranajes|arquerofantasma guardiantiempo elcasi pianista notaperdida relojero locomotora directorcirco minutotrece elmanana penultimoescalon espejo rostroprestado cambiaformas usurpador observador fotografo segundointento sombraheroe bibliotecario libro devorador carcelero sastre pereza tejedorexcusas insomne ojovacio laidea elqueobservaba"
[6]="La Grieta|leviatan reymascaras reymagma eclipse omega bufoncaos sacerdotecarmesi profecia entrenador corredor pesomundo oceanovertical pueblovacio reynoexistio aplausovacio coleccionista hombrecera lluvia ultimavela guardianpuerta puertadetras rompecabezas naufrago recaudador espaciopalabras pensamiento mariposa agujero ultimocapitulo archivo"
[7]="Colombia|mascahojas trovador alquimistasal mensajero damaindependencia heroinarevuelta barongrano doradoviviente constructorrieles guardiantesoro generalnieblas juezleyes senoresmeraldas oradorinfinito libertador caciqueoro virrey"
[8]="Bogota|musicoseptima grafitero perrocaliente tinto aguacero cuentero donfrio nieblacerros reypalomas semaforo trancon bibliotecarioluis capitolio sabana transmilenio rascacielos guardianmonserrate almabogota bacata"
[9]="Jefes finales|elfinal persistencia_fase1 persistencia_fase2 persistencia_fase3 persistencia_fase4 persistencia_fase5 persistencia_fase6 persistencia_fase7"
)
for c in "${@:-1 2 3 4 5 6 7 8 9}"; do for i in $c; do echo "== ${T[$i]%%|*}"; python crear.py ${T[$i]##*|} --titulo "${T[$i]%%|*}"; done; done
