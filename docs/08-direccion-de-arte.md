# Dirección de arte

Cómo es el mundo de El Claro. Se decide antes de modelar nada, porque un muro o una casa no se pueden diseñar sin saber en qué lugar van, a qué escala y de qué están hechos. Lo que hay aquí vale igual para la escena web y para un futuro salto a Unreal.

## Las tres decisiones del autor

| Pregunta | Decisión |
|---|---|
| ¿En qué mundo está El Claro? | **Ruinas antiguas.** La ciudad vive dentro de una construcción enorme y vieja, de piedra gastada y musgo. Más misterio que granja. |
| ¿De qué son los muros? | **Piedra tallada.** Sillares grandes y regulares, en hiladas. |
| ¿Qué tan grande es frente a una persona? | **Muros altos, pasillos anchos.** El laberinto impone y la gente se ve pequeña. |

## Qué implican

- **Nadie de El Claro construyó el laberinto.** Es anterior a ellos y mucho más grande. La ciudad es un asentamiento dentro de algo que no entienden. Encaja con las marcas de generaciones anteriores y con que el laberinto reaccione.
- **Dos materiales, dos edades.** Lo antiguo es piedra tallada, gris cálido, con musgo y grietas. Lo de la gente es reciente y pobre: madera, tela, techos de teja o paja, colores cálidos. El contraste dice quién vive ahí y quién no.
- **El musgo cuenta el tiempo.** Aparece en muros y losas al azar. En un modelo final puede concentrarse en lo que no se mueve nunca.

## Escala

| Cosa | Medida |
|---|---|
| Una celda | 6 metros de lado |
| Un muro | 8 metros de alto, con variación: ninguna pared mide igual |
| Una persona | 1,8 metros. Menos de un tercio de celda |
| Una casa de la ciudad | Unos 4 metros hasta el techo. La mitad de un muro |
| El tablero chico (15 por 15) | 90 metros de lado |
| El tablero grande (19 por 19) | 114 metros de lado |

Los muros tapan los pasillos vistos en diagonal: es el precio de la escala. Por eso la escena tiene un botón de **corte** que los baja, como en un plano, y la vista desde arriba. El corte es solo de dibujo.

## Las dos cámaras

Decidido por el autor para la versión de Unreal:

- **Desde arriba**, para dirigir la ciudad y a varios corredores a la vez.
- **Detrás de un corredor**, dentro del laberinto, con los muros a su altura real.

Consecuencias para los modelos: los muros no se recortan nunca en el modelo. Para la vista de cerca hacen falta versiones con más detalle que las de la web, y los edificios necesitan terminada la parte de atrás, que la cámara de la web no ve. Los corredores se ven en primer plano: llevan esqueleto desde el principio.

## Paleta de la escena

| Uso | Color |
|---|---|
| Piedra de los muros | `#9a9484` |
| Losas del suelo | `#b5ae9b` |
| Musgo | `#6f8050` |
| Lo no explorado: bruma | `#59604f` |
| Plaza de la ciudad | `#c9a55a` |

Los colores de los corredores y de las etiquetas de los hallazgos no cambian: son información de juego y tienen que leerse igual sobre cualquier fondo.

## Lista de objetos para modelar

Con esta dirección, lo que hay que hacer en Blender:

| Objeto | Notas |
|---|---|
| Tramo de muro | Sillares en hiladas, 6 m de ancho y 8 de alto. Dos o tres variantes de desgaste y remate roto |
| Losa de suelo | 6 por 6 m, con juntas. Variantes con musgo y con grietas |
| Arco de la salida | Del mismo material que los muros, más trabajado. Cerrado y abierto |
| Marca | Inscripción en una estela de piedra. La borrosa, gastada e inclinada |
| Escombros | Sillares caídos. Los pesados, un bloque entero |
| Casa | Madera y tela, pequeña frente al muro |
| Campo del huerto, taller, enfermería | En el estilo de la gente, no en el de las ruinas |
| Corredor (hecho) | Tres siluetas: fino, ancho, normal. La silueta dice el rasgo y el color de la ropa dice quién es. Animación de caminar, correr, cargar, caer y ser llevado |

## Qué está hecho y qué no

En la escena web ya están la escala, la paleta, los muros de altura variable con musgo, y texturas de piedra hechas por código. Los objetos siguen siendo formas simples. Nada de esto es arte final: es la maqueta que dice qué modelar.
