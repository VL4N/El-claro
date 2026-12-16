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
