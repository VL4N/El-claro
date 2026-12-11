# Partidas de la fase 1

Registros copiados desde el juego (botón "Copiar registro de partidas"). Un archivo por tanda, con fecha y quién jugó.

- `2026-10-22-autor.json`: seis partidas del autor con la primera versión en tiempo real. Una derrota por comida (economía vieja) y cinco victorias, cuatro de ellas antes del tick 90: la salida era demasiado fácil de alcanzar. Llevó a sellar la salida hasta leer 4 marcas.
- `2026-10-22-autor-salida-sellada.json`: dos partidas del autor con la salida sellada. Dos victorias en los ticks 114 y 186 (antes: 47 a 88), con taller en ambas y sin corredores perdidos. La regla alargó la partida y le dio uso al taller. Todavía sin derrotas: muestra chica, se piden más partidas antes de tocar el balance.
- `2026-10-22-autor-niebla.json`: tres partidas del autor con niebla de guerra (primera versión de la fase 2). Tiempo agotado a los 360 ticks, victoria a los 297, derrota a los 72 por perder a los tres corredores, y una cuarta partida ganada a los 166 con taller. Por primera vez los resultados varían. La derrota rápida sugiere que la recomendación de raciones era optimista en zona desconocida; se agregó margen.
- `2026-12-11-autor-niveles.json`: tres partidas del autor con el menú de inicio, tomadas de capturas de la pantalla final (no del registro completo). Victorias en los niveles 1, 2 y 3 en 1:50, 3:19 y 4:38: la duración escala con el nivel. Sirvieron para encontrar dos errores: en el tablero grande "Volver" apuntaba a una celda equivocada, y un viaje que cruzaba la ciudad terminaba ahí y perdía las raciones.
