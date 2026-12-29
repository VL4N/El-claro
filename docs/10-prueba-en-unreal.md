# Primera prueba en Unreal

Guía para llevar una casa, un corredor y el martillo a Unreal, y ver si funcionan antes de llevar el resto.

Los nombres de los menús salen de la documentación de Unreal 5.9, en inglés. En otra versión pueden cambiar un poco. **Estos pasos todavía no se probaron con nuestros modelos**: lo marcado con «por comprobar» es justo lo que hay que averiguar.

## Qué computadora hace falta

- Windows 11, 32 GB de memoria y una placa de video con 8 GB o más: es lo que recomienda Epic.
- Para la luz de Lumen: NVIDIA RTX serie 2000, AMD RX 6000, Intel Arc A, o más nueva.

## 1. Preparar los archivos

1. En la computadora de los modelos, correr `python arte/empacar_prueba.py`. Escribe `arte/modelos/unreal/prueba-unreal.zip`.
2. Copiar ese archivo a la otra computadora y descomprimirlo en una carpeta de ruta corta, sin tildes ni espacios. Por ejemplo, `C:\ElClaro`.
3. No mover nada de lugar adentro. Cada modelo busca sus imágenes en la carpeta `texturas`; si se lo mueve solo, entra sin ellas.

## 2. Crear el proyecto

1. Crear un proyecto de juego vacío (*Games > Blank*), con calidad máxima.
2. En el *Content Browser*, crear las carpetas `Casa`, `Corredor` y `Herramientas`.

## 3. La casa

1. Abrir la carpeta `Casa`, tocar *Import* y elegir `casa-detallada-1.gltf`.
2. En la ventana que se abre, revisar:

| Opción | Cómo va | Por qué |
|---|---|---|
| *Build Nanite* | activada | La casa tiene 762.634 triángulos |
| *Combine Static Meshes* | activada | Que la casa entre como una sola pieza |
| *Recompute Normals* | desactivada | La paja del techo trae sus propias normales |
| *Vertex Color Import Option* | *Replace* | Ahí viene el color de cada viga, el óxido y el desgaste |

3. Arrastrarla al nivel. Tiene que medir unos 573 × 502 × 451 cm (el último es el alto).

Si Nanite quedó apagado: clic derecho sobre la casa en el *Content Browser*, *Nanite > Enable*.

### Si la casa se ve pálida o toda del mismo tono

Por comprobar. La documentación no dice si el material importado usa el color de los vértices. Si no lo usa, hay que hacer un material por cada textura:

1. Crear un material y poner en él las tres imágenes: color (`_diff_`), relieve (`_nor_gl_`) y rugosidad (`_rough_`).
2. Agregar un nodo *Vertex Color* y un *Multiply*. Multiplicar la imagen de color por el **RGB** del vértice y conectarlo a *Base Color*.
3. De la imagen de rugosidad, conectar solo el canal verde (**G**) a *Roughness*.
4. Activar *Two Sided*.
5. Asignarlo a la casa en lugar del importado.

`hierro` no lleva imagen: es un color gris oscuro con *Metallic* en 1.

### El musgo y la cal

Al importar, la casa no muestra musgo ni cal, y eso es normal. El **alfa** del color de vértice dice dónde van. En el mismo material, un nodo *Lerp* mezcla las dos imágenes: la propia en *A*, la segunda en *B* y el alfa del vértice en *Alpha*.

- `piedra`, `madera` y `paja` se mezclan con `mossy_rock_*` (musgo).
- `barro` se mezcla con `clay_plaster_cal_diff_1k.jpg` (cal).

Conviene dejarlo para el final: primero hay que saber si lo básico funciona.

## 4. El corredor

1. En la carpeta `Corredor`, importar `corredor-detallado-fuerte.gltf`.
2. Revisar:

| Opción | Cómo va | Por qué |
|---|---|---|
| *Skeleton* | vacío | Que cree el esqueleto. Los otros niveles usan después ese mismo |
| *Import Animations* | activada | Trae nueve movimientos |
| *Combine Skeletal Meshes* | sin combinar | Cuerpo, equipo y canasta quedan sueltos, y la canasta se puede ocultar |
| *Recompute Normals* | desactivada | |
| *Vertex Color Import Option* | *Replace* | |

3. Tienen que aparecer un esqueleto, tres mallas (`corredor`, `equipo` y `canasta`) y nueve animaciones: `quieto`, `caminar`, `correr`, `cargar`, `caer`, `esperar`, `anciano`, `llevado` y `trabajar`.
4. Abrir `trabajar`, `correr` y `caer` y mirar los hombros, las axilas y las correas.
5. El cuerpo tiene que medir 184 cm de alto. El farol, arriba de la vara, llega a 213 cm.

En la versión 5.7 las tres mallas entran unidas; desde la 5.8 entran separadas si no se cambia nada. Si salió una sola, cambiar *Combine Skeletal Meshes* y volver a importar.

Para armarlo entero, crear un *Blueprint* de tipo *Actor* con el cuerpo como malla principal y, adentro de ella, el equipo y la canasta. Con *Set Leader Pose Component*, las dos siguen al cuerpo. La canasta solo se muestra al cargar.

## 5. Las tres distancias

| Nivel | Archivo | Triángulos en total |
|---|---|---|
| Cerca (LOD 0) | `corredor-detallado-fuerte.gltf` | 314.820 |
| Medio (LOD 1) | `corredor-detallado-fuerte-medio.gltf` | 77.719 |
| Lejos (LOD 2) | `corredor-detallado-fuerte-lejos.gltf` | 17.969 |

En el editor de la malla, sección *LOD Settings*, está la opción para importar un nivel desde un archivo. **Por comprobar:** la documentación solo muestra archivos FBX. Además, cada archivo nuestro trae tres mallas, y ahí se carga una por vez.

Si no acepta los `.gltf`, no hace falta insistir. Sirve anotarlo: se exportan de nuevo en FBX, separados por malla.

Otra opción para comparar es activar *Enable Nanite Support* en la malla del corredor. Con Nanite no se usan los tres niveles.

## 6. El martillo

1. En `Herramientas`, importar `martillo-detallado.gltf`. Mide 40 cm de largo.
2. Abrir el esqueleto del corredor, buscar el hueso `hand_r`, clic derecho y *Add Socket*. Llamarlo `herramienta`.
3. Clic derecho en el *socket*, *Add Preview Asset*, y elegir el martillo.
4. Poner la animación `trabajar` y mover el *socket* hasta que el mango quede dentro de los dedos cerrados. El origen del martillo está en el agarre, a unos 10 cm de la muñeca.

Tiene que quedar como en `vistas/obra-detallada-mano-fuerte.png`. Se ajusta a ojo porque Unreal usa otros ejes que Blender.

## 7. Qué mirar

Poner la casa y el corredor juntos y comparar con las imágenes de la carpeta `vistas`.

- [ ] El corredor pasa por la puerta y los tamaños se ven bien juntos.
- [ ] La casa y la ropa tienen sus colores, sin verse pálidas ni grises.
- [ ] Las grietas y las juntas se ven hundidas. Si parecen salir hacia afuera, el relieve está al revés: activar *Flip Green Channel* en las imágenes `_nor_gl_`.
- [ ] La paja del techo no se ve negra ni con huecos.
- [ ] La ropa no se abre en los hombros en ningún movimiento.
- [ ] Las correas siguen a la ropa y no se hunden.
- [ ] Los pies no se meten en el suelo.
- [ ] El martillo queda dentro de la mano durante todo el movimiento.

Para la fluidez, abrir la consola y escribir `stat unit`. Con *Frame* en 16,6 o menos, va a 60 cuadros por segundo. Probar con una casa y un corredor, y después con diez de cada uno.

## 8. Qué anotar

- Versión de Unreal y placa de video.
- Qué puntos de la lista fallaron, con una captura de cada uno.
- Los números de `stat unit` con uno y con diez.
- Si el color de los vértices entró solo y si los niveles se pudieron cargar.

Con eso se corrige lo que haga falta en los scripts y recién entonces se exporta todo lo demás.

## Fuentes

- [Opciones de importación](https://dev.epicgames.com/documentation/en-us/unreal-engine/interchange-import-reference-in-unreal-engine)
- [Requisitos de la computadora](https://dev.epicgames.com/documentation/en-us/unreal-engine/hardware-and-software-specifications-for-unreal-engine)
- [Nanite](https://dev.epicgames.com/documentation/en-us/unreal-engine/nanite-virtualized-geometry-in-unreal-engine)
- [Niveles de detalle de un personaje](https://dev.epicgames.com/documentation/unreal-engine/importing-skeletal-mesh-lods-using-fbx-in-unreal-engine)
- [Mallas separadas desde la 5.8](https://forums.unrealengine.com/t/ue-5-8-gltf-skinned-gltf-splits-into-several-skeletal-meshes-the-shipped-gltf-pipeline-preset-ships-do-not-combine-regression-from-5-7/2740512)
