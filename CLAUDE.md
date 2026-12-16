# El Claro

Juego de estrategia en tiempo real con pausa, para un jugador: una ciudad encerrada en un laberinto que gira. El autor es DIAF. Se juega en https://vl4n.github.io/El-claro/

## Para orientarse rápido

- `BITACORA.md`: qué se hizo y qué se decidió en cada sesión, con los motivos. Leer las últimas entradas antes de tocar nada.
- `docs/01` a `docs/09`: diseño. Lo más reciente es `08-direccion-de-arte.md` y `09-el-pueblo.md`.
- `juego/motor.js`: todas las reglas, lógica pura, sin pantalla. `juego/pruebas.mjs` las prueba: `node juego/pruebas.mjs`.
- `juego/index.html`: la interfaz, con dos vistas del mismo estado: cuadrados (2D) y escena 3D con Three.js.
- `arte/`: modelos hechos en Blender por script. Ver `arte/README.md`.

## Dónde está el proyecto

- La estrategia está implementada: niebla, patrones de giro, corredores con rasgos, facciones, árbol de conocimiento, cinco niveles.
- La vista 3D ya usa las ruinas modeladas en Blender (`juego/arte/`, ver `arte/README.md`). Los ocho edificios del pueblo también. Los corredores también, con esqueleto, animaciones y equipo (morral y farol). Dirección de arte decidida: ruinas antiguas de piedra tallada, muros de 8 m, una celda son 6 m.
- Los árboles, las rocas y las luces del claro (hoguera, antorcha, candil, farol) también. Todo lo que el juego dibuja en el pueblo tiene modelo.
- Meta a futuro del autor: un aspecto parecido a Manor Lords, posiblemente en Unreal Engine. El motor de reglas se portaría; los modelos `.glb` sirven igual.

## Blender

- Los scripts de `arte/blender/` usan Blender como módulo (`pip install bpy`) o un Blender instalado: `blender --background --python arte/blender/muro.py -- 1`.
- En una sesión que corra en la computadora del autor (Windows, "TecAtril") se puede usar su Blender directamente. Desde una sesión en la nube no se puede acceder a esa computadora.
- Cada script exporta un `.glb` a `arte/modelos/` y una vista previa a `arte/vistas/` con una persona de 1,8 m para la escala.

## Si hay más de una sesión trabajando

El autor usa una sesión en la nube y otra en su computadora, sobre este mismo repositorio. Antes de tocar nada: `git pull`, leer las entradas nuevas de `BITACORA.md` y mirar `git log` desde la última vez. Bajar los cambios no alcanza: hay que saber qué traen. `juego/index.html` es el archivo donde más se pisan.

## Convenciones

- Idioma: todo en español (documentos, commits, issues, código y comentarios).
- Autor de los commits: DIAF. No agregar líneas de coautoría ni de sesión al final de los mensajes de commit.
- Cada sesión de trabajo deja una entrada en `BITACORA.md` y un comentario en la issue #8 (Diario de desarrollo).
- El avance se sigue con las issues de fase (etiqueta `seguimiento`).
- Después de subir cambios a `juego/`, comprobar que la publicación en GitHub Pages terminó bien antes de decir que está publicado.
- No publicar una versión nueva mientras el autor está jugando sin avisarle: la página se recarga.
- El autor juega sobre todo desde el celular. Probar a 390 px de ancho.
