# El pueblo

El sistema para construir dentro del claro, la parte central del laberinto donde viven los corredores.

## La idea

El claro mide 3 por 3 celdas del laberinto, o sea 18 por 18 metros. Por dentro se divide en una cuadrícula más fina de **6 por 6 solares** de 3 metros. Los cuatro del centro son la plaza, con la hoguera donde se reúnen los corredores. En los otros 32 se edifica, y el jugador elige dónde va cada cosa.

El laberinto no cambia: el claro sigue ocupando las mismas 3 por 3 celdas, así que ningún patrón de giro ni regla de mapa se toca. El pueblo es una capa de detalle dentro de esas nueve celdas.

## Un claro lleno de árboles

La partida empieza con el claro cubierto de bosque: 28 de los 32 solares tienen árboles y solo cuatro están despejados, uno por cada lado de la plaza. Para edificar en un solar con árboles primero hay que **despejarlo**.

- Despejar no cuesta materiales, cuesta tiempo: 12 segundos de trabajo de una persona.
- Trabajan los que están en el pueblo, hasta dos a la vez. Con dos o más en casa un solar se despeja en 6 segundos; si todos salieron al laberinto, la tala queda detenida.
- Se despeja un solar por vez. Se toca un solar con árboles en la pestaña Pueblo.

Motivo: que el jugador sienta que le gana terreno al bosque, y que mandar a todos afuera tenga un costo en casa.

## Crece de a poco

El pueblo pasa por tres etapas según cuántos edificios tiene, y cada etapa habilita edificios nuevos.

| Etapa | Edificios | Habilita |
|---|---|---|
| Campamento | 0 | Casa, huerto |
| Aldea | 3 | Taller, enfermería, atalaya, forja |
| Pueblo | 6 | Muralla |

La forja se habilita en aldea para que la llave nunca quede lejos: con tres edificios ya se puede forjar.

## Edificios

| Edificio | Letra | Costo | Cuántos | Etapa | Efecto |
|---|---|---|---|---|---|
| Casa | C | 2 | 5 | Campamento | Una cama más. El pueblo empieza con tres camas |
| Huerto | H | 4 | 6 | Campamento | +2 de comida por periodo, y +1 más si tiene una casa pegada |
| Taller | T | 5 | 1 | Aldea | Los corredores caminan una celda más por segundo |
| Enfermería | E | 4 | 1 | Aldea | Los heridos se recuperan en la mitad de tiempo |
| Atalaya | A | 3 | 2 | Aldea | Desde el pueblo se ve un anillo más de laberinto |
| Muralla | M | 4 | 1 | Pueblo | El laberinto no puede cerrarse sobre el pueblo |
| Forja | L | 6, 8 o 10 según el nivel | 1 | Aldea | Forja la llave de la salida |

Los costos son en materiales.

## Dónde importa el lugar

- **Un huerto con una casa pegada rinde más.** Pegada es arriba, abajo o a un lado, no en diagonal. Una casa puede cuidar varios huertos.
- **Los solares son limitados.** Son 32, hay que despejarlos y no se puede demoler todavía.

Es poco a propósito: la primera versión tiene que dejar claro que el lugar importa sin volverse un rompecabezas. Otras reglas de vecindad se suman cuando se vea cómo se juega esta.

## Población: la gente llega sola

Los que viven en el claro están encerrados en el laberinto. El pueblo es su lugar seguro hasta que encuentren la salida, y de a poco aparece más gente perdida que llega desde los pasillos.

- El pueblo empieza con tres personas y tres camas.
- Cada casa suma una cama, hasta ocho personas.
- **En cada giro del laberinto llega una persona nueva** si hay una cama libre y al menos 3 de comida en la despensa. No cuesta nada: ya no se recluta.
- **Cada persona de más come.** El pueblo consume 2 de comida por periodo con tres personas, y 1 más por cada persona extra. Hacer casas sin huertos termina en hambre.
- El rasgo del que llega es al azar: rápido, fuerte, buen ojo o común.

## Relación con el resto

- **Facciones.** Huerto y enfermería inclinan hacia quedarse (−1 cada uno), la muralla más (−2). La atalaya inclina hacia salir (+1) y la forja también (+2). Casa y taller son neutros.
- **El laberinto responde.** Con muralla, un giro entero sin que nadie salga ya no levanta un muro pegado al pueblo. La balanza sí se sigue inclinando.
- **Árbol de conocimiento.** No cambia: se compra con conocimiento, no con materiales.

## Cómo se ve

- **Pestaña Pueblo:** arriba la etapa y cuánto falta para la siguiente. A la izquierda los 36 solares, con los árboles; a la derecha la lista de edificios, con candado los que todavía no se habilitan. Se elige un edificio y se toca un solar marcado, o se toca un solar con árboles para despejarlo.
- **Vista de cuadrados:** cada edificio es un cuadrito de color con su letra, dentro del claro.
- **Vista 3D:** casa, huerto, taller y enfermería usan los modelos hechos en Blender, a media escala porque un solar es media celda. Atalaya, muralla y forja todavía son formas simples: no tienen modelo. La muralla además rodea el claro con una puerta en cada lado. Los corredores que están en el pueblo se ven en corro alrededor de la hoguera.

## En el código

- `juego/motor.js`, sección "el pueblo": `EDIFICIOS`, `ETAPAS`, `etapa`, `puedeEdificar`, `edificar`, `capacidad`, `consumo`, `huertosCuidados`, `bosqueInicial`, `puedeTalar`, `talar`, `llegar`. El estado guarda `pueblo`, una lista de `{ tipo, x, y }`; `bosque`, los solares con árboles; y `tala`, el solar que se está despejando.
- Los campos de siempre (`huertos`, `taller`, `enfermeria`, `llave`) se mantienen al día a partir de esa lista, así el resto del motor no cambió. `construir(s, tipo)` sigue existiendo: coloca en el primer solar libre.

## Pendiente

- Que talar dé algo de materiales, si el arranque se siente lento.
- Habitantes que no salen al laberinto (niños, ancianos) y oficios dentro del pueblo.
- Etapas que se vean: empalizada, caminos, más luz en la plaza.
- Modelos de Blender para atalaya, muralla y forja.
- Demoler o mover un edificio.
- Más reglas de vecindad, y habitantes que no sean corredores.
- Que los edificios se vean levantarse en vez de aparecer.
