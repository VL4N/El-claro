# El laberinto responde

Fase 4 de la ruta. El laberinto deja de ser un mapa que gira y pasa a ser un antagonista con comportamiento. Reacciona a cómo se juega, siempre igual, así que sus reacciones también se pueden aprender.

## Las tres reacciones

| Si el jugador... | El laberinto... | Cómo se nota |
|---|---|---|
| Pasa un giro entero sin mandar a nadie | **Se cierra.** Levanta un muro en el anillo que rodea a la ciudad. | Aviso sobre el tablero, línea en el registro, y la celda cambia a la vista. |
| Explora mucho en un giro (20 celdas nuevas, 30 en el tablero grande) | **Se abre.** Cae un muro en algún lugar que conecta dos pasillos. Pero se inquieta: el giro siguiente llega a los 45 segundos en vez de 60. | Aviso, registro, y la celda abierta aparece en el mapa aunque esté lejos. |
| Deja morir a un corredor dentro | **Se lo queda.** La celda donde cayó se vuelve muro. | Aviso y registro con el nombre. |

## Garantías

- La ciudad nunca queda aislada: un muro solo se levanta si todo lo que era alcanzable desde la ciudad lo sigue siendo, salvo esa celda.
- Nunca se levanta un muro sobre un corredor que esté fuera o caído.
- Las reacciones son deterministas para una semilla: la misma partida jugada igual reacciona igual.

## Relación con las facciones

Un giro sin salir tiene ahora dos costos: la balanza se inclina hacia quedarse y el laberinto se cierra. Explorar mucho tiene premio (un atajo) y costo (menos tiempo hasta el giro). Entre los dos extremos hay un ritmo de juego que no provoca ninguna reacción.

## Hallazgos que piden un rasgo

Para que elegir corredor sea una decisión, dos hallazgos nuevos, dibujados con borde grueso:

| Hallazgo | Letra | Quién puede | Qué da |
|---|---|---|---|
| Escombros pesados | P | Carga 4 o más (el fuerte, o alguien mejorado) | 4 materiales de una vez |
| Marca borrosa | B | Vista 2 (el de buen ojo, o alguien mejorado) | Cuenta como una marca |

El mapa trae exactamente las marcas claras necesarias y dos borrosas de reserva. Quien pierde al corredor de buen ojo se queda sin margen. La llave pide 6 materiales: dos viajes del fuerte a escombros pesados, o cuatro o más de cualquier otro.

Al elegir destino, el juego dice si el corredor elegido puede con ese hallazgo y cuánto tardarían los demás.
