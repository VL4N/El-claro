# El Claro

Juego de estrategia por turnos. Administras una pequeña ciudad encerrada en el centro de un laberinto que cambia solo. Envías corredores a explorar, aprendes el patrón del laberinto y decides cuándo arriesgarlo todo para salir.

> Nombre provisional. "El Claro" es la ciudad; "El Muro" es el laberinto.

## Estado

Fase 3, "cada persona cuenta": prototipo jugable en el navegador, en `juego/`. Tiempo real con pausa, niebla de guerra, doce patrones de giro ocultos, sala de mapas por hipótesis, corredores con rasgo e historia, rescates, heridos, vínculos y dos facciones. La fase 1 pasó su puerta; la fase 2 espera pruebas con personas nuevas.

**Jugar:** cuando GitHub Pages esté activado, el juego vive en `https://vl4n.github.io/El-claro/`. Mientras tanto, se puede abrir `juego/index.html` sirviendo la carpeta con cualquier servidor estático.

**Instalar como aplicación:** abre el juego en el celular y elige "Agregar a pantalla de inicio" (Android: menú del navegador; iPhone: botón de compartir). Queda con icono, a pantalla completa y funciona sin conexión.

**Versión en un solo archivo:** `python3 juego/herramientas-empaquetar.py` genera `juego/el-claro.html` con el motor incrustado, para compartir o abrir sin servidor.

**Probar el motor:**

```
node juego/pruebas.mjs
```

El material de la fase está en [`fase-0/`](fase-0/):

- [`reglas.md`](fase-0/reglas.md): las reglas del prototipo en una página.
- [`tablero.html`](fase-0/tablero.html): los cinco estados del tablero, listos para imprimir. Ábrelo en el navegador e imprímelo.
- [`registro-de-partida.md`](fase-0/registro-de-partida.md): plantilla para anotar cada partida. La meta es juntar cinco.
- [`herramientas/`](fase-0/herramientas/): scripts para verificar que el tablero sea jugable y para regenerar el HTML.

## Documentos

- [docs/01-mapeo-del-juego.md](docs/01-mapeo-del-juego.md): concepto, pilares, sistemas y cómo se conectan entre sí.
- [docs/02-ruta-de-desarrollo.md](docs/02-ruta-de-desarrollo.md): fases, alcance de cada una, puertas de decisión y riesgos.
- [docs/03-biblioteca-de-reglas.md](docs/03-biblioteca-de-reglas.md): los doce patrones de giro del laberinto y cómo se aprenden.
- [docs/04-personas-y-facciones.md](docs/04-personas-y-facciones.md): rasgos, estados, rescates, vínculos, la balanza de facciones y sus eventos.
- [docs/05-el-laberinto-responde.md](docs/05-el-laberinto-responde.md): las tres reacciones del laberinto y los hallazgos que piden un rasgo.
- [docs/06-arbol-de-conocimiento.md](docs/06-arbol-de-conocimiento.md): las nueve mejoras que se compran con conocimiento.
- [docs/07-vista-3d.md](docs/07-vista-3d.md): la primera escena 3D, qué muestra, cómo está hecha y qué falta.
- [docs/08-direccion-de-arte.md](docs/08-direccion-de-arte.md): el mundo de El Claro, la escala en metros, la paleta y la lista de objetos a modelar.
- [docs/09-el-pueblo.md](docs/09-el-pueblo.md): el sistema para construir dentro del claro: solares, edificios y población.
- [docs/10-prueba-en-unreal.md](docs/10-prueba-en-unreal.md): cómo llevar una casa y un corredor a Unreal y qué mirar.

## Cómo seguir el avance

- **Fase actual y qué falta:** la issue abierta con etiqueta `seguimiento` de número más bajo, con su lista de entregables y sub-issues.
- **Qué se decidió y por qué:** [`BITACORA.md`](BITACORA.md), una entrada por sesión.
- **Diario corto:** la issue [Diario de desarrollo](../../issues/8), un comentario por sesión.
- **Hitos:** cada fase se cierra cerrando su issue con el resultado de la puerta de decisión escrito en ella. Las issues cerradas con etiqueta `seguimiento` son el historial de hitos.

## Pilares

1. El laberinto se aprende.
2. Cada persona cuenta.
3. Adentro y afuera se afectan.
4. La presión viene del reloj, no del enemigo.
