# Arte

Modelos 3D de El Claro, hechos en Blender por script. Siguen `docs/08-direccion-de-arte.md`.

- `blender/`: un script por objeto. Cada uno arma el modelo, lo exporta y saca una vista previa.
- `modelos/`: los archivos `.glb`, listos para la escena web y para importar en Unreal.
- `vistas/`: una imagen de cada modelo, con una persona de 1,8 m al lado para ver la escala.

- `texturas/`: piedra fotografiada, compartida por los modelos livianos.
- `prueba.html`: el tablero grande lleno de muros, para ver y medir fps.

## Cómo generar un modelo

Con Blender 5.3 instalado (o como módulo de Python, `pip install bpy`):

```
blender --background --python arte/blender/muro_liviano.py -- 1
```

El número es la semilla: cambia los sillares, qué falta en el remate y dónde hay musgo. En los demás guiones se pasa la variante o `todas`.

## Cómo medir

Servir la raíz del repositorio (`python -m http.server 8123`) y abrir `http://localhost:8123/arte/prueba.html`.
Opciones en la dirección: `zoom=3`, `centro=9,9` (celda), `relieve=pbr`, `phong` o `0`, `entorno=1` (reflejo del cielo), `rugosidad=0.5` (piedra húmeda), `sombras=0`, `nitidez=2`, `modo=cajas`.

## Estado

Piezas para el juego, con piedra fotografiada y tres imágenes por material (color, relieve, rugosidad):

| Objeto | Archivo | Triángulos |
|---|---|---|
| Muro de sillares, tres variantes (el juego usa la 1 y la 2) | `muro-liviano-1` a `3` | 2.000 a 2.200 |
| Muro de bloques gigantes | `muro-gigante` | 1.680 |
| Muro con zócalo y cornisa | `muro-cornisa` | 2.408 |
| Muro con nicho tallado | `muro-nicho` | 3.668 |
| Muro derrumbado | `muro-derrumbe` | 2.345 |
| Muro cubierto de musgo | `muro-musgo` | 2.036 |
| Muro bajo, para la vista de corte | `muro-bajo` | 886 |
| Suelo limpio, con musgo, hundido | `losa-liviana-limpia`, `-musgo`, `-hundida` | 32, 910, 958 |
| Suelo levantado, de tierra, tallado | `losa-liviana-levantada`, `-tierra`, `-tallada` | 752, 1.238, 440 |
| Marca clara y borrosa | `marca-liviana-*` | 628, 318 |
| Escombros: montón y pesado | `escombros-livianos-*` | 1.188, 440 |
| Arco de la salida | `arco-liviano` | 2.638 |
| Casas: dos aguas, con toldo, en punta | `casa-1` a `3` | 2.003, 1.736, 2.049 |
| Huerto, taller, enfermería | `huerto`, `taller`, `enfermeria` | 3.416, 3.657, 2.375 |
| Vivero | `vivero` | 3.472 |
| Atalaya, muralla, forja | `atalaya`, `muralla`, `forja` | 1.559, 3.238, 4.013 |
| Muro que rodea el claro | `muralla-tramo` | 1.274 |
| Árboles: encina, pino, joven | `arbol-1` a `3` | 331, 333, 190 |
| Tocón con leña, rocas | `tocon`, `roca-1`, `roca-2` | 266, 320, 320 |
| Luces: hoguera, antorcha, candil, farol | `hoguera`, `antorcha`, `candil`, `farol` | 542, 256, 176, 276 |

- El arco trae dos nodos, `Arco` y `Puerta`. Para abrirlo se baja la puerta 5,6 m.
- Las losas no se giran: el dibujo del suelo sigue de una celda a la otra. Las piedras sueltas siguen las juntas de la foto, anotadas en `FILAS` (`losa_liviana.py`): si se cambia la foto, hay que medirlas otra vez.

Los archivos `.glb` y los guiones sin "liviano" son la primera versión, con piedra por fórmulas.

## Los corredores

| Cuerpo | Archivo | Triángulos |
|---|---|---|
| Rápido, fuerte, buen ojo | `corredor-rapido`, `-fuerte`, `-ojo` | 6.344, 6.560, 6.799 |

- Los hace `corredores.py`. Con `-- exportar` escribe los tres `.gltf`; con el nombre de un movimiento (`correr`, `cargar`, `caer`…) dibuja una tira de seis cuadros en `vistas/mov-*.png`.
- **Esqueleto:** 17 huesos con los nombres del maniquí de Unreal (`pelvis`, `spine_01`, `thigh_l`…). El hueso `carga` sostiene la canasta: con escala 0 no se ve.
- **Movimientos:** `quieto`, `caminar`, `correr`, `cargar`, `esperar` (con la canasta), `caer`, `llevado` (al hombro de otro) y `anciano`. Son fórmulas, no grabaciones.
- **Color:** los materiales que empiezan con `prenda`, `piel` y `pelo` se tiñen. El juego pone en `prenda` el color del corredor.
- **Equipo:** morral y farol, en `equipo.py` (404 triángulos). Un solo modelo para los tres cuerpos, rígido, colgado del hueso `spine_03`. `LUZ` dice dónde brilla el farol. Con `-- vista` se ve sobre los tres.
- Niños y ancianos usan estos mismos cuerpos con otra escala, postura y pelo.

## El bosque

- `hojas.py` pinta `texturas/hojas.png`: un ramo de encina a la izquierda y una rama de pino a la derecha, con transparencia. `bosque.py` arma los modelos: con `-- vista` saca la vista previa y con `-- exportar` escribe los `.gltf`.
- Las hojas son planos con esa imagen. Sus normales son las de la copa entera: si se recalculan (Blender y Unreal lo ofrecen al importar), los planos se notan.
- El material `hojas` va con recorte por transparencia y a dos caras. En Unreal: modo *Masked* y *Two Sided*.

## Las luces

- Las hace `luces.py`, con `-- vista` o `-- exportar`. Van apagadas: la llama la pone el juego.
- `LLAMAS` dice en qué punto del modelo nace el fuego, en metros. `LUCES`, en `juego/index.html`, usa esos puntos con un pequeño ajuste de altura y agrega el tamaño de la llama.
- Cuándo aparece cada una: `docs/09-el-pueblo.md`, "Día y noche".

## Cómo llegan al juego

```
blender --background --python arte/blender/empaquetar_web.py
python arte/blender/empaquetar_corredores.py
python juego/herramientas-empaquetar.py
```

El primero junta los modelos y comprime las texturas en `juego/arte/`. Hay que correrlo cada vez que cambia una pieza. El juego los carga al abrir la vista 3D; si no puede, usa formas simples.

## Versión detallada, para Unreal

- `muro_detallado.py` es la primera pieza: 560.854 triángulos, contra unos 2.000 del liviano. Las fracturas, grietas y bordes gastados son geometría. Comparación en `vistas/muro-antes-despues.jpg`. Se exporta con `muros_detallados.py -- exportar 1` (o `2`, `3`), que le agrega la hierba nueva.
- `-- exportar 1` escribe `modelos/unreal/muro-detallado-1.gltf`. Pesa 21 MB, por eso esa carpeta no se sube a git: se vuelve a generar con el script. **No va en el juego web.**
- El alfa del color de vértice dice cuánto musgo hay. Importado sin más, se ve solo la piedra: en Unreal hay que armar un material que mezcle las fotos `piedra` y `musgo` con ese alfa, como `material_mezcla`.
- `casas_detalladas.py` hace las tres casas: `-- vista 1` y `-- cerca 1` sacan una vista cada una, `-- exportar 1` saca las dos y escribe `modelos/unreal/casa-detallada-1.gltf`. La forma sigue saliendo de `casas.py`; ahí se cambia una medida y cambia en las dos versiones.
- En las casas el alfa mezcla la segunda foto de cada material: musgo en `piedra`, `madera` y `paja`; cal en `barro`.
- `edificios_detallados.py` hace los demás: `-- exportar huerto`, y lo mismo con `taller`, `enfermeria`, `atalaya`, `muralla`, `muralla-tramo` y `forja`. La forma sale de `edificios.py` y `pueblo.py`. Van a tamaño completo: el juego web los achica a la mitad, salvo el tramo.
- El material `hierro` (yunques, martillos, lanzas) es metálico y no lleva foto.
- `telas_y_maderas.py` pinta las texturas `roble`, `testa` (el corte del tronco) y `lino`. `telas.py` hace toldos, banderas, mantas y túnica: la caída sale de la física de Blender, ya quieta en el modelo. Si en Unreal se quieren banderas que se muevan, hay que ponerles tela allá.
- En la versión detallada, el material `madera` usa `roble`, no `weathered_planks`. El color de cada viga, la pudrición y el óxido van en el vértice; los cantos rotos y los clavos son geometría.
- `muros_detallados.py` hace los demás muros y lo que los acompaña: `-- exportar nicho`, y lo mismo con `gigante`, `cornisa`, `derrumbe`, `musgo`, `bajo`, `arco`, `monton`, `pesado`, `marca-clara` y `marca-borrosa`. El arco trae dos nodos, `Arco` y `Puerta`, igual que el liviano: para abrirlo se baja la puerta 5,6 m.
- Con `-2` al final sale la segunda versión, con otras piedras y otro desgaste: `-- exportar nicho-2`. Vale para todos menos el arco y las marcas. En los suelos hay hasta `limpia-4`, y una segunda de `musgo`, `hundida`, `levantada` y `tierra`.
- `piedras.py` hace la piedra suelta partida, la de los escombros y el cascote.
- `bosque_detallado.py` hace la naturaleza: `-- exportar encina`, y lo mismo con `pino`, `joven`, `tocon`, `roca-1` a `roca-3` y `mata-1` a `mata-3`. Los árboles tienen un segundo ejemplar con `-2`. El material `follaje` va en Unreal como *Two Sided Foliage*, para que la luz atraviese las hojas.
- La hierba de todas las piezas sale de `mata()`, en `casas_detalladas.py`.
- `luces_detalladas.py` hace `hoguera`, `antorcha`, `candil` y `farol`; `vivero_detallado.py`, el vivero. Las luces van sin llama: en Unreal, partículas y una luz puntual en el punto que dice `LLAMAS`, en `luces.py`. El material `brasa` es emisivo; su brillo se sube o se apaga en el material.
- `efectos.py` dibuja la muestra de luz (`vistas/efecto-*.png`). Primero `-- armar escena.blend` y después `-- todo escena.blend`. Los modelos solo llevan el color, el relieve y la rugosidad; el resto se activa en Unreal: reflejos con *Lumen*, brillo con *Bloom*, rayos de luz con *Exponential Height Fog* y *Volumetric Fog*, y color con un *Post Process Volume*.
- `pasillo.py` arma un pedazo de laberinto con lo exportado (`-- adentro` o `-- arriba`) y muestra la regla para repartir las piezas: ninguna se repite a dos celdas o menos, los muros se giran al azar en cuatro posiciones y los suelos no se giran.
- `losa_detallada.py` hace los seis suelos: `-- exportar hundida`, y lo mismo con `limpia`, `musgo`, `levantada`, `tierra` y `tallada`. No girar las celdas: las piedras del borde son iguales en todas y así empalman.
- `espantapajaros.py` hace el espantapájaros del huerto: cabeza, sombrero y ropa.
- `plantas.py` hace los repollos y las tomateras. El material `fruto` es liso y toma su color del vértice.
- La paja y los hilos sueltos son hojas de una sola cara: en Unreal, material *Two Sided*. La paja trae normales propias (las del techo): al importar no hay que recalcularlas.
- `corredores_detallados.py` hace los corredores: `-- vista rapido`, `-- cerca rapido`, `-- correr rapido` (cualquier movimiento) y `-- exportar rapido`. Los nombres son `rapido`, `fuerte` y `ojo`. Usa las medidas, los huesos y los movimientos de `corredores.py`, y suma huesos en los dedos. La primera vez tarda más, porque calcula la caída de cada tela y hace los tres niveles; después los guarda en la carpeta temporal.
- `aligerar.py` hace los tres niveles de cada corredor: `-- exportar rapido`, `-- exportar@medio rapido` y `-- exportar@lejos rapido`. Se importan en Unreal como LOD 0, 1 y 2. Los topes de triángulos por pieza están en `TOPES`. La cara usa sus propias imágenes, `texturas/cara-rapido_*`.
- El archivo del corredor trae tres mallas con el mismo esqueleto: cuerpo vestido, equipo (morral, manta, vara y farol) y canasta. La canasta y el equipo se muestran u ocultan según lo que haga el corredor. `prenda`, `piel` y `pelo` llevan el tono en el material, para poder cambiarlo.
- `cuerpo_detallado.py` adapta a esas medidas un cuerpo humano realista de *Human Base Meshes*, de Blender Studio, licencia CC0. `fuentes/sacar_humano.py` lo sacó del paquete original y lo dejó en `fuentes/hombre.npz` y `fuentes/mujer.npz`.
- `obra_detallada.py` hace la obra: `-- exportar cimientos`, y lo mismo con `andamio`, `escalera`, `troncos`, `sillares`, `tablas`, `martillo` y `hacha`. Con `-2` sale otro ejemplar de los cimientos, el andamio y los montones. `-- conjunto 1` dibuja una casa en obra con todo puesto.
- El andamio va por tramos de 1,9 m que se apilan girados un cuarto de vuelta, como en `obra.py`. Los montones van a tamaño real.
- `martillo` y `hacha` tienen el origen en el agarre y el mango a lo largo de Y. Cuelgan del hueso `hand_r`, en el hueco de los dedos cerrados durante `trabajar`. `-- conjunto mano-fuerte` lo dibuja y muestra la matriz para ese corredor. El material `acero` (filo y boca del martillo) es metálico y no lleva foto.
- Con tanta geometría conviene activar Nanite. **Todavía no se probó en Unreal.**
- `empacar_prueba.py` (con Python común, sin Blender) junta en un `.zip` una casa, un corredor y el martillo para la primera prueba. Los pasos están en `docs/10-prueba-en-unreal.md`.

## En curso: la obra

`obra.py` ya exporta cimientos, tramo de andamio, escalera, tres montones de material, martillo y hacha. `corredores.py` tiene el movimiento `trabajar`. **Todavía no están en el juego.** Falta:

1. En `trabajar`, separar más el brazo derecho al levantarlo: el martillo del cuerpo rápido pasa pegado a la cara.
2. Exportar de nuevo `corredores.py`, y sumar las piezas `obra-*` a `empaquetar_web.py` y `martillo` y `hacha` a `empaquetar_corredores.py` (rígidas, como `equipo`, pero del hueso `hand_r`).
3. En `juego/index.html`, cambiar las cajas de la obra por los modelos: tramos de 1,9 m apilados hasta la altura de las paredes, girados un cuarto de vuelta cada uno, y sin andamio en el huerto. Usar `trabajar` en vez de la inclinación; hacha para talar, martillo para lo demás.
4. Probar a 390 px, medir y anotar en la bitácora.
