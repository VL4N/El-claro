# El pueblo

El sistema para construir dentro del claro, la parte central del laberinto donde viven los corredores.

## La idea

El claro mide 3 por 3 celdas del laberinto, o sea 18 por 18 metros. Por dentro se divide en una cuadrícula más fina de **6 por 6 solares** de 3 metros. Los cuatro del centro son la plaza, con la hoguera donde se reúnen los corredores. En los otros 32 se edifica, y el jugador elige dónde va cada cosa.

El laberinto no cambia: el claro sigue ocupando las mismas 3 por 3 celdas, así que ningún patrón de giro ni regla de mapa se toca. El pueblo es una capa de detalle dentro de esas nueve celdas.

## Edificios

| Edificio | Letra | Costo | Cuántos | Efecto |
|---|---|---|---|---|
| Casa | C | 2 | 4 | Una cama más. El pueblo empieza con cuatro camas |
| Huerto | H | 4 | 6 | +2 de comida por periodo, y +1 más si tiene una casa pegada |
| Taller | T | 5 | 1 | Los corredores caminan una celda más por segundo |
| Enfermería | E | 4 | 1 | Los heridos se recuperan en la mitad de tiempo |
| Atalaya | A | 3 | 2 | Desde el pueblo se ve un anillo más de laberinto |
| Muralla | M | 4 | 1 | El laberinto no puede cerrarse sobre el pueblo |
| Forja | L | 6, 8 o 10 según el nivel | 1 | Forja la llave de la salida |

Los costos son en materiales.

## Dónde importa el lugar

- **Un huerto con una casa pegada rinde más.** Pegada es arriba, abajo o a un lado, no en diagonal. Una casa puede cuidar varios huertos.
- **Los solares son limitados.** Son 32 y no se puede demoler todavía.

Es poco a propósito: la primera versión tiene que dejar claro que el lugar importa sin volverse un rompecabezas. Otras reglas de vecindad se suman cuando se vea cómo se juega esta.

## Población

- El pueblo empieza con tres corredores y cuatro camas.
- Cada casa suma una cama, hasta ocho.
- Reclutar cuesta 1 material y 2 de comida, y necesita una cama libre. Antes costaba 3 materiales; ahora el gasto fuerte está en la casa.

## Relación con el resto

- **Facciones.** Huerto y enfermería inclinan hacia quedarse (−1 cada uno), la muralla más (−2). La atalaya inclina hacia salir (+1) y la forja también (+2). Casa y taller son neutros.
- **El laberinto responde.** Con muralla, un giro entero sin que nadie salga ya no levanta un muro pegado al pueblo. La balanza sí se sigue inclinando.
- **Árbol de conocimiento.** No cambia: se compra con conocimiento, no con materiales.

## Cómo se ve

- **Pestaña Pueblo:** a la izquierda los 36 solares, a la derecha la lista de edificios. Se elige un edificio y se toca un solar marcado.
- **Vista de cuadrados:** cada edificio es un cuadrito de color con su letra, dentro del claro.
- **Vista 3D:** casa, huerto, taller y enfermería usan los modelos hechos en Blender, a media escala porque un solar es media celda. Atalaya, muralla y forja todavía son formas simples: no tienen modelo. La muralla además rodea el claro con una puerta en cada lado. Los corredores que están en el pueblo se ven en corro alrededor de la hoguera.

## En el código

- `juego/motor.js`, sección "el pueblo": `EDIFICIOS`, `puedeEdificar`, `edificar`, `capacidad`, `huertosCuidados`. El estado guarda `pueblo`, una lista de `{ tipo, x, y }`.
- Los campos de siempre (`huertos`, `taller`, `enfermeria`, `llave`) se mantienen al día a partir de esa lista, así el resto del motor no cambió. `construir(s, tipo)` sigue existiendo: coloca en el primer solar libre.

## Pendiente

- Modelos de Blender para atalaya, muralla y forja.
- Demoler o mover un edificio.
- Más reglas de vecindad, y habitantes que no sean corredores.
- Que los edificios se vean levantarse en vez de aparecer.
