# Arte

Modelos 3D de El Claro, hechos en Blender por script. Siguen `docs/08-direccion-de-arte.md`.

- `blender/`: un script por objeto. Cada uno arma el modelo, lo exporta y saca una vista previa.
- `modelos/`: los archivos `.glb`, listos para la escena web y para importar en Unreal.
- `vistas/`: una imagen de cada modelo, con una persona de 1,8 m al lado para ver la escala.

## Cómo generar un modelo

Hace falta Blender como módulo de Python (probado con la versión 5.3):

```
python3 -m venv blender-venv
blender-venv/bin/pip install bpy
blender-venv/bin/python arte/blender/muro.py 1
```

El número es la semilla: cambia qué sillares faltan y dónde hay musgo, para tener variantes del mismo muro.

## Estado

| Objeto | Estado |
|---|---|
| Tramo de muro | Primera versión. Sillares en hiladas con juntas alternadas, remate roto, musgo |
| Losa, arco de salida, marca, escombros | Pendiente |
| Casa, huerto, taller, enfermería | Pendiente |
| Corredor animado | Pendiente |

Los modelos todavía no se cargan en el juego: la escena usa formas hechas por código.
