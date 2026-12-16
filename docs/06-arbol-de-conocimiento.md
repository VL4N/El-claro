# Árbol de conocimiento

El conocimiento se gasta en una red de 21 nodos que nace del Claro, al estilo de los árboles pasivos de los juegos de rol de acción, pero chica: se lee entera en la pantalla de un teléfono. Reemplaza a la lista de nueve mejoras en tres columnas (sesiones 20 a 56), que a su vez había reemplazado a la sala de mapas por hipótesis.

## Cómo funciona

- **Se avanza por caminos.** Solo se puede aprender un nodo pegado al Claro o a otro que ya se tiene. Al empezar hay tres abiertos: Cuerdas, Faroles y Hachas, uno por rama.
- **Tres tamaños.** Chicos (1 de conocimiento), notables (2) y piedras clave (3). Las piedras clave están en la punta de cada rama, dan algo fuerte y cobran algo a cambio.
- **Tres ramas y tres puentes.** Corredores abajo a la izquierda, Cartografía arriba, Pueblo abajo a la derecha. Tres nodos chicos unen las ramas por fuera, así que se puede cruzar de una a otra sin volver al Claro.
- **De dónde sale el conocimiento.** De las marcas del laberinto (1 o 2), de los corredores que se retiran (1 por cada giro vivido), y 1 por cada giro del laberinto. Esto último es nuevo: antes una partida daba entre 6 y 8, y con una red de 36 puntos eso no alcanzaba ni para una rama.
- Aprenderlo todo cuesta 36. Una partida da entre 12 y 16. Hay que elegir.

## Los nodos

| Rama | Nodo | Tipo | Costo | Toca a | Efecto |
|---|---|---|---|---|---|
| Corredores | Cuerdas | chico | 1 | Claro, Mochilas, Ojo entrenado | Un corredor caído aguanta 15 segundos más. |
| Corredores | Mochilas | notable | 2 | Cuerdas, Paso firme, Andamios | Todos cargan 1 material más. Con carga 4 se mueven escombros pesados. |
| Corredores | Paso firme | notable | 2 | Mochilas, Exploradores natos | Todos caminan 1 celda más por segundo. |
| Corredores | Ojo entrenado | notable | 2 | Cuerdas, Morrales baratos, Relatos | Todos tienen al menos vista 2. |
| Corredores | Morrales baratos | chico | 1 | Ojo entrenado, Exploradores natos | Equipar a un corredor cuesta 2 materiales en vez de 3. |
| Corredores | **Exploradores natos** | clave | 3 | Paso firme, Morrales baratos | Todos ven 1 celda más lejos. Pero cada expedición cuesta 1 de comida más. |
| Cartografía | Faroles | chico | 1 | Claro, Registro de giros, Tiza | Desde el pueblo se ve un anillo más de laberinto. |
| Cartografía | Registro de giros | notable | 2 | Faroles, Lectura de corrientes, Relatos | Tras cada giro, flechas en el borde muestran qué líneas se movieron y hacia dónde. |
| Cartografía | Lectura de corrientes | notable | 2 | Registro, Presagio, Calma | Las flechas quedan fijas y dicen la regla de cada línea. |
| Cartografía | Tiza | chico | 1 | Faroles, Presagio, Acogida | Cada marca leída da 1 de conocimiento más. |
| Cartografía | Presagio | notable | 2 | Tiza, Lectura de corrientes, Calma | Diez segundos antes del giro se marcan las celdas conocidas que van a cambiar. |
| Cartografía | **Calma del laberinto** | clave | 3 | Lectura de corrientes, Presagio | El laberinto gira cada 75 segundos en vez de 60. Pero todo lo que llega con el giro tarda más: gente nueva, años, conocimiento. |
| Pueblo | Hachas | chico | 1 | Claro, Despensa, Curanderos | Talar un solar da 1 material más. |
| Pueblo | Despensa | notable | 2 | Hachas, Semillas, Acogida | Cada expedición cuesta 1 de comida menos (mínimo 1). |
| Pueblo | Semillas | chico | 1 | Despensa, Canteros | Con al menos un huerto, +1 de comida por periodo. |
| Pueblo | Curanderos | notable | 2 | Hachas, Vigías, Andamios | Los heridos se recuperan en la mitad de tiempo. |
| Pueblo | Vigías | notable | 2 | Curanderos, Canteros | Un corredor caído aguanta 30 segundos más. |
| Pueblo | **Canteros** | clave | 3 | Semillas, Vigías | Todos los edificios cuestan 1 material menos (mínimo 1). Pero la forja de la llave cuesta 2 más. |
| Puente | Relatos | chico | 1 | Ojo entrenado, Registro de giros | Un corredor que se retira deja 1 de conocimiento más. |
| Puente | Acogida | chico | 1 | Tiza, Despensa | Llega gente nueva con solo 1 de comida en la despensa, en vez de 3. |
| Puente | Andamios | chico | 1 | Curanderos, Mochilas | Cada obra con alguien trabajando avanza como si tuviera una persona más. |

## En la pantalla

La pestaña Árbol dibuja la red: círculos chicos y grandes, rombos para las piedras clave, un color por rama. Relleno es aprendido, borde de color es al alcance, gris es lejos. Se toca un nodo para leer qué da y abajo aparece el botón de aprender.

## En el código

`juego/motor.js`: `ARBOL` (cada nodo con `tipo`, `costo`, `x`, `y`, `vecinos`), `ARISTAS`, `RAIZ`, `alcanzable`, `puedeInvestigar`, `investigar`. Los efectos viven donde se usan: `ojoDe`, `ticksCaido`, `costoEnvio`, `costoEquipo`, `comidaParaLlegar`, `cicloDe`, `precio`. La prueba 15 de `juego/pruebas.mjs` revisa que la red sea simétrica, que solo se llegue por vecinos y lo que cobra cada piedra clave. `juego/index.html`: `pintarArbol`.

## Por qué un árbol y no hipótesis

La sala de mapas pedía armar una afirmación con dos menús y pagar por saber si era cierta: trabajo de detective en un juego en tiempo real, y opcional. En quince partidas el autor no la usó nunca. El árbol da lo mismo (entender el laberinto) como una compra con efecto a la vista. Las funciones de hipótesis se borraron; están en el historial de git.

## Pendiente de probar

- Si 1 de conocimiento por giro es mucho o poco.
- Si las tres piedras clave tientan o se ignoran.
- Si los nodos se tocan bien con el dedo.
