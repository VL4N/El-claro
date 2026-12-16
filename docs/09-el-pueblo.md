# El pueblo

El sistema para construir dentro del claro, la parte central del laberinto donde viven los corredores.

## La idea

El claro mide 3 por 3 celdas del laberinto, o sea 18 por 18 metros. Por dentro se divide en una cuadrícula más fina de **6 por 6 solares** de 3 metros. Los cuatro del centro son la plaza, con la hoguera donde se reúnen los corredores. En los otros 32 se edifica, y el jugador elige dónde va cada cosa.

El laberinto no cambia: el claro sigue ocupando las mismas 3 por 3 celdas, así que ningún patrón de giro ni regla de mapa se toca. El pueblo es una capa de detalle dentro de esas nueve celdas.

## Un claro lleno de árboles

La partida empieza con el claro cubierto de bosque: 28 de los 32 solares tienen árboles y solo cuatro están despejados, uno por cada lado de la plaza. Para edificar en un solar con árboles primero hay que **despejarlo**.

- Despejar no cuesta materiales, cuesta tiempo, y **da materiales**.
- **Árboles** (22 solares): 18 segundos de trabajo de una persona, dan 1 material.
- **Piedras** (6 solares, en las esquinas y dos bordes): 30 segundos, dan 3 materiales.
- Trabajan los adultos y ancianos que están en el pueblo, hasta dos a la vez: con dos o más el tiempo baja a la mitad. Si todos salieron al laberinto, queda detenido. Los niños no trabajan.
- Se despeja un solar por vez. Se toca un solar con árboles en la pestaña Pueblo.

Motivo: que el jugador sienta que le gana terreno al bosque, y que mandar a todos afuera tenga un costo en casa.

## El bosque se acaba: vivero, plantar y la leña

Los árboles del claro no vuelven solos. Son 22 solares, y cada uno que se tala es uno menos.

- **La hoguera necesita leña.** Mientras quede al menos un solar con árboles crecidos, se alimenta de ramas y no cuesta nada. Sin ninguno, en cada giro quema 1 material.
- **Sin árboles ni materiales, la hoguera se apaga.** Esa noche el pueblo queda a oscuras (se ve en las dos vistas), no llega nadie aunque haya cama y comida, y la balanza se inclina 2 hacia quedarse.
- **Vivero** (3 materiales, desde campamento, uno solo). Habilita la herramienta «Plantar»: se toca un solar vacío y queda plantado. Plantar es gratis.
- **Lo plantado crece en 2 giros.** Mientras crece ocupa el solar y no cuenta como árbol. Después se tala como cualquier otro y da 1 material. Con «Desmontar» se puede arrancar antes; no da nada.
- El jugador decide cuánto del claro es bosque y cuánto es pueblo: los solares son los mismos 32.

Motivo: pedido del autor. Que talar todo sin pensar tenga un costo que se note.

## Crece de a poco

El pueblo pasa por tres etapas según cuántos edificios tiene, y cada etapa habilita edificios nuevos.

| Etapa | Edificios | Habilita |
|---|---|---|
| Campamento | 0 | Casa, huerto, vivero |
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
| Vivero | V | 3 | 1 | Campamento | Permite plantar árboles en solares vacíos |
| Forja | L | 6, 8 o 10 según el nivel | 1 | Aldea | Forja la llave de la salida |

Los costos son en materiales.

## Dónde importa el lugar

- **Un huerto con una casa pegada rinde más.** Pegada es arriba, abajo o a un lado, no en diagonal. Una casa puede cuidar varios huertos.
- **Los solares son limitados.** Son 32, hay que despejarlos y no se puede demoler todavía.

Es poco a propósito: la primera versión tiene que dejar claro que el lugar importa sin volverse un rompecabezas. Otras reglas de vecindad se suman cuando se vea cómo se juega esta.

## Oficios: el jugador reparte a la gente

El pueblo no trabaja solo. Cada persona que está en el claro hace lo que el jugador le dijo, como los aldeanos de un juego de estrategia. Se toca a la persona y se elige su oficio.

| Oficio | Qué hace | Tope |
|---|---|---|
| Libre | Espera en la plaza | — |
| Constructor | Levanta y desmonta edificios | Tres en la misma obra |
| Leñador | Tala y saca piedras del solar marcado | Tres a la vez |
| Hortelano | +1 de comida por periodo | Uno por huerto; los ancianos no necesitan huerto |

- Todos empiezan libres, y los que llegan también.
- **Cualquiera puede salir al laberinto**, tenga el oficio que tenga. Mientras está afuera su trabajo queda parado; al volver lo retoma. Ahí está la decisión: quién se queda a construir y quién sale a buscar la salida.
- Los niños no tienen oficio. Al envejecer, un corredor pasa a hortelano; se le puede dar otro.
- Si hay una obra o un solar marcado y nadie tiene el oficio, la pestaña Pueblo lo avisa en rojo.
- En la vista 3D cada uno camina a su puesto: la obra, el solar que se despeja o su huerto.

Motivo: pedido del autor, "que trabaje como lo guíe la persona en la partida".

## Las obras llevan tiempo

Nada aparece ni desaparece de golpe: lo hace la gente que está en el pueblo.

- **Levantar.** Se pagan los materiales al empezar. Cada edificio lleva su trabajo, en segundos de una persona: huerto y vivero 12, casa 16, atalaya 20, taller y enfermería 24, muralla y forja 32. Con dos personas en la obra, la mitad. El edificio no cuenta ni funciona hasta que termina.
- **Se ve como en un juego de estrategia.** Primero los cimientos: tierra removida, estacas y soga, con el acopio de materiales al lado. Hasta dos personas del pueblo caminan de la plaza al solar y trabajan ahí. Después las paredes suben dentro de un andamio que crece con ellas. Arriba, una barra de avance verde (naranja al desmontar). Al terminar sale el aviso «Casa lista». Los árboles que quedan entre la cámara y la obra se dibujan bajos para no taparla.
- **Vista del pueblo.** El botón ⌂ de la vista 3D acerca la cámara al claro para ver las obras; tocándolo otra vez vuelve a mostrar todo el laberinto.
- **Desmontar.** Con la herramienta «Desmontar» se toca un edificio. Deja de servir en el momento y se va desarmando, en la mitad del trabajo que llevó levantarlo. Al terminar el solar queda vacío y vuelven todos los materiales, también los de la mejora.
- **Mover.** No hay botón aparte: es desmontar y volver a levantar en otro solar. Cuesta tiempo, no materiales.
- Las obras se hacen de a una, en el orden en que se pidieron. Si además se está despejando un solar, una mano va a la obra y la otra a despejar; con una sola persona en casa, primero la obra.
- Desmontar la forja quita la llave; desmontar una casa no echa a nadie, pero deja de llegar gente si faltan camas.

Motivo: pedido del autor. Que mover no sea gratis ni instantáneo, y que se vea el trabajo.

## Día y noche

Anochece unos segundos antes de cada giro y amanece unos segundos después: el laberinto gira de noche. Es solo visual, no cambia reglas. La luz de la noche muestra cuánto creció el lugar:

| Etapa | De noche |
|---|---|
| Campamento | Solo la hoguera de la plaza, que de día arde más baja |
| Aldea | Antorchas en las esquinas de la plaza y un candil en cada edificio |
| Pueblo | Además, faroles en las cuatro puertas, y la luz llega más lejos |

En la vista de cuadrados el laberinto se oscurece y queda un círculo de luz alrededor del claro, más grande en cada etapa. El reloj muestra ☀ o ☾.

## Mejorar con materiales

- **Edificios.** Desde que el lugar es aldea, una casa o un huerto se mejora una vez por 3 materiales, tocándolo en la pestaña Pueblo. Casa grande: una cama más. Huerto con riego: +1 de comida por periodo.
- **Corredores.** A un adulto que está en el pueblo se lo equipa una vez por 3 materiales (morral y farol): carga 1 material más y ve 1 celda más lejos. Se suma a su rasgo y a las mejoras del árbol.

Hay un solo tipo de material: la madera y la piedra van a la misma cuenta. Separarlos queda pendiente hasta ver si hace falta.

## Las edades

Cada giro del laberinto es un año.

| Edad | Dura | Qué hace |
|---|---|---|
| Niño | 2 giros | No sale ni trabaja. Come como todos. Después es corredor |
| Adulto | 7 giros | Es corredor: sale al laberinto y trabaja en el pueblo |
| Anciano | el resto de la partida | No sale. Cuida la huerta (+1 de comida, o sea que se alimenta solo) y ayuda a despejar |

- Los tres primeros empiezan adultos con 0, 1 y 2 años encima, así no envejecen todos a la vez: se retiran en los giros 5, 6 y 7.
- Uno de cada tres que llega es niño.
- Al retirarse, un corredor deja 1 de conocimiento: cuenta lo que aprendió.
- Un corredor que está fuera cuando le toca envejecer se retira en el primer giro que lo encuentre en casa.
- **Si solo quedan ancianos, la partida se pierde:** nadie puede salir. Por eso hace falta que siga llegando gente.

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
- **Vista 3D:** los ocho edificios usan modelos hechos en Blender, a media escala porque un solar es media celda. La muralla además rodea el claro con una puerta en cada lado. Los corredores que están en el pueblo se ven en corro alrededor de la hoguera.

## En el código

- `juego/motor.js`, sección "el pueblo": `EDIFICIOS`, `ETAPAS`, `etapa`, `puedeEdificar`, `edificar`, `capacidad`, `consumo`, `huertosCuidados`, `bosqueInicial`, `puedeTalar`, `talar`, `trabajoDe`, `llegar`, `envejecer`, `edadDe`, `puedeSalir`, `mejorar`, `equipar`, `desmontar`, `enObra`, `listos`, `OFICIOS`, `asignar`, `oficioDe`, `conOficio`, `hortelanos`, `trabajoObra`, `avanceObra`, `obreros`, `plantar`, `puedePlantar`, `esBrote`, `arbolesCrecidos`. El campo `sinFuego` dice si la hoguera está apagada. Un edificio en obra lleva `obra: { tipo: "levantar" | "desmontar", hecho }`. El estado guarda `pueblo`, una lista de `{ tipo, x, y }`; `bosque`, los solares con árboles; y `tala`, el solar que se está despejando.
- Los campos de siempre (`huertos`, `taller`, `enfermeria`, `llave`) se mantienen al día a partir de esa lista, así el resto del motor no cambió. `construir(s, tipo)` sigue existiendo: coloca en el primer solar libre.

## Pendiente

- Separar madera y piedra como recursos distintos, si un solo material se queda corto.
- Nacimientos dentro del pueblo, y que los vínculos (madre, hijo) coincidan con las edades.
- Más equipo y más niveles de edificio.
- Oficios dentro del pueblo para niños y ancianos.
- Etapas que se vean: empalizada, caminos, más luz en la plaza.
- Más reglas de vecindad, y habitantes que no sean corredores.
- Que de noche pase algo en las reglas (ver menos, algo que ronda el laberinto), si el día y la noche gustan.
- Un claro más grande en los niveles altos (ver bitácora, sesión de los oficios).
- Más oficios: cantero aparte del leñador, vigía, curandero.
