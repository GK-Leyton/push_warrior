# Estándar de enemigos

Cada enemigo es un archivo corto en `enemigos/`. El motor pone la luz, los ojos, la boca,
la actuación, la exportación y los controles de calidad.

## Pasos

1. Mirar los GIF actuales y anotar lo que identifica al enemigo: silueta, colores, arma.
2. Copiar `enemigos/goblin.py` (con cuerpo) o `enemigos/slime.py` (sin huesos) y cambiar las piezas.
   El archivo se llama con letras, números y `_`; `ACTUAL` lleva el nombre de la carpeta en el repo de assets.
3. `python crear.py <enemigo> --borrador` hasta que la hoja se vea bien (segundos).
4. `python crear.py <enemigo>`: versión final, controles y `comparacion.html`.
5. Con el visto bueno, copiar `salida/<enemigo>/repo/` a `monstruos/<enemigo>/` del repo de assets.

Necesita Python con `numpy` y `pillow`. Con poca memoria libre, usar `--procesos 2`.

## Reglas fijas

| | |
|---|---|
| Lienzo | 512 × 512, 30 cuadros por segundo, suelo en y = 432 |
| Duración | espera 2,0 s · ataque 1,0 s · daño 0,6 s · muerte 1,7 s |
| Golpe del ataque | en el segundo 0,58 |
| Altura en reposo | entre 40 % y 80 % del lienzo |
| Peso | las cuatro animaciones, máximo 1200 KB |
| Sombra | nunca en la imagen: va en `ficha.json` y la dibuja la app |

- La espera se repite sin salto. Ataque y daño empiezan y terminan en la postura de espera.
- La muerte termina completamente desvanecida. Nada toca el borde del lienzo.
- Luz desde arriba a la izquierda y rebote claro abajo a la derecha (lo hace `material`).
- Sin contornos negros: las piezas se separan con la sombra de contacto.
- Cabeza y ojos grandes; el enojo se ve en los párpados.
- Lo que cuelga (orejas, cola, capa) se mueve tarde: usar `p['cola']`.

`crear.py` comprueba las medidas y termina con error si algo no cumple. El estilo se revisa a ojo.

## Piezas del motor

- Formas: `elipse`, `capsula` (brazos, cuernos), `poligono` (hojas, telas, placas), `funde` (une como plastilina).
- Materiales: `material(color, tipo)` con `piel`, `gel`, `tela`, `metal`, `hueso` o `piedra`.
- `L.dibuja(forma, material)` pinta de atrás hacia delante. `L.pieza(...)` devuelve la capa para
  añadirle `.ojo`, `.boca`, `.mezcla`, y luego `L.pon(capa)`.
- `pose(anim, t)`: actuación estándar. `golpe` va de -1 (carga) a +1 (impacto).
- `L.estela` y `L.particulas(gotas(...))` para armas y golpes. Si una animación lleva
  partes translúcidas, nombrarla en `ALFA_FINA` para que no salgan escalones.

## Formato en el repo de assets

    monstruos/<enemigo>/portada.png
    monstruos/<enemigo>/animaciones/{idle,attack,damage,death}.webp
    monstruos/<enemigo>/animaciones/ficha.json

Los GIF viejos se dejan: los usan las versiones anteriores de la app. La app nueva busca
`ficha.json` junto al GIF de espera; si no existe, sigue con los GIF. No hay que tocar Firestore.

`sombra` trae por cuadro `[centro x, radio x, radio y, opacidad]`, en fracciones del lienzo.

## Versiones, catálogos y tandas

- **Tres versiones de un solo dibujo.** `crear.py` genera la normal, `<id>_angel` y `<id>_evil`, que son las carpetas que usan los niveles. Las variantes recolorean el dibujo (`tinte` en `motor.py`) y añaden alas y aureola, o cuernos y brasas (`partes.py`). `L.ancla(cabeza, espalda, radio, ala)` dice dónde van.
- **Catálogos.** Los enemigos nuevos se describen en `enemigos/cat_*.py` con `alta('id', 'Nombre', ...)`. `cuerpos.py` trae `persona` (gente, espíritus, brutos) y `cosa` (objetos con cara). Un enemigo especial pasa su propia función `dibuja`.
- **Diseño propio siempre.** Ningún enemigo copia un personaje de otro juego, película o marca: nombre, forma y colores de la casa.
- **Encaje automático.** `ajuste` calcula el zoom para que nada se corte y cuánto levantar al enemigo caído para que no se hunda.
- **Peso.** Si una versión pasa de 1200 KB, baja la calidad por pasos hasta caber.
- `python ver.py hoja.png id1 id2 ...`: vista rápida de varios enemigos.
- `bash tandas.sh 1 2 ...`: genera capítulos completos y una página de aprobación por capítulo en `salida/`.
