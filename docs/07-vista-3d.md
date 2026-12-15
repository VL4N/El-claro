# Vista 3D

Primera escena en tres dimensiones. Es una segunda forma de dibujar la misma partida: no cambia ninguna regla. El botón 3D de la cabecera alterna entre esta vista y la de cuadrados, y la elección se recuerda.

## Qué hay en la escena

| Elemento | Cómo se ve |
|---|---|
| Laberinto sin explorar | Un terreno liso del tamaño del tablero |
| Pasillo conocido | Losa clara. Se apaga si se vio antes del último giro |
| Muro | Bloque oscuro de casi una celda de alto |
| Ciudad | Plaza dorada de 3 por 3. En la fila sur, tres solares que muestran lo construido: el campo del huerto (H, con su número si hay más de uno), el taller con chimenea (T) y la enfermería blanca con cruz (E). Sin construir, son casas. La llave forjada (L) se ve en el centro |
| Escombros | Tres piedras pequeñas. Los pesados, un bloque grande y oscuro |
| Marca | Una losa azul de pie. La borrosa, más pálida e inclinada |
| Salida | Un arco. Gris sin la llave, verde con ella |
| Corredor | Figura de cuerpo y cabeza, cada una de su color, el mismo que en la vista de cuadrados y en su tarjeta. El fuerte es además más ancho y el rápido más fino. El elegido lleva un aro en el suelo. El caído, tumbado |
| Etiquetas | Sobre cada hallazgo flota un disco con su letra y color, los mismos que en la vista de cuadrados: M, P, K, B, S. Borde grueso en P y B. Siempre mira a la cámara y se ve aunque haya un muro delante |
| Destino y ruta | Un aro en el suelo y una línea hasta él para el elegido. Los demás corredores que están fuera llevan su ruta en su propio color |
| Rejilla y coordenadas | Lo no explorado tiene las celdas marcadas, y los bordes llevan letras y números, los mismos que nombra el registro |
| Inicial del corredor | Un disco con su inicial y su color sobre cada figura |
| Mapa pequeño | Abajo a la izquierda, todo el laberinto conocido en cuadrados, con los corredores y el recuadro de lo que mira la cámara. Tocar lleva ahí |
| Avisos | Cuenta atrás en los últimos 5 segundos antes del giro, y cuántas celdas cambiaron después |
| Celdas que cambiaron en el giro | Un marco naranja unos segundos |
| Cartografía | Conos en el borde que apuntan hacia donde va cada línea; esferas para las que van y vuelven |

## Cámara y manejo

Cámara de estrategia clásica, como la de Age of Empires: mira en diagonal desde arriba, con ángulo fijo y sin perspectiva. No gira.

- Arrastrar desplaza el mapa.
- Pellizcar o la rueda acercan y alejan.
- Un toque sin arrastrar elige la celda bajo el dedo, igual que en la vista de cuadrados.

- Los botones de la esquina acercan, alejan, vuelven a la ciudad, hacen que la cámara siga al corredor elegido, y el último cambia a mirar desde arriba: la cuadrícula de siempre, con volumen.
- Tocar la figura de un corredor lo elige. Con ratón, la celda bajo el cursor se resalta.
- Los muros miden media celda de alto para tapar poco, y un toque sobre la tapa de un muro cuenta como ese muro, no como la celda de atrás.
- En pantallas de 900 píxeles o más, el mapa ocupa la izquierda en grande y los paneles quedan a la derecha.

La primera versión tenía cámara libre que giraba. El autor la probó y se perdía con tanto giro, así que se fijó el ángulo.

## El giro se ve

Cuando el laberinto gira, las filas y columnas que se movieron arrancan desde donde estaban y se deslizan hasta su celda nueva en algo menos de un segundo. El motor no sabe nada de esto: el estado cambia de golpe, como siempre, y la vista dibuja la transición usando la lista de líneas movidas. Si el juego se pausa en ese instante, la animación se salta y se muestra el estado final.

## Cómo está hecha

- **Three.js r128**, incluido en el repositorio como `juego/three.min.js` (licencia MIT en `juego/three.LICENSE.txt`). Se carga solo cuando se activa la vista 3D. La versión de un solo archivo lo pide a una CDN.
- El código está en `juego/index.html`, en la sección "vista 3D". Lee el estado del motor (`s.conocido`, `s.corredores`, etc.) y no escribe en él: todas las órdenes pasan por `tocarCelda`, la misma función que usa la vista 2D.
- Suelo y muros son dos mallas instanciadas que se rehacen cuando cambia el estado, una vez por segundo de juego. Entre medio solo se mueven los corredores, interpolados.
- Los colores salen de las mismas variables de tema que la vista 2D, así que sigue el modo claro y oscuro.

## Qué falta

- Sombras, terreno con relieve y animación al caminar.
- Reemplazar las formas hechas por código por modelos de Blender.
- Decidir si el acabado final se hace aquí o en Unreal.
