# Árbol de conocimiento

El conocimiento que dan las marcas se gasta en un árbol de nueve mejoras en tres ramas. Reemplaza a la sala de mapas por hipótesis y a los botones de mejora por corredor, que en quince partidas del autor no se usaron nunca.

## Las mejoras

| Rama | Mejora | Costo | Pide | Efecto |
|---|---|---|---|---|
| Corredores | Mochilas | 2 | | Todos cargan 1 material más. Con carga 4 se pueden mover escombros pesados. |
| Corredores | Ojo entrenado | 2 | | Todos tienen vista 2: destapan más laberinto y leen marcas borrosas. |
| Corredores | Paso firme | 3 | Mochilas | Todos caminan 1 celda más por segundo. |
| Cartografía | Registro de giros | 1 | | Tras cada giro, flechas naranjas en el borde muestran qué filas y columnas se movieron y hacia dónde. El registro lo dice también en palabras. |
| Cartografía | Lectura de corrientes | 2 | Registro de giros | Las flechas quedan fijas y dicen la regla de cada línea: siempre igual, va y vuelve, o solo a veces. |
| Cartografía | Presagio | 3 | Lectura de corrientes | Diez segundos antes del giro, se marcan las celdas conocidas que van a cambiar. |
| Ciudad | Despensa | 1 | | Cada expedición cuesta 1 de comida menos (mínimo 1). |
| Ciudad | Curanderos | 2 | | Los heridos se recuperan en la mitad de tiempo. Se suma a la enfermería. |
| Ciudad | Vigías | 2 | | Un corredor caído aguanta 90 segundos en vez de 60. |

Comprarlo todo cuesta 18. Una partida da entre 6 y 8 de conocimiento (las marcas claras necesarias más dos borrosas), y el atajo también cuesta 2. Hay que elegir.

## Por qué un árbol y no hipótesis

La sala de mapas pedía armar una afirmación con dos menús y pagar por saber si era cierta: trabajo de detective en un juego en tiempo real, y opcional, porque se podía ganar sin entender el patrón. La rama de Cartografía da lo mismo de otra forma: entender el laberinto es algo que se investiga y después se ve en el tablero.

Lo que queda de la fase 2 sin cambios: la niebla, el patrón oculto distinto en cada partida, el historial de giros y las marcas que dan pistas en palabras.

## Qué pasó con el código anterior

Las funciones de hipótesis y la mejora por corredor se borraron del motor y de las pruebas cuando el autor confirmó el árbol. Están en el historial de git, en los commits anteriores a "Borrar la sala de mapas por hipótesis", por si alguna vez hace falta consultarlas.
