# Bitácora

Registro ordenado de lo que se hizo y lo que se decidió, sesión por sesión. Es la fuente de verdad del avance: si algo no está aquí, no se decidió.

Cada entrada tiene tres partes: **hecho**, **decidido** y **siguiente**. Las decisiones llevan el motivo, porque dentro de tres meses nadie se va a acordar.

Seguimiento vivo en GitHub: [issues por fase](../../issues?q=label%3Aseguimiento) y el [diario de desarrollo](../../issues/8).

---

## 2026-12-11 · Sesión 26: tres niveles jugados y dos errores

**Hecho**

- El autor ganó en los niveles 1, 2 y 3: 1:50, 3:19 y 4:38. La duración escala con el nivel. Es la primera vez que alguien juega el tablero grande.
- Reportó dos errores, los dos confirmados y corregidos:
  1. **En el tablero grande, "Volver a la ciudad" mandaba al corredor a una celda equivocada.** La función que busca la celda de ciudad más cercana tenía las coordenadas del tablero chico escritas a mano. Afectaba también a la celda de salida y a la estimación de raciones en los niveles 3 a 5.
  2. **Un viaje cuya ruta cruzaba la ciudad terminaba ahí**, y las raciones del viaje completo se perdían.

**Decidido**

- **Las rutas no cruzan la ciudad salvo que el destino sea la ciudad.** Motivo: entrar termina el viaje, así que cruzarla nunca es lo que el jugador pidió.
- **Las raciones que sobran al volver regresan a la despensa.** Pedido del autor. Costo aceptado: salir con raciones de más ya no cuesta comida, solo la deja inmovilizada mientras dura el viaje. Si con esto dejan de caerse corredores, se revisa devolviendo solo una parte.
- **Con Despensa se devuelve una ración menos**, para que salir y entrar no fabrique comida.
- **Lección de proceso:** las pruebas del tablero grande no cubrían "volver". Se agregó una prueba que hace el ciclo completo de salir, volver y entrar en los dos tamaños.

---

## 2026-12-29 · Sesión 66: guía para la primera prueba en Unreal

**Hecho**
- Guía paso a paso en `docs/10-prueba-en-unreal.md`: qué importar, qué opciones marcar, cómo colgar el martillo y qué revisar. Sale de la documentación de Unreal 5.9.
- `arte/empacar_prueba.py` junta en un `.zip` los modelos, las texturas y las imágenes de referencia de esa prueba.

**Decidido**
- La primera prueba es con una casa, el fuerte y el martillo. Lo demás se lleva después de corregir lo que falle.
- El cuerpo, el equipo y la canasta entran como mallas separadas. Motivo: la canasta viene visible en todos los movimientos y hay que poder ocultarla.

**Falta o conviene saber**
- Los pasos no se probaron. Hay dos dudas: si Unreal aplica solo el color de los vértices y si acepta `.gltf` para los niveles de distancia.

**Siguiente**
- Hacer la prueba en una computadora con placa de video dedicada y anotar qué falla.

---

## 2026-12-29 · Sesión 65: la ropa de los corredores al moverse

**Hecho**
- Al levantar el brazo, la ropa se desgarraba en la axila en los tres corredores, y los tirantes se hundían en el pecho. Era más que lo anotado en la sesión 64. Corregido.
- Causa: cada punto de la ropa copiaba el movimiento de la piel más cercana, y junto a la axila esa piel podía ser la del brazo o la del torso. Ahora cada prenda usa los pesos de la parte del cuerpo de la que salió.
- Las correas y los tirantes siguen a la tela que tienen debajo. Cada hebilla se mueve entera, sin doblarse.
- Quitado el forro interior de las telas y del chaleco: al bajar los triángulos asomaba como manchas oscuras. Los materiales ya se ven de los dos lados.
- Exportados de nuevo los tres corredores, en sus tres niveles, con los mismos límites de triángulos.

**Decidido**
- Al trabajar, los brazos van 8 grados más abiertos. El ojo levanta menos el codo y lo abre más: con el movimiento anterior la manga atravesaba la capa.

**Falta o conviene saber**
- Con el brazo pegado al cuerpo, la manga del fuerte todavía se apoya contra el chaleco y se cruza un poco con él. Se ve como un pliegue.
- En el nivel medio, visto de muy cerca, quedan puntitos de camisa en el hombro del rápido. Ese nivel es para verlo de lejos.
- El equipo ya no cuelga entero de `spine_03`: los tirantes usan más huesos. En Unreal va como malla con esqueleto, no como pieza fija.
- La capa no tiene física. En Unreal se le puede poner tela simulada.
- No se probó en Unreal.

**Siguiente**
- Probar un corredor y una casa en Unreal, en una computadora con placa de video dedicada.

---

## 2026-12-29 · Sesión 64: la obra detallada, para Unreal

**Hecho**
- Versión detallada de la obra (`obra_detallada.py`): cimientos, tramo de andamio, escalera, tres montones de material, martillo y hacha.
- Los cimientos tienen zanja cavada, tierra amontonada, lecho de mortero, sillares esperando su lugar, artesa y pala.
- En el andamio, cada palo se apoya en otro y va atado con soga trenzada que sigue el contorno de los dos.
- Segunda versión de los cimientos, el andamio y los montones, para que no se repitan.
- El martillo y el hacha quedan dentro de los dedos cerrados. Medido con la mano de los tres corredores.
- Triángulos: cimientos, 410.000; andamio, 261.000 por tramo; troncos, 109.000; sillares, 57.000; escalera, 50.000; tablas, 45.000; herramientas, menos de 9.000.

**Decidido**
- Las herramientas tienen el origen en el agarre, no en el lugar de la mano como las livianas. Motivo: en Unreal se cuelgan de un punto de la mano.

**Falta o conviene saber**
- Al trabajar, visto muy de cerca, la manga del fuerte se mete en el borde del chaleco, y en el rápido se ven unas ranuras oscuras en la axila.
- Lo que la casa tiene pegado afuera, como el barril y la leña, se cruza con la hilada de los cimientos: conviene ocultarlo mientras dura la obra.
- No se probó en Unreal.

**Siguiente**
- Corregir la ropa al trabajar.
- Probar un corredor y una casa en Unreal, en una computadora con placa de video dedicada.

---

## 2026-12-29 · Sesión 63: los corredores detallados, para Unreal

**Hecho**
- Versión detallada de los tres corredores (`corredores_detallados.py`): cara, pelo, manos, ropa, cuero, botas, equipo, vara con farol y canasta.
- El fuerte lleva chaleco de cuero acordonado, mangas largas y, en vez del morral, un armazón de palos con fardo y manta. El ojo lleva capa corta, capucha puesta, broche, catalejo y bolso.
- El cuerpo sale de una base humana realista de Blender Studio, licencia CC0, ajustada a las medidas del corredor liviano (`cuerpo_detallado.py`, `arte/fuentes/`).
- La túnica, las mangas, el pantalón y el pañuelo caen con la física de tela de Blender. En el modelo ya quedan quietos.
- Mismo esqueleto y mismos movimientos que el liviano, con las mismas duraciones, más huesos en los dedos. Trae también `trabajar`.
- Brazos más abiertos que en el liviano, entre 3 y 13 grados según el movimiento (`ABRE`): con la ropa gruesa, los antebrazos se metían en la cintura, el cinturón y las bolsas. Se midió cuadro por cuadro contra la ropa y el equipo.
- La capa sigue del todo al brazo que tapa. Los tirantes del morral no se hacen donde ella los cubre.
- Los labios se pintan con las medidas de cada base (`BOCA`, en `cuerpo_detallado.py`). Los del ojo salían corridos porque se usaban las de la cara de hombre.
- Tres texturas nuevas hechas por script: `piel`, `cuero` y `sarga` (lana).
- La primera versión tenía 1,87 millones de triángulos. `aligerar.py` la baja y saca tres niveles según la distancia, contando equipo y canasta: cerca, unos 300.000; media, 75.000; lejos, entre 17.000 y 21.000. El detalle de la cara pasó a tres imágenes por corredor (`cara-rapido`, `cara-fuerte`, `cara-ojo`), y el relieve de la ropa, a las normales.

**Decidido**
- **Cuidar los triángulos de los personajes.** Motivo: pedido del autor; se mueven y salen varios a la vez. El presupuesto por pieza está en `TOPES`, en `aligerar.py`.
- El verde del ojo es más apagado que el del corredor liviano: con la tela realista se veía chillón.

**Falta o conviene saber**
- Al ir llevado (`llevado`), el equipo se mete en la ropa: hay que ocultarlo en ese movimiento, como ya hace el juego web.
- Al caer, el cuerpo termina un poco por encima del piso, como en el liviano. Medido en el ojo: la cadera queda 2 cm más alta que en el liviano.
- La falda y el pelo siguen al cuerpo, pero no se mueven con el viento.
- No se probó en Unreal.

**Siguiente**
- Detallar la obra (cimientos y andamio).
- Probar un corredor en Unreal, en una computadora con placa de video dedicada.

---

## 2026-12-28 · Sesión 62: luces y vivero detallados, para Unreal

**Hecho**
- Versión detallada de la hoguera, la antorcha, el candil y el farol (`luces_detalladas.py`), y del vivero (`vivero_detallado.py`), con las medidas de los livianos.
- La llama sigue sin estar en el modelo, y nace en el mismo punto que antes (`LLAMAS`, en `luces.py`). La hoguera sí trae brasas encendidas: son un material aparte, `brasa`, que se puede apagar.
- Tres texturas nuevas hechas por script: `forja` (hierro viejo con óxido), `carbon` (con su mapa de fuego en las grietas) y `terracota` (macetas).
- Vista de noche con las cuatro luces encendidas: `vistas/luces-detalladas-noche.png`.

**Decidido**
- El puntal del farol es más corto que en el liviano: en el largo de antes, el techo de hierro lo tocaba.

**Siguiente**
- Detallar los corredores, que llevan esqueleto y animaciones.
- Probar una pieza en Unreal, en una computadora con placa de video dedicada.

---

## 2026-12-28 · Sesión 61: árboles, rocas y hierba detallados, para Unreal

**Hecho**
- Versión detallada de la encina, el pino, el árbol joven, el tocón con leña y las rocas (`bosque_detallado.py`), con las medidas de los livianos. Hay dos ejemplares de cada árbol y una tercera roca, más grande.
- Las ramas crecen buscando el espacio libre de la copa, así no hay dos iguales. Cada hoja y cada aguja es geometría.
- Textura nueva de corteza, hecha por script (`telas_y_maderas.py -- corteza`). El relieve del tronco sale de la misma foto, así las grietas coinciden con el dibujo.
- Hierba rehecha: se veía negra porque cada hoja tenía una sola cara. Ahora tiene dos, con el nervio doblado, y hay verdes y secas. Cambia en todas las piezas que ya la llevaban, sin mover ninguna piedra.
- Tres matas sueltas para sembrar en Unreal: pasto bajo con tréboles, pasto alto con espigas y pasto seco.
- Muestra de luz a pedido del autor (`efectos.py`): un pasillo al atardecer donde se suman, de a uno, los materiales PBR, los reflejos, el brillo del fuego, la luz volumétrica y la corrección de color. Es la referencia de aspecto para Unreal.

**Decidido**
- **En Unreal las hojas llevan el material de follaje de dos caras** (*Two Sided Foliage*), para que dejen pasar la luz. Motivo: el glTF no puede guardar esa propiedad.

**Siguiente**
- Detallar vivero, luces y corredores.
- Probar una pieza en Unreal, en una computadora con placa de video dedicada.

---

## 2026-12-28 · Sesión 60: el resto del laberinto detallado, y que no se repita

**Hecho**
- Versión detallada de todo lo que faltaba del laberinto (`muros_detallados.py`): muro gigante, con cornisa, con nicho, derrumbado, con musgo y hiedra, y muro bajo; el arco con su puerta, los dos escombros y las dos marcas. Lo tallado lleva grecas, laberintos y una escritura inventada, con restos de pigmento.
- El autor señaló que las piedras de los escombros parecían de plástico. Rehechas desde cero (`piedras.py`): caras planas de rotura, cantos saltados, poros, grano fino y un color distinto para la cara vieja, la rotura y el canto gastado. Se acomodan con la física de Blender, así apoyan unas en otras.
- El autor pidió que ni el suelo ni las paredes se vuelvan repetitivos:
  - Cada suelo tiene ahora su propio trazado de losas. Antes los seis compartían el mismo dibujo, que además se repetía cada 2 m.
  - Hay trece suelos en vez de seis, y dos versiones de cada muro, del muro bajo y de los escombros. Con los tres muros de sillares son trece muros.
  - `pasillo.py` arma un pedazo de laberinto con las piezas exportadas, para mirar si algo se repite.
- Corregido: la tierra de relleno asomaba por el medio del nicho.

**Decidido**
- **Una pieza no se repite a dos celdas o menos, y los muros se giran al azar en cuatro posiciones.** Motivo: así cada muro se ve de cuatro maneras sin pesar más. Los suelos no se giran, porque empalman por sus bordes.
- **El pigmento de las marcas es azul y el de todo lo demás, rojo.** Motivo: el azul ya identifica a las marcas en el juego y no conviene repetirlo.

**Siguiente**
- Detallar vivero, árboles, rocas, luces y corredores.
- Probar una pieza en Unreal, en una computadora con placa de video dedicada.

---

## 2026-12-23 · Sesión 59: espantapájaros y suelos detallados, para Unreal

**Hecho**
- Espantapájaros rehecho, a pedido del autor: cabeza de arpillera con costuras, un ojo de botón y otro de hilo, sombrero de paja trenzada, túnica con soga y remiendos, y manos de paja. Está en `espantapajaros.py`.
- Los seis suelos del laberinto en versión detallada, con las mismas variantes que los livianos: losas gastadas, esquinas partidas, rajas, tierra, musgo y hierba en las juntas. La tallada lleva una greca y un laberinto redondo.
- Correcciones señaladas por el autor: el palo atravesaba las mangas del espantapájaros y la paja atravesaba el cuello de la bolsa, y la tierra entre las losas se veía de mala calidad. Ahora la tierra es una capa aparte, con textura propia, piedritas y hojas secas.
- La losa tallada parecía de plástico, según el autor. Rehecha con malla propia más fina, textura de cantera, cortes a filo, roturas y restos de pigmento rojo en los surcos.
- Corregidos los flecos de las telas detalladas, que salían negros.

**Decidido**
- **Las piedras del borde son iguales en los seis suelos.** Motivo: así cualquier variante empalma con cualquier otra. Por eso las celdas no se giran.

**Siguiente**
- Detallar vivero, árboles, rocas, luces y corredores.
- Probar una pieza en Unreal. **Todavía no se probó ninguna.**

---

## 2026-12-22 · Sesión 58: versión detallada de los edificios, para Unreal

Pedido del autor: mejorar la calidad de los modelos, porque después pasan a Unreal Engine. En la computadora del autor, con su Blender.

**Hecho**
- Versión detallada del primer muro, las tres casas, el huerto, el taller, la enfermería, la atalaya, el puesto de muralla, el tramo de muralla y la forja: entre 130.000 y 580.000 triángulos cada una, contra unos miles de las livianas. Paja hebra por hebra, barro caído que deja ver el entramado, piedra partida, madera rajada, hierro.
- El autor vio que en la casa 3 una piedra tapaba la puerta. Corregido en la versión detallada: las piedras del zócalo se cortan al llegar a la puerta y cada una apoya en la de abajo.
- También corregido al revisar: telas rosadas, yunques que parecían de piedra, luz por las juntas de los muros, mantas que flotaban.
- Más correcciones señaladas por el autor: la llave de la forja cuelga de cadenas (antes un gancho no la tocaba y el otro la atravesaba), el fuelle está cerrado y tiene mangos, y las lanzas son redondas, distintas entre sí y se apoyan en el armero. La forma liviana también se corrigió en `pueblo.py`, pero no se volvió a exportar ni está en el juego.
- Madera y telas rehechas, porque el autor las vio poco reales. Vigas labradas a hacha, con veta, anillos en las puntas y un tono distinto cada una. Toldos, banderas, mantas y túnica con tejido de lino, tintes apagados, bordes gastados y caída calculada con la física de Blender. Las texturas se pintan con `telas_y_maderas.py`; no se descargó nada. A pedido del autor, la madera quedó envejecida: fibra corta para que no parezca estirada, polilla, manchas, cantos saltados, base podrida en lo que toca el suelo y clavos con óxido.
- Plantas del huerto rehechas, también señaladas por el autor: repollos con cogollo y hojas nervadas, tomateras con tallo, hojas compuestas y racimos con frutos a distinto punto. Están en `plantas.py`.
- Obra a medias: cimientos, andamio, escalera, herramientas y el movimiento `trabajar` ya están modelados. No están en el juego; lo que falta está en `arte/README.md`.

**Decidido**
- **Dos versiones de cada modelo.** El juego web sigue con las livianas; las detalladas son solo para Unreal. Motivo: el celular no puede con esa cantidad de geometría.
- **La forma sale del mismo script en las dos.** Motivo: cambiar una medida cambia las dos y no se separan.
- **Los archivos para Unreal no se suben a git** (`arte/modelos/unreal/`). Motivo: pesan decenas de MB cada uno y se vuelven a generar con el script.

**Siguiente**
- Detallar vivero, suelos, árboles, rocas, luces y corredores.
- Probar una pieza en Unreal, en una computadora con tarjeta gráfica dedicada. **Todavía no se probó ninguna.**
- Terminar la obra en el juego web.

---

## 2026-12-16 · Sesión 57: el árbol pasa a ser una red de nodos

Pedido del autor: cambiar el árbol de habilidades por algo como el de los juegos de rol con árbol pasivo, "pero tampoco tan extenso".

**Hecho**
- El árbol de nueve mejoras en tres columnas es ahora una red de 21 nodos que nace del Claro. Solo se aprende un nodo pegado al Claro o a uno que ya se tiene.
- Tres tamaños: chicos (1), notables (2) y tres piedras clave (3) que dan algo fuerte y cobran algo: Exploradores natos (+1 de vista, expediciones +1 de comida), Calma del laberinto (gira cada 75 s, todo lo del giro tarda más), Canteros (edificios −1 material, forja +2).
- Tres nodos puente unen las ramas por fuera: Relatos, Acogida, Andamios.
- Nodos nuevos con efecto en el pueblo: Hachas, Semillas, Andamios, Acogida, Morrales baratos, Faroles, Tiza, Cuerdas.
- La pestaña Árbol dibuja la red en SVG; se toca un nodo y abajo sale qué da y el botón de aprender.
- Prueba 15 reescrita para la red. `VERSION_REGLAS` 12: las partidas guardadas se descartan.

**Decidido**
- 1 de conocimiento por cada giro, para todos. Sin eso una partida daba 6 a 8 y la red cuesta 36.
- Las nueve mejoras viejas siguen todas, ahora a 2 cada una (Paso firme y Presagio bajan de 3; Registro de giros y Despensa suben de 1). Vigías sigue en +30 s y Cuerdas suma +15.
- La rama "Ciudad" se llama "Pueblo".

**Verificado**
- `node juego/pruebas.mjs`: TODO OK (plan directo 20/20).
- Navegador a 390 px, claro y oscuro: al empezar solo Cuerdas, Faroles y Hachas al alcance; camino Cuerdas, Mochilas, Andamios, Curanderos comprado tocando; una piedra clave lejana avisa que no se llega. Sin errores. Menú y vista 3D sin errores.

**Sin tocar**: la escena 3D.

**Pendiente**: que el autor lo juegue en el teléfono (tamaño de los nodos al dedo, ritmo del conocimiento). Sigue sin respuesta la pregunta del claro de 5×5 en los niveles 3 a 5.

## 2026-12-16 · Sesión 56: oficios, el jugador reparte a la gente

**Hecho**

- El autor confirmó la propuesta: que la gente trabaje como la guíe el jugador.
- **Cuatro oficios:** libre, constructor, leñador y hortelano. Se toca a la persona y se elige. Detalle en `docs/09-el-pueblo.md`.
- Sin constructor la obra no avanza; sin leñador no se despeja. La pestaña Pueblo lo avisa.
- Hasta tres en la misma tarea. Cualquiera puede salir al laberinto y al volver retoma su oficio.
- Prueba 23 nueva. Las pruebas 19 a 22 corren en el modo de antes (`sinOficios`), que queda solo para eso.

**Decidido**

- **Todos empiezan libres.** Motivo: es lo que pidió el autor; el aviso en rojo dice qué falta.
- **El oficio no impide salir al laberinto.** Motivo: la decisión interesante es a quién se saca del pueblo, no un permiso.
- **El hortelano necesita un huerto; el anciano no.** Motivo: que envejecer siga dando algo.
- **Versión de reglas 11.**

**Pendiente de decidir con el autor: un claro más grande**

- El autor preguntó si agrandar el lugar por nivel. Opinión dada: sí, 5 por 5 celdas (10 por 10 solares) en el tablero grande, niveles 3 a 5; el tablero chico queda en 3 por 3 porque con 15 celdas no sobra laberinto.
- No se hizo todavía. Toca los patrones de giro (las líneas pegadas al claro se corren una celda), la generación del mapa y toda la escena 3D del claro, donde la muralla, las luces y la plaza tienen medidas fijas de la sesión de la computadora. Conviene hacerlo con las dos sesiones avisadas.

**Para la sesión de la computadora**

- `M.obreros(s)` devuelve ahora también hortelanos (`que: "huerta"`), que van a pararse a su huerto. Un clip de trabajar con azada o martillo serviría para los tres oficios.

---

## 2026-12-16 · Sesión 55: morral y farol, en la computadora del autor

**Hecho**

- **El equipo se ve.** Quien está equipado lleva un morral a la espalda y un farol colgado de una vara (`arte/blender/equipo.py`, 404 triángulos). Antes solo aparecía un ✦ en su tarjeta.
- **El farol alumbra de noche:** un círculo tibio en el suelo y, en la vista de adentro, los muros del pasillo.
- Al rescatado que va al hombro no se le dibuja el equipo.
- Solo se tocó la escena 3D de `juego/index.html`. Ni reglas ni controles.

**Decidido**

- **El farol va en una vara, no en la mano.** Motivo: deja las manos libres y sirve con todos los movimientos, también al cargar la canasta.
- **Adentro se usa la tercera luz del pueblo, que se va con el corredor que guía la cámara.** Motivo: no suma luces de verdad, que es lo caro en el teléfono. Los demás faroles alumbran con destellos pintados.

**Medido**

- Con tres corredores equipados, unos 22 ms por cuadro en esta computadora, igual que sin equipo. Falta el celular.

---

## 2026-12-16 · Sesión 54: la obra se ve como en un juego de estrategia

**Hecho**

- El autor no veía que la construcción creciera como en Age of Empires, y aclaró la idea: quiere dos juegos en uno, la parte de pueblo al estilo Age of Empires y la nuestra de salir del laberinto.
- **Por qué no se veía:** la obra duraba 6 segundos, era solo el modelo estirándose, el pueblo se miraba de lejos y el bosque la tapaba.
- **Ahora:** cimientos con estacas y soga, acopio de materiales, hasta dos personas que caminan de la plaza al solar y trabajan ahí, paredes que suben dentro de un andamio, barra de avance y aviso al terminar. Sube sin saltos.
- **Cada edificio tiene su tiempo:** de 12 segundos de trabajo (huerto) a 32 (forja, muralla). Desmontar, la mitad.
- **Vista del pueblo:** ⌂ acerca la cámara al claro; la cámara ahora llega mucho más cerca.
- Los árboles entre la cámara y una obra se dibujan bajos.

**Decidido**

- **«Dos juegos en uno» queda como dirección del proyecto.** El pueblo no es un menú del laberinto: tiene que poder mirarse y jugarse como un juego de construcción.
- **Las obras son más largas.** Motivo: en 6 segundos no hay nada que mirar.

**Para la sesión de la computadora**

- En `juego/index.html` se tocó la escena 3D: `pos3D` manda a los que trabajan al pie de la obra (`puestoDeTrabajo`), en `cuadro3D` los que están en el pueblo caminan en vez de saltar, y `moverCuerpo` ya no pone la velocidad en cero en la ciudad, mira hacia donde camina y se inclina al trabajar (`rotation.order = "YXZ"`). No hay movimiento de martillar: es una inclinación. Un clip «trabajar» lo mejoraría mucho.
- En el bosque se agregó el factor `abre`, que achica los árboles delante de una obra.
- Faltan modelos de cimientos y andamio; hoy son cajas.

**Siguiente**

- Que el autor mire una obra con ⌂ y diga si ya se siente como quería.
- Propuesto: que el jugador reparta a la gente entre oficios.

---

## 2026-12-16 · Sesión 53: el vivero, en la computadora del autor

**Hecho**

- **Vivero modelado en Blender** (`arte/blender/vivero.py`): tres canteros con pinos y robles chicos, túnel de tela para los brotes y cobertizo con la mesa de macetas. 3.472 triángulos, como los demás edificios.
- Con él, todos los edificios del pueblo tienen modelo propio. `juego/index.html` no cambió: el juego lo toma por su nombre.

**Decidido**

- **Los arbolitos usan las mismas hojas que el bosque.** Motivo: se entiende que de ahí salen los árboles del claro, y no suma imágenes.

**Siguiente**

- El equipo de los corredores (morral y farol) no se ve en 3D: falta modelarlo.

---

## 2026-12-16 · Sesión 52: hoguera, antorchas, candiles y faroles, en la computadora del autor

**Hecho**

- El autor pidió la hoguera, que era una esfera, y los tipos de iluminación.
- **Cuatro modelos en Blender** (`arte/blender/luces.py`): hoguera de piedras y leños, antorcha de plaza, candil para cada edificio y farol de puerta.
- **Fuego que se mueve** en todos. La hoguera arde también de día, más baja; las demás luces se encienden al anochecer.
- **Sin leña se apaga todo:** quedan los leños negros y los faroles oscuros (regla de la sesión 50).
- En la vista de adentro el fuego alumbra la mitad, porque encandilaba el suelo.
- Solo se tocó la escena 3D de `juego/index.html`. Ni reglas ni controles. Las etapas y lo que enciende cada una no cambiaron.

**Decidido**

- **Todas las llamas son un solo dibujo, calculado en la tarjeta gráfica** (`crearLlamas`). Motivo: el teléfono.
- **Siguen siendo tres luces de verdad**; el resto alumbra con un destello pintado. Motivo: el mismo de la sesión 48.
- **Los modelos van apagados y la llama aparte.** Motivo: en Unreal la llama será un sistema de partículas sobre el mismo modelo.

**Medido**

- En esta computadora, un pueblo completo de noche pasa de 18 a 21 ms por cuadro. Es el caso más cargado. Falta el celular.

**Siguiente**

- Modelar el vivero.
- Que el autor mire en el celular si va fluido.

---

## 2026-12-16 · Sesión 51: árboles, rocas y cielo de noche, en la computadora del autor

**Hecho**

- **Seis modelos en Blender** (`arte/blender/bosque.py`): encina, pino, árbol joven, tocón con leña y dos rocas. Ya están en el juego, en las dos cámaras.
- **Talar se ve:** los árboles del solar caen de a uno y dejan el tocón. Las piedras se van de a una.
- **Lo plantado crece con los mismos modelos:** brote, joven y crecido (sesión 50).
- **Cielo nocturno en la vista de adentro:** antes seguía claro de noche.
- Desde adentro, la ropa de los corredores brillaba de más: se bajó.
- Solo se tocó la escena 3D de `juego/index.html`. Ni reglas ni controles.

**Decidido**

- **Hojas recortadas de una imagen, no geometría.** Motivo: con hojas modeladas la encina tenía 1.275 triángulos y parecía de juguete; ahora tiene 331 y se ve mejor.
- **La imagen de hojas es un dibujo propio** (`arte/blender/hojas.py`). Motivo: no hay que descargar nada ni cuidar licencias.
- **Las normales son las de la copa entera.** Motivo: así la luz la recorre como a un volumen y no se notan los planos.

**Medido**

- Con el claro lleno de bosque, unos 16 ms por cuadro en esta computadora. Falta el celular.

**Siguiente**

- Modelar el vivero, que se dibuja con formas simples.
- Que el autor mire en el celular si va fluido.

---

## 2026-12-16 · Sesión 50: el bosque se acaba, vivero y leña

**Hecho**

- El autor pidió un edificio para plantar árboles y poder elegir qué espacio es para árboles: si se acaban y no lo previeron, que se note cómo les afecta.
- **Vivero** (3 materiales, desde campamento) y herramienta **Plantar**: se elige un solar vacío y en 2 giros tiene árboles.
- **La hoguera necesita leña.** Con algún árbol crecido en el claro, nada. Sin árboles, 1 material por giro. Sin materiales, noche a oscuras: no llega nadie y la balanza baja 2.
- Avisos en la pestaña Pueblo cuando quedan 3 solares con árboles o menos. Prueba 22 nueva. Detalle en `docs/09-el-pueblo.md`.

**Decidido**

- **El castigo es la hoguera, no un recurso nuevo.** Motivo: ya existía la noche con luces; que se apague se ve y se entiende sin otro contador.
- **Plantar es gratis; lo que cuesta es el solar y la espera.** Motivo: la decisión que pidió el autor es qué espacio se guarda para árboles.
- **Vivero desde campamento.** Motivo: tiene que poder hacerse antes de que el problema llegue.
- **Versión de reglas 10.**

**Para la sesión de la computadora**

- El vivero no tiene modelo: se dibuja con formas simples, igual que árboles, brotes y rocas.
- `luzDelDia()` baja todos los fuegos cuando `s.sinFuego` es verdadero.

**Siguiente**

- Que el autor juegue y diga si quedarse sin árboles se siente como un castigo justo.

---

## 2026-12-16 · Sesión 49: corredores con cuerpo y movimiento, en la computadora del autor

**Hecho**

- **Tres cuerpos en Blender** (`arte/blender/corredores.py`): rápido, fuerte y buen ojo. El autor los aprobó quietos antes de animarlos.
- **Esqueleto de 17 huesos y ocho movimientos:** quieto, caminar, correr, cargar, esperar con la canasta, caer, ser llevado al hombro y anciano.
- **En el juego**, en las dos cámaras: corren hacia donde van, llevan una canasta si traen materiales, caen de rodillas y quedan en el suelo, y quien es rescatado va al hombro del que lo trae. Si los modelos no cargan, se ven las formas simples de antes.
- Niños y ancianos usan los mismos cuerpos: los niños más chicos y con la cabeza más grande, los ancianos encorvados y con canas.
- Solo se tocó la escena 3D de `juego/index.html`. Ni reglas ni controles.

**Decidido**

- **La silueta dice el rasgo y el color de la ropa dice quién es.** Motivo: los rasgos se sortean en cada partida, y el color ya identifica a cada corredor en las tarjetas y el mapa.
- **Desde arriba se dibujan casi al doble de su tamaño (1,9).** Motivo: a tamaño real, en el celular no se distinguía el color. En la vista de adentro miden 1,8 m.
- **Sin versión liviana aparte.** Motivo: con ocho personas en pantalla el cuadro pasa de 19,7 a 21,4 ms en esta computadora. Falta confirmarlo en el celular.
- **Sombra pintada bajo los pies.** Motivo: la sombra de verdad se calcula solo cuando cambia el laberinto; hacerlo en cada cuadro es lo más caro de la escena.
- **De noche los corredores brillan más que el suelo.** Motivo: con la noche de la sesión 48 casi no se veían, y hay que poder encontrarlos.
- **Nombres de huesos del maniquí de Unreal**, para poder usar allí sus animaciones.

**Siguiente**

- Que el autor mire en el celular si va fluido y si se distinguen.
- En la vista de adentro el cielo sigue claro de noche: falta oscurecerlo.
- Modelar árboles y rocas, que el pueblo todavía dibuja con conos.

---

## 2026-12-16 · Sesión 48: obras con tiempo, desmontar y mover, día y noche

**Hecho**

- El autor pidió que la iluminación mejore con cada etapa, de noche y de día, y que se vea el trabajo; y que mover o demoler un edificio sea desmontarlo poco a poco.
- **Obras.** Levantar un edificio lleva 12 segundos de trabajo de la gente del pueblo; no funciona hasta terminar. En 3D sube de a poco, con andamio.
- **Desmontar y mover.** Herramienta «Desmontar» en la pestaña Pueblo. El edificio baja de a poco, el solar queda vacío y vuelven los materiales. Mover es desmontar y volver a levantar.
- **Día y noche.** Anochece antes de cada giro y amanece después. Las luces de la noche crecen con la etapa. Detalle en `docs/09-el-pueblo.md`.
- Prueba 21 nueva.

**Decidido**

- **Desmontar devuelve todos los materiales.** Motivo: el costo de mover es el tiempo y el rato sin el edificio; cobrar además materiales castigaría probar otra distribución.
- **El edificio deja de servir al empezar a desmontarlo**, no al terminar. Motivo: que no se pueda usar hasta el último segundo.
- **El día y la noche no cambian reglas.** Motivo: primero ver si gusta cómo se ve. La noche cae sobre el giro para que se sienta que el laberinto se mueve a oscuras.
- **Tres luces de fuego en total en 3D** (hoguera y dos antorchas); el resto son destellos pintados. Motivo: el teléfono.
- **Versión de reglas 9.**

**Para la sesión de la computadora**

- En `juego/index.html` cambió la sección 3D: hay `luzDelDia()` que se llama en cada cuadro y toca la intensidad y el color del sol y de la luz de cielo; y `R.poner` recibe ahora el alto de la obra. Si se agregan luces, tener en cuenta que de noche el sol baja a 0,14.

**Siguiente**

- Que el autor diga si la noche se ve bien o demasiado oscura, y si 12 segundos de obra se sienten bien.

---

## 2026-12-16 · Sesión 47: despejar da materiales, mejoras y edades

**Hecho**

- El autor pidió que talar dé materiales, que haya piedras y cosas así para mejorar a los corredores y al pueblo, y que con el tiempo la gente envejezca: niños y ancianos que no salen al laberinto.
- **Despejar da materiales.** Árboles: 1 material. Seis solares tienen piedras: tardan más y dan 3.
- **Mejoras con materiales.** Casa grande y huerto con riego (3 materiales, desde aldea). Equipo para un corredor (3 materiales, una vez): +1 de carga y +1 de vista.
- **Edades.** Cada giro es un año. Niño 2 giros, adulto 7, después anciano. Detalle en `docs/09-el-pueblo.md`.
- Prueba 20 nueva. Se ven piedras, niños (más chicos) y ancianos (canas) en la vista 3D con formas simples.

**Decidido**

- **Talar pasa de 12 a 18 segundos de trabajo.** Motivo: ahora da materiales, y quedarse en casa talando no debe rendir más que salir al laberinto.
- **Un solo tipo de material.** Motivo: en el teléfono ya hay tres contadores; madera y piedra separadas se prueban después si hace falta.
- **Los ancianos se alimentan solos (+1 de comida).** Motivo: envejecer no debe ser un castigo doble; lo que se pierde es un corredor, no comida.
- **Los primeros tres se retiran en los giros 5, 6 y 7.** Las partidas ganadas hasta ahora duran entre 2 y 5 minutos, así que una partida rápida no lo nota y una larga obliga a renovar la gente.
- **Solo ancianos es derrota.**
- **Versión de reglas 8.**

**Siguiente**

- Que el autor juegue y diga si envejecer se siente bien o apura demasiado, y si los materiales de talar hacen el arranque muy fácil.
- Para la sesión de la computadora: modelos de árbol, rocas, niño y anciano.

---

## 2026-12-16 · Sesión 46: el claro empieza con bosque y la gente llega sola

**Hecho**

- El autor pidió que el pueblo mejore de a poco: que la partida empiece en un lugar lleno de árboles, que vaya llegando más gente y que el centro sea el lugar seguro de los encerrados hasta encontrar la salida.
- **Bosque.** El claro empieza con 28 de los 32 solares cubiertos de árboles. Se despejan tocándolos: 12 segundos de trabajo, hasta dos personas a la vez, solo los que están en el pueblo.
- **Etapas.** Campamento, aldea (3 edificios) y pueblo (6). Cada una habilita edificios.
- **La gente llega sola.** En cada giro llega una persona si hay cama libre y 3 de comida. Se quitó el botón de reclutar. Cada persona de más come 1 por periodo.
- Los árboles se ven en las dos vistas. Prueba 19 nueva. Detalle en `docs/09-el-pueblo.md`.

**Decidido**

- **Despejar cuesta tiempo de la gente, no materiales.** Motivo: al empezar no hay materiales, y así dejar gente en casa vale algo.
- **Tres camas al empezar, no cuatro, y casas hasta cinco.** Motivo: que la primera casa sea lo que trae al primer recién llegado.
- **La forja se habilita en aldea.** Motivo: las etapas no deben alargar la partida, solo ordenarla.
- **Llegar es gratis pero se paga en comida para siempre.** Motivo: que crecer sea una decisión con costo y que los huertos importen.
- **Versión de reglas 7.** Las partidas guardadas con la anterior se descartan.

**Siguiente**

- Que el autor juegue y diga si el arranque con bosque se siente bien o lento, y si la gente llega muy rápido o muy despacio.
- Ideas anotadas en el documento del pueblo: habitantes que no salen, oficios, etapas que se vean.
- Pendiente del aviso de la sesión 45: muralla y escombros comparten la letra M.
- Los árboles del claro son formas simples (tronco y copa): un modelo de árbol sería trabajo para la sesión de la computadora.
## 2026-12-16 · Sesión 45: atalaya, muralla y forja modeladas, en la computadora del autor

**Hecho**

- Los tres modelos que pedía la sesión 44 (`arte/blender/pueblo.py`), con los materiales de las casas y sin descargar nada. Atalaya de madera con escalera y bandera; puesto de guardia de sillares con almenas y lanzas; horno de piedra con fuelle, yunque y una llave dorada colgada.
- El muro que rodea el claro es un modelo aparte, `muralla-tramo`, a tamaño real: ocho tramos con pilares, dos por lado.
- En `juego/index.html` solo cambió la sección de la escena 3D: colocar los tramos, la altura de dos letras y la carga de modelos. Las reglas no se tocaron.
- **El juego pregunta si hay modelos nuevos antes de usar los guardados.** En la prueba, el navegador usó el paquete viejo. Con el índice nuevo y los datos viejos, los modelos saldrían rotos.
- Probado a 390 px con los siete edificios. Con muros altos y todo revelado, unos 20 ms por cuadro, igual que antes. El paquete queda en 4,5 MB.

**Para la sesión de jugabilidad**

- La muralla y los escombros usan la misma letra, M, y en el mapa se confunden.

**Siguiente**

- Modelar los corredores, con esqueleto y una versión liviana para la web.

---

## 2026-12-16 · Sesión 44: el pueblo, un sistema para construir dentro del claro

**Hecho**

- El autor pidió un sistema para crear un pueblo dentro del laberinto, en la parte central donde están los corredores.
- El claro se divide por dentro en 6 por 6 solares de 3 metros, con la plaza en el centro. Siete edificios que el jugador coloca donde quiere: casa, huerto, taller, enfermería, atalaya, muralla y forja. Detalle en `docs/09-el-pueblo.md`.
- Pestaña Pueblo con la cuadrícula de solares y la lista de edificios. Los edificios se ven en las dos vistas.
- Pruebas nuevas para el pueblo y para reclutar con camas.

**Decidido**

- **El pueblo es una cuadrícula fina dentro del mismo claro de 3 por 3.** Agrandar el claro habría obligado a rehacer los doce patrones de giro, que pasan a dos celdas del centro. Así el laberinto no se toca y la escala cuadra: un solar de 3 m para una casa de 3 m.
- **La población depende de las casas.** Cuatro camas al empezar, una más por casa, hasta ocho. Reclutar baja a 1 material. Motivo: que construir el pueblo sea lo que permite crecer.
- **Una sola regla de vecindad para empezar:** huerto con casa pegada rinde 1 más.
- **Muralla y atalaya son nuevas.** La muralla recupera la "muralla interior" del primer mapeo y da una respuesta al laberinto que se cierra. La atalaya ata el pueblo con la niebla.
- **Versión de reglas 6.**

**Incidente: dos sesiones sobre el mismo archivo**

- La sesión de la computadora del autor (sesión 43) había reemplazado ese mismo día las formas simples del claro por modelos de Blender. Esta sesión bajó esos cambios al empezar, sin leer qué traían, y su parche del pueblo reemplazó el bloque de la ciudad en 3D: de haberse subido, las casas modeladas habrían desaparecido de la plaza.
- Se detectó antes de subir, al ver un commit ajeno en la punta del repositorio. Se rehizo: el pueblo usa los modelos de Blender donde existen (casa, huerto, taller, enfermería) a media escala, y formas simples solo para lo que no tiene modelo.
- **Regla nueva, anotada en `CLAUDE.md`:** al empezar a trabajar, leer la bitácora y los commits nuevos antes de tocar nada; no alcanza con bajar los cambios.

**Siguiente**

- Que el autor pruebe el pueblo y diga si colocar edificios se siente bien y si faltan tipos.
- Modelos de atalaya, muralla y forja: es trabajo para la sesión de su computadora, que ya tiene el estilo y las texturas.

---

## 2026-12-15 · Sesión 43: piedra fotografiada y muro liviano, en la computadora del autor

**Hecho**

- Primera sesión en la computadora del autor. Su Blender 5.3 se maneja desde aquí por script.
- Primeras formas de losas, marcas, escombros y arco, con piedra hecha por fórmulas. Al autor no le pareció realista.
- Se descargaron tres texturas fotografiadas de Poly Haven (CC0) a `arte/texturas/`, con su permiso.
- Muro rehecho para el juego (`arte/blender/muro_liviano.py`): tres variantes de unos 2.100 triángulos. El detallado tiene 12.816.
- `arte/prueba.html`: el tablero grande lleno de muros, con el Three.js y la cámara del juego, para ver y medir.

- El autor aprobó el muro. Losas, marcas, escombros y arco se rehicieron con el mismo método.
- A pedido del autor, cada material lleva tres imágenes: color, relieve y rugosidad.

- **Las ruinas se ven dentro del juego** en la vista 3D: muros, suelo, marcas, escombros y arco. La puerta del arco se abre al forjar la llave. `arte/blender/empaquetar_web.py` prepara los archivos en `juego/arte/` (1,8 MB en lugar de 9).
- Para la vista de corte se hizo un muro bajo y macizo. Hundir los muros altos dejaba asomar el remate roto y no se distinguía qué celda era muro.
- **Cinco tipos de muro nuevos** (`arte/blender/muro_tipos.py`): bloques gigantes, cornisa, nicho tallado, derrumbe y musgo. El autor señaló que todos los muros parecían el mismo. El juego usa siete: los cinco y dos de los sillares comunes. El paquete sube a 2,3 MB.
- **Seis suelos que encajan entre sí:** limpio, musgo, hundido, levantado, tierra y tallado. El autor vio que el suelo con huecos no tenía la misma figura que los demás: estaba cortado en cuadros de 1 m y la foto tiene hiladas de 40 cm. Ahora cada piedra suelta sigue las juntas de la foto. El paquete queda en 2,5 MB.
- **Tres casas** (`arte/blender/casas.py`), una por solar de la plaza: a dos aguas con leña, de tablones con toldo, y de techo en punta sobre un muro viejo. Barro, tablones y paja fotografiados (Poly Haven, CC0), descargados con permiso del autor. El paquete queda en 3,6 MB.
- **Huerto, taller y enfermería** (`arte/blender/edificios.py`), con los materiales de las casas y sin descargar nada. Para lo blanco y la tela se aclaró la foto del barro (`cal.py`). El paquete queda en 4,1 MB.
- La etiqueta del taller era una letra blanca sobre círculo blanco con el tema oscuro. Corregida.
- **Cámara de adentro, de prueba** (botón del ojo en la vista 3D): sigue a un corredor a 3,7 m, con los muros a su altura real. Arrastrar mira alrededor. Es solo para mirar; las órdenes se dan desde arriba. Lo no explorado se tapa con bloques oscuros, para que no dé ventaja. Si el corredor cae, se vuelve arriba.
- Al avanzar varias celdas por segundo, el corredor se dibujaba en línea recta a través de los muros. Ahora va por el pasillo. Al seguir después de una pausa ya no retrocede, y durante un giro viaja con su suelo.
- Si los modelos no cargan, el juego sigue con las formas simples. Comprobado con la versión de un solo archivo fuera de su carpeta.

**Medido, solo muros** (193 muros, 404.000 triángulos, gráfica Intel UHD 620, pantalla de 390 x 780)

| Prueba | Milisegundos por cuadro |
|---|---|
| Muros como cajas lisas, sin sombras, nitidez 2 | 7 |
| Muro liviano, material PBR, nitidez 2 | 17 |
| Muro liviano, material Phong, nitidez 2 | 16 |
| Muro liviano, material Phong, nitidez 1,5 | 12,5 |

**Medido, todas las ruinas** (446.000 triángulos, nitidez 1,5): con las tres imágenes, 15 a 18 ms; sumando el reflejo del cielo, unos 20. Las mediciones varían varios milisegundos entre corridas.

**Medido en el juego** (tablero grande revelado entero, a 390 px, nitidez 1,5): 15 ms por cuadro y 18 durante el giro. Si el dispositivo no llega, el juego baja solo la nitidez hasta 1.

Con siete tipos de muro en lugar de dos, medido en alternancia: 17 y 18 ms. No hay diferencia apreciable.

Con las casas, en vista de corte: 12 ms. No se midió la vista normal.

Con los tres edificios, muros altos y todo revelado: unos 20 ms, como en la tanda de los suelos.

Suelos variados contra suelo todo liso, en la misma tanda: unos 20 ms los dos. Esa tanda salió más lenta que las primeras también con el suelo liso, así que la cifra que vale es la del celular.

Para 60 fps hay que estar por debajo de 16,7. Publicado y probado por el autor en su celular: va fluido (impresión suya, sin cifra).

**Decidido**

- **Piedra fotografiada en lugar de fórmulas.** Pedido del autor: más realismo sin perder fps.
- **Las texturas se comparten.** Los modelos livianos van en `.gltf` + `.bin` y apuntan a `arte/texturas/`, para que cada foto se cargue una sola vez.
- **El reflejo del cielo queda apagado.** Cuesta de 2 a 5 ms y en piedra seca casi no se ve. El brillo del sol sí queda.
- **Cada muro conserva su aspecto al girar.** El tipo depende de la celda donde nació, no de la que ocupa. Consecuencia para el juego: reconocer un muro ayuda a deducir el patrón. Un muro recordado se dibuja como se vio la última vez, para no delatar lo que cambió.
- **El destino de los modelos es Unreal.** Lo dijo el autor. Los `.gltf` y las texturas se importan allí; las reglas de `motor.js` habrá que reescribirlas.
- **La base de las casas es piedra del laberinto.** La gente construye con lo que encuentra; lo antiguo y lo nuevo se distinguen por el material.
- **La enfermería lleva un corazón, no una cruz roja.** La cruz roja sobre blanco es un emblema protegido.
- **En Unreal habrá dos cámaras:** desde arriba, para dirigir, y detrás de un corredor, dentro del laberinto. Decisión del autor. Los muros se quedan altos en los modelos; bajarlos es solo un recurso de dibujo de la vista de arriba.
- **Sombras fijas:** solo se recalculan cuando cambia lo que se ve del laberinto, y durante el giro una de cada cuatro veces.
- **El suelo es más oscuro que los muros y lo que no está a la vista se apaga**, para que los pasillos se lean.

**Siguiente**

- La ruta planeada no se dibuja mientras el corredor sigue en la ciudad. Ya pasaba antes de esta sesión; decidir si se corrige.
- Con los muros altos, los del sur tapan la plaza casi entera. Decidir si se bajan solo los que quedan delante de la ciudad.
- Modelar los corredores, lo último que sigue siendo forma simple. Con esqueleto y detalle para verlos de cerca, y una versión liviana para la web.
- Que el autor pruebe la cámara de adentro en el celular: si emociona o marea, si el ancho del pasillo se siente bien y qué modelos piden más detalle.
- Los corredores que salen del pueblo atraviesan las casas. Desde arriba no se nota; desde adentro sí.
- Reparto: la sesión de la computadora hace modelos y arte; la de la nube, la jugabilidad y las reglas. Pedido del autor, para no pisarse.

---

## 2026-12-15 · Sesión 42: cómo seguir desde la computadora del autor

**Hecho**

- El autor instaló Blender en su computadora y preguntó si el asistente puede conectarse a ella.
- Se confirmó que no desde la nube: su equipo es Windows y esa conexión no está disponible para su cuenta. La forma es abrir una sesión de Claude Code en esa computadora.
- `CLAUDE.md` ahora incluye una orientación del proyecto para que una sesión nueva sepa dónde está todo y en qué punto quedó.

**Decidido**

- **Dos sesiones, dos trabajos.** La de la nube sigue con el motor, las pruebas, la versión web y los modelos por script. La local, cuando exista, hace lo que pide la máquina del autor: su Blender con interfaz y, más adelante, Unreal.
- **El repositorio es el punto de encuentro.** Todo lo que una sesión necesita saber de la otra tiene que estar escrito ahí.

---

## 2026-12-15 · Sesión 41: Blender funciona en la sesión en la nube

**Hecho**

- El autor preguntó si el asistente puede hacer los modelos en Blender. Se comprobó que sí: Blender 5.3 se instala como módulo de Python y se maneja sin interfaz, por scripts.
- Primer modelo: un tramo de muro de las ruinas (`arte/blender/muro.py`), con sillares en hiladas, juntas alternadas, cantos gastados, remate roto y musgo. Exporta `arte/modelos/muro-1.glb` y una vista previa con una persona de 1,8 m para la escala.

**Decidido**

- **Corrección de lo dicho antes:** el asistente había afirmado que Blender exigía una sesión en la computadora del autor. Eso vale para manejar el Blender del autor con su interfaz; para generar modelos por script no hace falta.
- **Un script por objeto, con semilla.** Motivo: los modelos se pueden regenerar, variar y revisar como cualquier otro código, y quedan en el repositorio junto a su vista previa.
- **Formato glTF binario (.glb).** Sirve para la escena web y se importa en Unreal.
- **Límite:** lo hecho por script son formas construidas con reglas. Sirve bien para piedra, muros y edificios simples. Para un corredor con buena anatomía y animación hará falta modelado a mano o un modelo generado.

**Siguiente**

- Cargar los modelos en la escena web en lugar de las formas simples.
- Seguir con la lista de objetos.

---

## 2026-12-15 · Sesión 40: dirección de arte, ruinas antiguas

**Hecho**

- El autor preguntó por qué Unreal se ve difícil, si los objetos se diseñan en Blender o en Unreal, y concluyó que primero va el entorno. Se le dio el orden habitual: forma, textura y animación en Blender; terreno, luz y colocación en el motor.
- Eligió las tres decisiones de base: **ruinas antiguas**, **piedra tallada** y **muros altos con pasillos anchos**.
- Aplicadas a la escena web: muros de unos 8 metros con altura variable, texturas de sillares y losas hechas por código, musgo al azar, bruma oscura sobre lo no explorado, luz baja de costado, y la gente pequeña frente a los muros. Botón de corte para bajar los muros y ver los pasillos.
- Documento `docs/08-direccion-de-arte.md` con las decisiones, la escala en metros, la paleta y la lista de objetos a modelar.

**Decidido**

- **Primero el lugar, después los objetos.** La dirección de arte se escribe antes de modelar.
- **La escena 3D tiene paleta propia**, ya no usa los colores del tema de la página. Motivo: un mundo de piedra no puede cambiar de color según el modo claro u oscuro del teléfono.
- **Escala: una celda son 6 metros.** Sirve igual en Blender y en Unreal.
- **Los muros altos tapan los pasillos, y eso se resuelve con el corte y la vista desde arriba, no bajando los muros.** Motivo: la altura es la decisión del autor y es lo que da la sensación buscada; jugar con comodidad es otra necesidad y tiene su propio control.
- **Unreal no es imposible, es más lento y depende del autor:** esta sesión no puede ejecutarlo, parte del proyecto no es texto, y el aspecto de Manor Lords depende sobre todo del arte. Lo vuelve viable una sesión de Claude Code en su computadora.

**Siguiente**

- Que el autor mire el entorno y diga si es el mundo que imaginaba.
- Preparar la escena para cargar modelos de Blender en lugar de formas simples.

---

## 2026-12-15 · Sesión 39: el giro se ve y la ciudad muestra lo construido

**Hecho**

- En 3D, las filas y columnas que se mueven en un giro se deslizan hasta su sitio en vez de saltar.
- La plaza muestra lo construido: campo del huerto, taller con chimenea, enfermería con cruz y la llave forjada, cada uno con su letra.

**Decidido**

- **La animación vive solo en la vista.** El motor sigue cambiando el estado de golpe; la escena dibuja la transición con la lista de líneas movidas. Motivo: mantener las reglas probables sin navegador y poder cambiar de motor gráfico sin tocarlas.
- **Si el juego se pausa durante el giro, se muestra el estado final.** Motivo: una imagen congelada a mitad de animación mostraría muros donde ya no están.
- **Los edificios ocupan los tres solares del sur de la plaza**, uno por tipo. Motivo: la ciudad es de 3 por 3 y los corredores usan las otras filas; así construir se ve sin agrandar la ciudad.

**Siguiente**

- Sigue pendiente que el autor repita el nivel 5 con las marcas repartidas, y las pruebas con personas nuevas.
- En 3D quedan: sombras, animación al caminar, y reemplazar formas por modelos.

---

## 2026-12-11 · Sesión 38: el nivel 5 en 3:20

**Hecho**

- El autor ganó el nivel 5 en 3:20, con la llave de 10 y seis marcas. Sigue corto para el nivel más difícil: tres giros.
- Las marcas claras ahora se reparten una por cuadrante, en ronda, y en el tablero grande quedan más lejos según el nivel: 7 celdas en el 3, 8 en el 4, 9 en el 5.

**Decidido**

- **Repartir las marcas es lo que alarga la partida sin trucos.** Con seis marcas posibles en un mismo lado, tres corredores las barrían en una salida. Con una por cuadrante hay que ir en cuatro direcciones, cruzando líneas que giran distinto.
- **No se toca todavía el tiempo total ni la comida.** Un cambio por vez, para saber cuál hizo efecto.

**Siguiente**

- Que el autor repita el nivel 5. Objetivo: que dure más de cinco minutos y obligue a usar la rama de Cartografía.

---

## 2026-12-11 · Sesión 37: dos publicaciones fallidas

**Hecho**

- El autor avisó que no veía los cambios. Las dos últimas publicaciones en GitHub Pages habían fallado en el paso de despliegue ("no se encontró el paquete github-pages"), con las pruebas en verde. El sitio público se quedó dos cambios atrás mientras la página privada de claude.ai sí estaba al día.
- Se relanzó la publicación y salió bien. El flujo ahora reintenta el despliegue una vez tras 30 segundos, y ya no cancela una publicación en curso cuando llega otra.

**Decidido**

- **Comprobar el resultado de la publicación después de cada subida**, no darla por hecha. El asistente dijo "publicado en las dos direcciones" dos veces sin haberlo verificado en una de ellas.

---

## 2026-12-11 · Sesión 36: el Registro de giros muestra flechas

**Decidido**

- **Registro de giros dibuja flechas, no puntos.** El autor: "me pones los puntos pero no me entero". Un punto decía que la línea se movió; la flecha dice hacia dónde. Además el registro lo escribe: "fila 2 →, fila 10 ←".
- **Diferencia con Lectura de corrientes:** el Registro muestra lo que pasó en el último giro, en naranja. Corrientes muestra la regla de cada línea, fija y en oscuro, incluido si va y vuelve o si solo se mueve a veces. La primera es mirar atrás; la segunda, saber qué viene.

---

## 2026-12-11 · Sesión 35: que el 3D diga tanto como los cuadrados

**Hecho**

- El autor precisó qué le costaba en 3D: entender el mapa, seguir lo que pasa, y que le resulta más cómodo en cuadrados.
- Para entender el mapa: rejilla sobre lo no explorado, letras y números en los bordes, un mapa pequeño de todo el laberinto en una esquina, y un botón para mirar desde arriba.
- Para seguir lo que pasa: inicial de cada corredor flotando sobre su figura, rutas de todos los que están fuera en su color, cuenta atrás antes del giro y aviso de cuántas celdas cambiaron.

**Decidido**

- **La vista 3D no puede dar menos información que la de cuadrados.** Era el problema de fondo: la maqueta quitaba las letras, las coordenadas y la visión de conjunto. Cada cosa que la cuadrícula decía de un vistazo ahora tiene su equivalente.
- **Mirar desde arriba es una opción, no un reemplazo.** Es la cuadrícula conocida con volumen. Quien la prefiera la deja fija; se recuerda.
- **El mapa pequeño usa los cuadrados a propósito.** La vista de conjunto es lo que la cuadrícula hace mejor; en 3D queda como apoyo.
- **"Más cómodo en cuadrados" es una respuesta válida para una maqueta.** La vista de cuadrados se mantiene como vista completa, no como algo a retirar. El 3D tiene que ganarse el lugar cuando tenga modelos reconocibles.

---

## 2026-12-11 · Sesión 34: jugabilidad en 3D

**Hecho**

- El autor dijo que la vista 3D se le hace "un poco difícil" de jugar, sin precisar qué. Se corrigieron los estorbos conocidos:
  - Muros de media celda de alto, para que no tapen lo que hay detrás.
  - Elegir celda con precisión: un toque sobre la tapa de un muro es ese muro.
  - Tocar la figura de un corredor lo elige, en las dos vistas.
  - Botones sobre la escena: acercar, alejar, volver a la ciudad y seguir al corredor elegido.
  - Con ratón, la celda bajo el cursor se resalta.
  - Diseño para pantalla ancha: mapa grande a la izquierda, paneles a la derecha.

**Decidido**

- **Arreglar primero lo evidente y preguntar después.** No se sabe aún qué parte le resultaba difícil; estas mejoras valen igual y acotan la pregunta.
- **El diseño ancho solo cambia la disposición.** En celular todo sigue en una columna.

**Siguiente**

- Que el autor diga qué sigue costando: elegir celdas, ver el mapa, o entender qué pasa.

---

## 2026-12-11 · Sesión 33: letras sobre los hallazgos en 3D

**Decidido**

- **Cada hallazgo lleva en 3D una etiqueta flotante con su letra y color**, iguales a los de la vista de cuadrados. Observación del autor: sin la letra, en 3D no se sabe qué es cada bloque. Motivo: mientras los modelos sean formas simples, la letra es lo que dice qué son; cuando haya modelos reconocibles se podrá decidir si las etiquetas siguen o pasan a verse solo al acercarse.
- Las etiquetas se dibujan por encima de los muros, para que un hallazgo conocido nunca quede tapado.

---

## 2026-12-11 · Sesión 32: un color por corredor

**Decidido**

- **Cada corredor tiene un color propio**, el mismo en la figura 3D, en la ficha de la vista de cuadrados y en su tarjeta (borde izquierdo y punto junto al nombre). Pedido del autor: distinguirlos solo por el tamaño del cuerpo lo confundía.
- **El elegido ya no cambia de color.** Antes se pintaba de naranja y perdía su identidad. Ahora lleva un aro en el suelo en 3D, un anillo en 2D y un marco en la tarjeta, todos de su propio color.
- El tamaño del cuerpo según el rasgo se mantiene como segunda señal.

---

## 2026-12-11 · Sesión 31: cámara fija, como Age of Empires

**Decidido**

- **La cámara 3D no gira.** El autor probó la cámara libre: "me pierdo con tanto giro, me gustaría que sea más como la perspectiva que tiene el Age of Empires". Ahora mira en diagonal desde arriba con ángulo fijo y proyección sin perspectiva; arrastrar desplaza el mapa y la rueda o el pellizco acercan.
- **Empieza cerca, centrada en la ciudad.** Motivo: así empieza un juego de estrategia; el mapa entero se ve alejando.
- La página funciona igual en computadora y en celular; el diseño en una columna angosta es lo único pensado para móvil. Queda ofrecido un diseño ancho para monitores.

---

## 2026-12-11 · Sesión 30: primera escena 3D

**Hecho**

- El autor preguntó si convenía Blender o Unreal, y dijo que quiere algo parecido a Manor Lords.
- Primera escena 3D en `juego/`, con Three.js, sobre el mismo motor: muros con volumen, ciudad con casas, corredores, hallazgos, niebla como terreno liso, cámara que gira y se acerca, toque para elegir celda. Botón para alternar con la vista de cuadrados. Detalle en `docs/07-vista-3d.md`.
- Probada en un navegador con WebGL por software, en tablero de 15 y de 19.

**Decidido**

- **Blender y Unreal no compiten:** Blender hace los modelos, Unreal ejecuta el juego. Blender sirve en cualquier camino.
- **El aspecto de Manor Lords es territorio de Unreal.** Se le dijo al autor con sus costos: reescribir el motor, que el asistente no puede ejecutarlo desde la nube, y una computadora potente. El autor eligió el orden propuesto: primero una escena 3D sencilla en web, después modelos de Blender, y el salto a Unreal como paso posterior si lo quiere.
- **Para manejar Blender o Unreal hace falta una sesión de Claude Code en la computadora del autor.** Esta sesión corre en la nube; se consultaron las carpetas de su equipo y ninguna está disponible para sesiones en la nube.
- **Three.js va dentro del repositorio**, no desde una CDN. Motivo: funciona sin conexión con la aplicación instalada y se puede probar aquí.
- **La vista 3D solo lee el estado.** Las órdenes pasan por la misma función que la vista 2D. Motivo: una sola fuente de verdad; si mañana la escena se rehace en otro motor, las reglas no se tocan.

**Siguiente**

- Que el autor la mire y diga qué cambiaría de la cámara y del aspecto.
- Sigue pendiente jugar los niveles 4 y 5 con los cambios de balance, y las pruebas con personas nuevas.

---

## 2026-12-11 · Sesión 29: llave más cara y escombros que brotan

**Decidido**

- **La llave cuesta más en los niveles altos:** 6 en los niveles 1 y 2, 8 en el 3 y el 4, 10 en el 5. Motivo: el nivel 4 se ganó en 2:50 con recursos de sobra.
- **Cada dos giros brotan escombros nuevos:** 2 en el tablero chico, 3 en el grande, lejos de la ciudad. Condición que puso el autor para encarecer la llave: "si hacemos eso, debemos que cada uno o dos cambios del mapa aparezcan nuevos recursos". Motivo: con una llave cara y un mapa que se vacía, una partida podía quedar sin forma de ganarse.
- **Tope: nunca hay más escombros que al empezar** (10 en el chico, 16 en el grande). Motivo: que esperar a que broten no sea mejor que salir a buscar.
- **Los brotes no se anuncian con coordenadas.** El registro dice que aparecieron, no dónde: hay que explorar para encontrarlos, y pueden caer en una zona ya vista, que el mapa recuerda como vacía.

---

## 2026-12-11 · Sesión 28: la ruleta de la despensa

**Hecho**

- El autor ganó el nivel 4 en 2:50, más rápido que el nivel 3 (4:38), con recursos de sobra y habiendo comprado mejoras del árbol.
- Propuso que la comida sobrante no vuelva siempre: "una ruleta de recuperación de comida al volver con más tiempo, como una apuesta".
- Ruleta de la despensa: al volver con raciones enteras de sobra, una de cada cuatro veces vuelven todas, dos de cada cuatro la mitad redondeada hacia arriba, y una de cada cuatro ninguna. Sale como aviso sobre el tablero y en el registro.

**Decidido**

- **La devolución automática duró un día.** Hacía gratis llevar raciones de más, y con eso mandar a los tres corredores a la vez sin riesgo. Era la causa más probable del nivel 4 en dos giros.
- **En promedio vuelve la mitad**, que era la corrección que el asistente iba a proponer; la ruleta del autor llega al mismo número con una decisión más interesante: cuánto margen llevar es ahora una apuesta.
- **La ruleta es determinista para una semilla y un instante**, como todo el azar del motor, así que las pruebas pueden verificarla.
- **Sin tocar todavía:** alejar y repartir las marcas en el tablero grande, y encarecer la llave en los niveles 4 y 5. Se decide después de ver cómo cambia la duración con la ruleta.

---

## 2026-12-11 · Sesión 27: cada corredor lleva su propia cuenta de raciones

**Decidido**

- **Una ración dura 6 segundos desde que sale ese corredor.** Idea del autor: "la comida se calcula 1 por tantos segundos; si regresa con tiempo de sobra, le sobra comida al volver". Antes las raciones se descontaban con el reloj general de la ciudad, y quien salía un segundo antes de la marca perdía una ración entera.
- **Al volver se devuelven las raciones enteras que sobran.** La que ya está empezada cuenta como gastada.

---

## 2026-12-11 · Sesión 25: menú de inicio

**Hecho**

- Propuesta del autor: elegir la dificultad en un menú de inicio en vez de un selector escondido en la ayuda.
- Menú de inicio con el nombre del juego, los cinco niveles con nombre y descripción (Aprendiz, Explorador, Cartógrafo, Veterano, Leyenda), el nivel recomendado marcado, y un botón para continuar la partida en curso si la hay. "Nueva partida" y "Otra partida" llevan al menú.
- Se quitó el selector de dificultad de la pestaña Ayuda.

**Decidido**

- **El jugador elige el nivel; el juego solo recomienda.** La recomendación sigue subiendo con cada victoria. Motivo: decidir por el jugador era cómodo para probar, pero es lo primero que cualquier juego deja elegir.
- **Abrir el juego siempre muestra el menú**, y si había una partida guardada ofrece continuarla. Un enlace con semilla entra directo, sin menú, para las pruebas y para compartir un mapa concreto.
- **Estado de la estrategia:** lo programable está terminado. Sin confirmar por el autor: que elegir corredor importe, que los eventos de facciones se entiendan, y los niveles 3 a 5. Sin hacer: pruebas con personas nuevas. No bloquean el inicio de la escena 3D.

---

## 2026-12-10 · Sesión 24: el árbol queda

**Decidido**

- **El autor confirma el árbol de conocimiento: "sí me gusta el árbol".** Pasa a ser parte definitiva del juego.
- **Se borra el código de la sala de mapas por hipótesis y de la mejora por corredor**, del motor, de las pruebas y de los estilos. Motivo: código sin uso es código que hay que mantener y que confunde al pasar a 3D. Queda en el historial de git.

---

## 2026-12-10 · Sesión 23: el árbol de conocimiento reemplaza a la sala de mapas

**Hecho**

- El autor dijo que las reacciones del laberinto en el momento del giro están bien así; que no vio ninguna P ni B; y que no usó el historial ni la sala de mapas. Propuso quitarlos o convertirlos en un árbol de mejoras "como en los videojuegos".
- Árbol de conocimiento de nueve mejoras en tres ramas (Corredores, Cartografía, Ciudad), en una pestaña propia, con un punto de aviso cuando hay algo que se puede comprar. Detalle en `docs/06-arbol-de-conocimiento.md`.
- Se quitó de la interfaz la sala de mapas por hipótesis y los botones de mejora por corredor.
- Un escombro pesado aparece siempre a la vista desde la ciudad, y las marcas borrosas quedan más cerca.

**Decidido**

- **Una herramienta que nadie usa en quince partidas se transforma o se quita.** La sala de mapas era correcta en el papel y no servía en la práctica.
- **Entender el laberinto se investiga, no se adivina.** La rama de Cartografía muestra en el tablero qué se movió, hacia dónde y qué va a cambiar. Motivo: en tiempo real, la información útil tiene que estar sobre el mapa.
- **Mejoras para todos los corredores, no por corredor.** Motivo: un árbol es de la ciudad. Los rasgos individuales siguen dando la diferencia entre personas.
- **Se levanta la exclusión del árbol de tecnología del primer documento**, con límite: es un árbol chico que reemplaza cosas. Uno grande sería una fase aparte.
- **La puerta de la fase 4 queda pasada para el autor**, con las reacciones solo en el giro.
- **Versión de reglas 5.**

**Siguiente**

- Que el autor juegue con el árbol. Pruebas con tres personas nuevas. Después, la escena 3D.

---

## 2026-12-10 · Sesión 22: primera partida del autor con la fase 4

**Hecho**

- El autor ganó en 5:18 de 8 minutos, nivel 1, patrón "corriente". Antes de estos cambios había ganado en 2:07.
- Lo que contó: "se me complicó un poco, a decir verdad", "sí se me alargó la partida", el laberinto "cambia cada 60 segundos y no siempre es igual", y "reacciona al momento de que se acaba el tiempo", no mientras los corredores corren.

**Decidido**

- **El objetivo de duración se cumple.** La partida pasó de dos giros a cinco, que es cuando el patrón, el historial y la sala de mapas empiezan a importar.
- **La puerta de la fase 4 pasa para el autor.** Describió al laberinto con verbos (cambia, reacciona) y notó cuándo lo hace. Falta confirmarlo con personas nuevas.
- **Observación abierta:** las reacciones ocurren solo en el momento del giro. Queda por decidir con el autor si eso está bien o si alguna reacción debería ocurrir en el momento, mientras los corredores están fuera.
- **Sin responder todavía:** si eligió o evitó a un corredor por su rasgo (puerta de la fase 3).

---

## 2026-12-10 · Sesión 21: los rasgos pesan y el laberinto responde

**Hecho**

- El autor decidió cerrar la estrategia antes de pasar a 3D.
- **Rasgos que pesan.** Dos hallazgos nuevos: escombros pesados (solo carga 4 o más, dan 4 materiales) y marcas borrosas (solo vista 2). El mapa trae las marcas claras justas y dos borrosas de reserva. Al elegir destino, el juego compara cuánto tardaría cada corredor disponible y avisa si el elegido no puede con el hallazgo.
- **Fase 4.** Tres reacciones del laberinto: se cierra si nadie sale en un giro, se abre y acelera si se explora mucho, y se queda con quien muere dentro. Aviso sobre el tablero cada vez. El giro deja de ser fijo: depende de la reacción.
- Documento `docs/05-el-laberinto-responde.md`. Pruebas para los hallazgos y las tres reacciones, incluida la garantía de que la ciudad nunca queda aislada.

**Decidido**

- **El conflicto al elegir corredor viene del mapa, no de una regla.** Motivo: en la primera partida de la fase 3 el autor usó a los tres sin pensar. Un rasgo solo importa si hay cosas que solo ese rasgo resuelve.
- **Las reacciones se explican al ocurrir.** El registro dice qué pasó y por qué. Motivo: la lección de los eventos de facciones, que nadie entendía. Que sean aprendibles no significa que sean un secreto.
- **Reemplazo de la tercera reacción del mapeo.** El mapeo hablaba de pasillos "marcados" donde había corredores durante un giro. Se cambió por "el laberinto se queda con quien muere": más simple, más visible y ata la fase 4 con la fase 3.
- **Versión de reglas 4.**

**Siguiente**

- Que el autor juegue. Puertas abiertas: fase 3 (¿evita mandar a alguien por quién es?) y fase 4 (¿describe al laberinto con verbos?).
- Pruebas con tres personas nuevas (fase 2).
- Con eso cerrado, fase 5: la escena 3D.

---

## 2026-12-10 · Sesión 20: el destino es 3D

**Decidido**

- **El juego final es en 3D.** Lo recordó el autor: lo que se construye ahora es la parte de estrategia, y después se lleva a 3D. La referencia visual sigue siendo Age of Empires: cámara desde arriba, ciudad y unidades con volumen.
- **El motor actual es la base de ese juego, no un borrador.** Toda la lógica (laberinto, giros, niebla, corredores, facciones) vive en `juego/motor.js` sin tocar la pantalla. Pasar a 3D es reemplazar la capa de dibujo, hoy un canvas 2D, por una escena 3D que lee el mismo estado.
- **Orden de trabajo:** primero cerrar la estrategia con cuadrados (fases 3 y 4), después la capa 3D (fase 5). Motivo: cada regla que cambia en 2D cuesta minutos; en 3D costaría también modelos y animaciones.
- **Propuesta técnica, a confirmar por el autor:** Three.js sobre la misma base web. Conserva el motor, las pruebas, la publicación y la instalación como aplicación. Godot queda como alternativa si se quiere un ejecutable nativo.

---

## 2026-12-10 · Sesión 19: la dificultad aleja la salida

**Hecho**

- El autor ganó en 2:07 de 8 minutos, con 1 punto entre materiales y conocimiento, sin usar la sala de mapas ni el historial. "No se sintió muy difícil." Vio moverse la balanza y saltar un aviso, pero no afectó a nadie porque los tres corredores estaban fuera.
- Aprobó tres cambios, ya implementados:
  1. **Más marcas y más lejos.** Las marcas necesarias dependen del nivel (4, 4, 5, 5, 6) y todas quedan a 5 o más celdas de la ciudad (7 o más en el tablero grande). El mapa tiene siempre dos marcas de sobra.
  2. **Tablero grande.** Desde el nivel 3 el laberinto mide 19 por 19. Los patrones conservan su distancia a la ciudad y el borde sigue siendo el borde; los grupos de la sala de mapas se nombran según el tamaño.
  3. **La llave.** Cruzar la salida exige una llave que se forja en la ciudad con 6 materiales. Sin ella, el corredor llega y se queda en la puerta.
- Las marcas ya no mueven la balanza; forjar la llave la inclina 2 hacia salir.
- Corregido un error que borraba la partida guardada si la página abría con una pestaña recordada.

**Decidido**

- **La dificultad tiene que alejar la victoria, no solo cambiar el patrón.** Motivo: si se gana en dos giros, el patrón nunca llega a importar y la fase 2 queda de adorno.
- **La llave ata la ciudad a la salida.** Motivo: los materiales eran opcionales. Ahora hacen falta al menos 6, lo que obliga a varios viajes de carga y da trabajo al corredor fuerte.
- **El tamaño del tablero es un valor del módulo que cada función pública fija desde el mapa que recibe.** Motivo: era la forma de no reescribir todas las firmas. Hay una prueba que juega una partida de 19 y después una de 15 para asegurar que no se contamina.
- **Versión de reglas 3.** Las victorias anteriores no cuentan para la dificultad automática: el autor vuelve a empezar en el nivel 1.

**Siguiente**

- Que el autor juegue el nivel 1 con marcas lejanas y llave, y un nivel 3 con el tablero grande.
- Sigue pendiente que los rasgos de los corredores pesen al elegir.

---

## 2026-12-10 · Sesión 18: guardado automático

**Hecho**

- El autor perdió una partida a medias al cambiar de conversación: la página se recargó y el juego no guardaba nada en curso.
- Ahora la partida se guarda sola en el navegador en cada segundo de juego y en cada orden, y también al ocultar o cerrar la página. Al volver, se recupera en pausa donde estaba. Al ocultarse la página, el juego se pausa solo.

**Decidido**

- **Una partida de 8 minutos no puede depender de que la página siga abierta.** Se guarda el estado completo del motor, que es un objeto plano; al ser el motor puro, recuperar es simplemente volver a cargarlo.
- **El guardado lleva la versión de reglas.** Una partida guardada con reglas viejas se descarta en vez de recuperarse rota.
- **Publicar una versión nueva recarga la página de quien esté jugando.** Con el guardado ya no se pierde la partida, pero conviene no publicar mientras el autor juega.

---

## 2026-12-10 · Sesión 17: primera partida del autor con la fase 3

**Hecho**

- El autor jugó una partida con la fase 3. Lo que contó: usó a los tres corredores sin sentir conflicto al elegir; vio alertas de "un corredor se va" pero no notó ningún cambio; no se le cayó nadie; no sabía qué era la balanza; y Noa se movía a saltos en vez de deslizarse.
- Corregido el salto: la animación usaba la velocidad general y no la del corredor, así que el rápido saltaba.
- Los eventos ahora dicen qué pasó, a quién y por qué, y dejan seleccionado al corredor afectado.
- La balanza se ve siempre, como una barra fina sobre el tablero.

**Decidido**

- **Una expedición sola ya no mueve la balanza.** Antes cada envío sumaba 1 hacia salir, así que jugar normal disparaba Impaciencia y Éxodo en cualquier partida. Ahora cuenta el ritmo por giro: un giro entero sin que nadie salga inclina hacia quedarse; cuatro o más expediciones en un giro, hacia salir. Motivo: la balanza tiene que reflejar un estilo de juego, no castigar la acción básica del juego.
- **Un evento sin consecuencia visible es ruido.** Si no hay nadie en la plaza para irse, el evento lo dice. Si alguien se va, lo nombra y lo selecciona.
- **Lo que importa para decidir tiene que estar a la vista.** La balanza estaba en una pestaña y el autor nunca la vio.
- **Pendiente reconocido: los rasgos no generan conflicto.** El autor usó a los tres sin pensar en quién era quién. La puerta de la fase 3 no pasa todavía. Idea para la próxima sesión: al elegir destino, comparar cuánto tardaría y cuánto cargaría cada corredor disponible, y que el laberinto tenga hallazgos que pidan un rasgo concreto.

**Siguiente**

- Que el autor juegue de nuevo y diga si los eventos y la balanza se entienden.
- Hacer que los rasgos pesen en la decisión.

---

## 2026-10-22 · Sesión 16: fase 3, cada persona cuenta

**Hecho**

- Corredores con rasgo (rápido, fuerte, buen ojo, sin destacar), tres atributos (velocidad, carga, vista), dos líneas de historia y vínculos entre ellos. Generador con 30 nombres, 12 orígenes y 11 parentescos. Mejora de atributos con conocimiento.
- Estados nuevos: caído, llevado, herido, de luto, muerto, se fue. Rescate a cuestas. Enfermería que acorta la recuperación.
- Facciones: balanza de −10 a +10 que se mueve con cada decisión, y cuatro eventos de umbral que pausan el juego.
- Interfaz: tarjetas con rasgo y estado, ficha al tocar, botones de mejora, balanza en la pestaña Ciudad, aviso de evento. Documento `docs/04-personas-y-facciones.md`.
- Pruebas para todo: atributos, visión, mejora, caer, rescatar, herir, morir, luto, balanza, los cuatro eventos.

**Decidido**

- **Nadie se "pierde" ya: cae, y se puede ir a buscar.** Motivo: es la mecánica que hace que una persona cuente. Rescatar cuesta raciones, tiempo y riesgo, y la decisión de no ir también pesa.
- **La muerte tiene consecuencia doble:** la balanza se inclina hacia quedarse, y quien tenía vínculo no sale por un minuto. Motivo: los vínculos existen para esto. Un nombre y una historia no bastan si perder a esa persona no cambia nada.
- **Un rasgo por corredor, y los tres iniciales distintos.** Motivo: la elección de a quién mandar tiene que ser evidente desde la primera partida: el rápido para el rescate, el de buen ojo para explorar, el fuerte para los escombros.
- **La balanza es un termómetro, no diplomacia.** Lo dice el mapeo desde el principio. Motivo: cuatro eventos bastan para que el estilo de juego tenga consecuencias.
- **El motor sigue siendo puro.** Se detectó y corrigió una mutación en el lugar de los corredores durante los rescates; las pruebas lo atraparon porque contaminaba estados anteriores.

**Siguiente**

- Que el autor y las personas nuevas jueguen. Puerta de la fase 3: ¿evitan mandar a un corredor concreto por quién es?

---

## 2026-10-22 · Sesión 15: el autor descubre una regla

**Hecho**

- El autor jugó con niebla, historial, marcas que hablan, sala de mapas por hipótesis y dificultad automática. Respuesta: **"sí descubrí una regla"**.

**Decidido**

- **La puerta de la fase 2 pasa para el autor.** La pregunta completa es sobre un jugador nuevo, así que la fase no se cierra todavía: falta probar con al menos tres personas que no conozcan el juego. Pero la mecánica central ("el laberinto se aprende") quedó validada por quien más partidas lleva, y ya no se toca hasta tener esas pruebas.

**Siguiente**

- Pruebas con tres personas nuevas. Lo que hay que anotar de cada una: si descubrió alguna regla, cuál, con qué herramienta, y en qué minuto.
- Mientras tanto, preparar la fase 3 ("cada persona cuenta") o la fase 1b (vista isométrica), según prefiera el autor.

---

## 2026-10-22 · Sesión 14: la sala de mapas responde hipótesis

**Hecho**

- La sala de mapas ya no pregunta "¿qué hace la fila 4?". El jugador arma una afirmación con un sujeto (un grupo como "las filas pares del norte" o "el borde", o una fila o columna suelta) y un predicado ("se mueven", "van hacia la derecha en cada giro", "van y vuelven", "se mueven solo en los giros pares", "no se mueven"). Cuesta 1 conocimiento y el laberinto responde **sí**, **no** o **en parte**, con el conteo ("2 de 3").
- Un "sí" sobre el sentido o el ritmo deja todas esas líneas marcadas en los bordes del tablero. Un "sí" a "se mueven" no marca nada, porque no dice hacia dónde.
- Las hipótesis hechas quedan listadas con su respuesta. Repetir una no cuesta.

**Decidido**

- **Preguntar por grupos es más barato que por líneas, si se acierta.** Una hipótesis correcta sobre un grupo de seis filas vale seis consultas de antes por un solo conocimiento. Motivo: premia pensar antes de preguntar. Quien pregunta línea por línea gasta todo el conocimiento; quien observa el historial y formula bien, no.
- **"En parte" dice cuántas.** Motivo: una respuesta "en parte" sin número sería frustrante; con el número, es una pista que ayuda a afinar la siguiente hipótesis.
- **Los grupos coinciden con cómo están construidos los patrones** (norte, sur, pares, impares, borde, cercanas, lejanas, columnas). Motivo: todo patrón de la biblioteca se puede describir completo con dos o tres hipótesis bien elegidas, y ninguna hipótesis es inútil para todos los patrones.

**Siguiente**

- Pruebas con personas nuevas y la puerta de la fase 2.

---

## 2026-10-22 · Sesión 13: dificultad según la partida

**Hecho**

- El patrón de cada partida se elige por nivel de dificultad, 1 a 5. En automático, el nivel es 1 más el número de victorias con las reglas actuales, hasta 5; en el nivel 5 se mezclan los dos niveles más altos. Se puede fijar a mano en la pestaña Ayuda.
- Al terminar la partida se revela el nombre y la dificultad del patrón, y si la próxima sube de nivel.
- Los registros de partida llevan versión de reglas, dificultad y nombre del patrón.

**Decidido**

- **Sube un nivel por victoria, nunca baja.** Motivo: una derrota ya castiga; bajar el nivel haría sentir que el juego se rinde por el jugador. Quien quiera repetir un nivel lo fija a mano.
- **Solo cuentan las victorias con las reglas actuales.** Los registros llevan un número de versión; las partidas anteriores a la biblioteca de patrones no suben el nivel. Motivo: el autor ya tiene diez victorias de versiones viejas y empezaría en 5 sin haber visto un patrón fácil.
- **El nombre del patrón se revela al final, nunca durante.** Motivo: es la recompensa de la deducción y además enseña el vocabulario para la próxima partida.

**Siguiente**

- Sala de mapas por hipótesis y pruebas con personas nuevas. Y la puerta de la fase 2, que la responde el autor.

---

## 2026-10-22 · Sesión 12: historial de giros y marcas que hablan

**Hecho**

- Historial completo de giros en la pestaña Mapas: un registro por giro con el mapa conocido de antes y las celdas que cambiaron a la vista. Flechas para recorrerlo. Al producirse un giro nuevo, vuelve al último.
- Las marcas dicen algo al leerse. La primera, la idea general del patrón ("aquí lo que se mueve son columnas, no filas"). Las siguientes, una línea que se mueve, sin decir hacia dónde, y con una señal si el ritmo es raro ("no siempre hacia el mismo lado", "no en todos los giros"). Lo leído se acumula en "Lo que dicen las marcas".
- Pruebas: orden y contenido de las pistas, lectura al pisar una marca, y un registro de historial por giro.

**Decidido**

- **Las marcas dan pistas parciales, no respuestas.** Nombran la línea pero no la dirección; la sala de mapas la confirma gastando conocimiento. Motivo: una marca que diera la respuesta completa dejaría sin sentido a la sala de mapas y al historial. Así cada herramienta aporta una parte: la marca dice dónde mirar, el historial muestra qué pasó, la sala confirma.
- **El orden de las pistas es por semilla, con la idea general siempre primero.** Motivo: la primera marca tiene que orientar; después da igual el orden.
- **El historial guarda solo lo que el jugador conocía**, no el mapa real. Motivo: igual que la niebla; la memoria del jugador es el material del misterio.

**Siguiente**

- Que el autor juegue con todo esto y responda la puerta de la fase 2: ¿descubre al menos una regla por su cuenta?
- Dificultad del patrón según la partida y pruebas con personas nuevas.

---

## 2026-10-22 · Sesión 11: biblioteca de reglas y pestañas

**Hecho**

- Biblioteca de doce patrones de giro, de dificultad 1 a 5, documentada en `docs/03-biblioteca-de-reglas.md`. Cada partida elige uno según la semilla.
- El motor ya no tiene la regla fija: un patrón es una lista de líneas (filas o columnas) con sentido y ritmo (fijo, alterna, cada dos). Pruebas para los doce: la ciudad nunca se mueve, el mapa no se rompe, los corredores siguen a su celda, y se genera un mapa válido con cada uno.
- La sala de mapas ahora pregunta por filas y columnas, y describe ritmos: "va y vuelve", "solo en giros pares".
- Interfaz en pestañas (Ciudad, Mapas, Registro, Ayuda) debajo de las órdenes. Tablero, corredores y órdenes caben en una pantalla de celular.

**Decidido**

- **Un patrón por partida, elegido al azar entre los doce.** Motivo: es lo más simple que hace que cada partida sea distinta. La ruta hablaba de componer 3 a 5 reglas; se deja para cuando se vea cómo se aprenden los patrones de a uno.
- **Las columnas también pueden moverse.** Motivo: amplía mucho el espacio de patrones sin agregar conceptos: la misma idea, en el otro eje.
- **Tres ritmos: fijo, alterna y cada dos.** Motivo: son los que se pueden descubrir comparando dos o tres giros seguidos. Ritmos más largos exigirían el historial de varios giros, que todavía no existe.
- **Lo que no está a la vista no se mueve de lugar en el mapa conocido.** Sigue igual que antes: la memoria del jugador no se actualiza sola. Motivo: si el mapa conocido siguiera el patrón, el juego estaría resolviendo el misterio por el jugador.
- **Pestañas en vez de una página larga.** Pedido del autor: "no me da la pantalla para subir y bajar mientras el tiempo corre". Motivo: en tiempo real, lo que se necesita para decidir tiene que estar a la vista sin scroll. Construcción, mapas, registro y ayuda se abren solo cuando se necesitan.

**Siguiente**

- Que el autor juegue partidas con patrones distintos y diga si llega a identificar alguno.
- Historial de varios giros y pistas en palabras en las marcas.

---

## 2026-10-22 · Sesión 10: giros cada minuto

**Decidido**

- **El laberinto gira cada 60 segundos** (antes 36). Pedido del autor: "suceden a cada rato". Motivo: para aprender un patrón hay que poder observar un estado, planear con él y ver el siguiente. Con 8 minutos de partida quedan 8 giros, suficientes para que el patrón se repita y se note.

---

## 2026-10-22 · Sesión 9: comparar sin tapar, y la sala de mapas

**Hecho**

- El autor probó "Antes del giro": le sirvió para ver qué había descubierto, pero no para entender los giros, porque la vista tapaba la partida.
- Reemplazado por un mapa pequeño permanente debajo del tablero con el laberinto como se conocía antes del último giro, con las celdas cambiadas marcadas en los dos mapas y una nota que dice en qué filas.
- Sala de mapas: se elige una fila y se gasta 1 conocimiento para saber si se mueve a la derecha, a la izquierda o no se mueve. Lo confirmado queda marcado en los bordes del tablero.
- Una partida más del autor con niebla: victoria al tick 166, con taller y un perdido.

**Decidido**

- **Comparar, no reemplazar.** Dos mapas a la vez, el grande presente y el chico pasado. Motivo: aprender un patrón es comparar, y no se puede comparar lo que no se ve junto.
- **La sala de mapas responde preguntas directas por fila, a 1 conocimiento cada una.** Motivo: el conocimiento viene de las marcas, que son seis por mapa y cuatro hacen falta para la salida, así que cada pregunta compite con el atajo y hay que elegir qué filas importan. Es la versión mínima de "confirmar hipótesis"; si funciona, en la biblioteca de reglas las preguntas serán sobre reglas y no sobre filas.
- **El panel de órdenes vuelve a estar pegado a las tarjetas de corredores.** Motivo: con los paneles nuevos había quedado lejos del tablero.

**Siguiente**

- Preguntarle al autor si con el mapa chico y la sala de mapas entiende los giros.
- Biblioteca de reglas de patrón para que cada partida sea distinta.

---

## 2026-10-22 · Sesión 8: la puerta de la fase 1 pasa con niebla; los giros se sienten aleatorios

**Hecho**

- El autor jugó tres partidas con niebla: tiempo agotado, victoria al final y derrota rápida. Por primera vez los resultados varían.
- Respondió la puerta: **ahora sí jugaría 20 minutos**, porque "tengo que ir aprendiendo poco a poco cuánto gasto o no". Los giros, en cambio, **se sintieron aleatorios**.
- Aplicado lo que pidió: partida de 8 minutos y reclutar corredores. Además, margen de raciones por zona sin explorar, y dos herramientas para que los giros se puedan aprender: las celdas a la vista que cambiaron se marcan unos segundos y el registro dice en qué filas, y un botón "Antes del giro" muestra el mapa como se conocía antes del último giro.

**Decidido**

- **La puerta de la fase 1 se da por superada con la niebla.** El bucle base es divertido cuando hay algo que descubrir. Se deja constancia en la issue #2, que queda cerrada.
- **Partida de 8 minutos** (480 ticks). Motivo: explorar a oscuras necesita tiempo; con 6 minutos una partida se agotó sin encontrar la salida.
- **Reclutar corredores: 3 materiales y 2 comida, hasta 6 vivos.** Motivo: perder a los tres terminaba la partida de golpe. El costo en materiales compite con el huerto y el taller, así que sigue doliendo.
- **Margen de raciones por niebla: una ración más por cada 4 celdas sin explorar en la ida.** Motivo: la ruta supone transitable lo desconocido; sin margen, las paredes escondidas mataban corredores sin aviso.
- **Primer paso del "historial de giros" de la fase 2:** comparar antes y después del último giro, solo con lo que estaba a la vista. Motivo: aprender una regla exige ver qué cambió. Se marcan las celdas y se nombran las filas, pero no la dirección: eso lo deduce el jugador.
- **Los corredores ocupan la plaza de tres en tres.** Motivo: con reclutas, la fila única no alcanzaba.

**Siguiente**

- Que el autor juegue y diga si con "Antes del giro" logra descubrir el patrón. Si no, el siguiente paso es un historial de varios giros y la sala de mapas para confirmar hipótesis.
- Biblioteca de reglas de patrón, para que cada partida tenga una regla distinta.

---

## 2026-10-22 · Sesión 7: la fase 1 no pasa su puerta, y se sabe por qué

**Hecho**

- El autor respondió la puerta de la fase 1 tras ocho partidas: **no jugaría 20 minutos seguidos, se vuelve repetitivo**. La única duda real vino de las flechas del borde, que no entendió. Lo obvio: esperar a que la salida tuviera ruta.
- Sus dos propuestas: ir descubriendo el mapa, y que la salida no aparezca hasta tener todas las pistas. Son el contenido de la fase 2.
- Implementado en el motor y la interfaz: niebla de guerra, regla del giro oculta y salida invisible hasta leer 4 marcas.

**Decidido**

- **La fase 1 se cierra como "no pasa, causa identificada".** La causa es información completa: con el mapa y la regla a la vista, la partida se resuelve mirando. No se arregla con números; se arregla con descubrimiento. Por eso se pasa a la fase 2 sin más ajustes de balance.
- **Niebla de guerra.** Al inicio solo se conoce el entorno de la ciudad. Cada corredor destapa un radio de una celda a su paso. Lo visto se recuerda. Motivo: cada partida se vuelve distinta y mandar un corredor a lo desconocido es una decisión con riesgo real.
- **Las rutas se planifican con lo que se sabe, suponiendo transitable lo desconocido.** Si el corredor se topa con una pared real, se detiene, la destapa y replanifica al segundo siguiente. Si el destino resulta ser pared, se queda esperando órdenes. Motivo: el corredor no puede saber más que el jugador; si usara el mapa real, filtraría información.
- **La regla del giro es oculta.** Se quitaron las flechas y el sombreado de filas. El reloj sigue diciendo cuándo gira; cuáles filas y hacia dónde se descubre observando. Lo visto antes del último giro se dibuja apagado porque puede haber cambiado. Motivo: es el pilar "el laberinto se aprende", y además elimina la confusión de las flechas.
- **La salida es invisible hasta leer 4 marcas.** Al leer la cuarta, el registro dice dónde está y aparece en el mapa. Motivo: propuesta directa del autor; reemplaza el "sello" de la sesión 6 con algo más claro.
- **Las pruebas con información completa usan `revelarTodo`.** Motivo: la verificación de "la salida es alcanzable" sigue valiendo, pero el bot debe ver el mapa real para hacerla.

**Siguiente**

- Que el autor juegue con niebla y responda de nuevo la puerta: ¿jugaría 20 minutos seguidos?
- Fase 2 propiamente dicha: historial de giros y biblioteca de reglas de patrón, cuando la niebla esté validada.

---

## 2026-10-22 · Sesión 6: seis partidas del autor y la salida sellada

**Hecho**

- El autor jugó seis partidas y pegó el registro (guardado en `fase-1/partidas/2026-10-22-autor.json`). Resultado: una derrota por comida con la economía vieja y cinco victorias, cuatro de ellas antes del tick 90, es decir, en el primer giro.
- Lectura: la estrategia dominante era esperar el primer giro y mandar un corredor directo a la salida. Materiales, huerto y taller casi no importaban. El juego era fácil y corto.
- También preguntó para qué sirve el taller, porque no notaba el cambio. El mensaje del registro decía "3 celdas por turno", una frase vieja de la versión por turnos.

**Decidido**

- **La salida está sellada hasta leer 4 marcas.** Un corredor que llega a la S sin las marcas se queda ahí y el registro lo explica. Un aviso sobre el tablero muestra "Salida sellada: 2 de 4 marcas" y la S se pinta gris hasta que se abre. Motivo: obliga a explorar antes de salir, hace que los viajes cuesten raciones y que el huerto y el taller tengan sentido. Es la versión simple de la regla de la fase 2 (salir exige conocer el patrón), adelantada porque el juego la necesita ya.
- **El taller se explica donde se usa.** El botón dice "velocidad ×2", el registro dice que los viajes duran la mitad y la estimación de raciones ya lo refleja. El movimiento de dos celdas por segundo ahora se interpola y se ve fluido.
- **La comida muestra su ritmo** ("+1 cada 6 s") al lado del número, para que se entienda que esperar también produce.
- **Los registros de partida van al repositorio**, en `fase-1/partidas/`, una tanda por archivo, con una lectura corta en el README de la carpeta. Motivo: son la evidencia de cada ajuste de balance.

**Siguiente**

- Que el autor juegue de nuevo con la salida sellada. Preguntas: ¿cuántas partidas gana?, ¿cuánto duran?, ¿el huerto y el taller ahora pesan?

---

## 2026-10-22 · Sesión 5: primer ajuste con partidas reales

**Hecho**

- GitHub Pages activado por el autor y publicación funcionando. El juego vive en https://vl4n.github.io/El-claro/ y se instala como aplicación.
- Primer comentario del autor tras jugar: "hay muy poca comida para conseguir materiales, y no sé cuántas raciones darle para que no se pierda".
- Corrección en dos frentes: información y economía.

**Decidido**

- **El juego recomienda las raciones.** Al elegir destino muestra celdas de ida, de vuelta, segundos totales y las raciones recomendadas (ida y vuelta más una de margen por si gira el laberinto), y preselecciona ese número. Motivo: la decisión "mando ahora o espero" solo es interesante si el jugador sabe cuánto cuesta el viaje. Antes era adivinar.
- **Cada corredor fuera muestra cuánto tiempo le queda y avisa en rojo si no le alcanza para volver.** Motivo: perder un corredor tiene que ser una decisión que se vio venir, no una sorpresa.
- **Economía: comida inicial 14, la ciudad produce 3 y consume 2** (antes 10, 2 y 2). Motivo: con producción neta cero, la comida inicial era el único presupuesto y se agotaba en dos viajes. Ahora crece 1 cada 6 segundos: esperar tiene valor real, y el huerto sigue siendo la mejora importante. Máximo de raciones por viaje: 10.
- **Se mantiene que el corredor sin raciones se pierde.** Motivo: es el costo que da peso a la decisión. Se revisa si en las siguientes partidas sigue sintiéndose injusto aun con la información nueva.

**Siguiente**

- Que el autor vuelva a jugar con estos cambios y diga si la comida sigue sintiéndose corta.

---

## 2026-10-21 · Sesión 4: aplicación instalable

**Hecho**

- El juego se instala como aplicación en el celular: manifiesto web, iconos y un trabajador de servicio que lo guarda para abrirlo sin conexión y busca la versión nueva cuando hay red.
- Tema oscuro: la interfaz y el tablero siguen el tema del sistema.
- Empaquetador a un solo archivo HTML con el motor incrustado, para compartir sin servidor o publicarlo como página privada en claude.ai.

**Decidido**

- **La base del juego es web y lo será hasta el final.** Lo que cambia por plataforma es el envoltorio: aplicación web instalable ahora, Capacitor para las tiendas y Tauri o Electron para PC en la fase 6. Motivo: una sola base de código, probada automáticamente, publicada sin costo. Godot solo si en la fase 5 hiciera falta algo que el navegador no da.
- **GitHub Pages necesita que el repositorio sea público** en el plan gratuito. Queda en manos del autor: hacerlo público, o jugar desde la página privada en claude.ai que mantiene el asistente.
- **Los minutos de GitHub Actions no son un problema:** el flujo corre solo cuando cambia la carpeta del juego y dura uno o dos minutos, contra 2.000 al mes del plan gratuito.

**Siguiente**

- Decidir visibilidad del repositorio. Jugar 10 partidas. Responder la puerta de la fase 1.

---

## 2026-10-21 · Sesión 3: tiempo real

**Hecho**

- El motor avanza en ticks de un segundo: economía y raciones cada 6, giro cada 36, partida de 6 minutos. Las pruebas se adaptaron y pasan.
- La interfaz corre sola con botón de Jugar/Pausa, velocidad ×1 o ×2, barra espaciadora para pausar y movimiento interpolado de los corredores.
- Mapeo y ruta actualizados al nuevo bucle.

**Decidido**

- **Tiempo real con pausa, un solo jugador.** Es la idea original del autor: "que pase todo a la vez, como Age of Empires, pero en el laberinto". Motivo para la pausa: la habilidad que se quiere premiar es decidir, no reaccionar. La pausa deja pensar y la presión sigue viniendo del reloj del giro y de las raciones.
- **El motor sigue siendo discreto.** Un tick por segundo, como función pura. Motivo: se prueba sin navegador, la pausa es trivial y la velocidad ×2 es solo cambiar el reloj.
- **Sobre el aspecto visual "tipo Age of Empires":** se separó en tres cosas. La vista isométrica la hace el asistente con arte por código, como fase 1b opcional. El arte con acabado profesional queda para la fase 5 y requiere arte generado (con créditos del autor) o una persona que dibuje. El tiempo real ya está resuelto.
- **Un prototipo es simple a propósito.** Motivo: se construye lo mínimo para responder una sola pregunta (¿es divertido el dilema central?) antes de invertir en arte, ciudad grande o narrativa. Todo lo demás viene en las fases siguientes, una capa por fase.

**Siguiente**

- Activar GitHub Pages (lo hace el autor) y jugar 10 partidas.
- Si la puerta pasa: fase 1b, vista isométrica.

---

## 2026-10-21 · Sesión 2: el prototipo pasa a código

**Hecho**

- Motor del juego como lógica pura en `juego/motor.js`: generación de mapas verificada, giro del laberinto, caminos, expediciones, raciones, hallazgos, construcción, atajo y fin de partida.
- Pruebas automáticas en `juego/pruebas.mjs`: generación, giro, salida alcanzable, casos de la ciudad y 40 partidas al azar sin errores.
- Interfaz para celular en `juego/index.html`, probada con Playwright en un viewport de 390 píxeles.
- Flujo de GitHub Actions que corre las pruebas y publica `juego/` en GitHub Pages.
- Registro automático de partidas en el navegador (resultado, turno, duración, puntos) con botón para copiarlo.

**Decidido**

- **Motor: web (HTML, JavaScript y canvas), sin frameworks.** Motivo: el autor juega desde el celular, el asistente puede probarlo con un navegador automatizado, y GitHub Pages lo publica gratis. Godot queda como opción para la fase 5 si hace falta.
- **La fase 0 en papel deja de ser obligatoria.** Motivo: un prototipo digital que se corrige en horas vale más que uno en papel. La puerta de decisión sigue en pie, pero se responde jugando el prototipo.
- **Reparto de trabajo: el asistente programa, prueba y documenta; el autor juega, decide y provee lo que el asistente no puede hacer** (jugar con personas, criterio de diversión, arte final).
- **Tamaño 15x15, ciudad 3x3 en el centro, 24 turnos, giro cada 4.** Motivo: es el alcance de la fase 1 en la ruta. Se incluyó la salida como victoria aunque la ruta decía "sin victoria todavía", porque es el ancla de la tensión y cuesta casi nada.
- **Giro en dos sentidos.** Las filas pares del norte van a la derecha y las del sur a la izquierda, y las tres filas de la ciudad no se mueven. Motivo: con una sola dirección la ciudad quedaba en una fila móvil. Además, "el laberinto gira alrededor de la ciudad" se entiende de un vistazo.
- **Economía: comida 10, la ciudad produce 2 y consume 2.** Las raciones son el único gasto y el huerto el único ingreso extra. Derrota si la ciudad pasa dos turnos seguidos en cero. Motivo: con consumo mayor a producción las partidas morían de hambre antes de que la salida se abriera; con esto, la comida es un presupuesto finito que el jugador decide cómo gastar.
- **Los corredores parten desde la celda de la ciudad más cercana al destino y no se pueden enviar a la ciudad.** Motivo: corrige un error donde un corredor "volvía" sin haber salido.
- **El generador de mapas rechaza mapas malos:** salida cerrada al inicio, abierta entre 2 y 4 de los 6 giros, a entre 10 y 16 pasos, ciudad nunca aislada, hallazgos alcanzables. Motivo: la misma lógica que en el tablero de papel, ahora automática.

**Siguiente**

- Activar GitHub Pages en el repositorio (Settings, Pages, Source: GitHub Actions). Lo hace el autor.
- Jugar al menos 10 partidas y copiar el registro a la issue de la fase 1.
- Responder la pregunta de la fase 1: ¿jugarías 20 minutos seguidos sin obligación?

---

## 2026-09-19 · Sesión 1: de la idea al prototipo de papel

**Hecho**

- Se discutió la idea inicial: juego de estrategia estilo Maze Runner, laberinto con una ciudad adentro.
- Se escribió el mapeo del juego (`docs/01-mapeo-del-juego.md`) y la ruta por fases (`docs/02-ruta-de-desarrollo.md`).
- Se creó este repositorio, separado del mod de Project Zomboid donde nació la conversación.
- Se preparó todo el material de la fase 0: reglas en una página, tablero imprimible en cinco estados, plantilla de registro y scripts de verificación.
- Se montó el seguimiento en GitHub: una issue por fase con entregables y puerta de decisión, sub-issues por partida para la fase 0, y la issue de diario.
- Se intentó marcar hitos con etiquetas de git, pero el entorno de trabajo no permite subirlas. Los hitos quedan registrados como issues de fase cerradas.

**Decidido**

- **Nombre provisional: El Claro** (la ciudad) y **El Muro** (el laberinto). Motivo: nombres neutros que no remiten a Maze Runner y se pueden cambiar sin costo.
- **Cuatro pilares** como filtro de ideas: el laberinto se aprende, cada persona cuenta, adentro y afuera se afectan, la presión viene del reloj. Motivo: evitar que el proyecto sea dos juegos pegados.
- **Distancia explícita de Maze Runner.** Se toma solo la mecánica del laberinto cambiante. Motivo: identidad propia y menos riesgo de parecer un fan game.
- **Solo tres recursos** (comida, materiales, conocimiento) y **materiales solo del laberinto**. Motivo: obligar a salir; es la dependencia que sostiene el bucle.
- **Fase 0 en papel antes de programar.** Motivo: validar el dilema "mando ahora o espero" cuesta una semana en papel y un mes en código.
- **Regla de cambio de la fase 0:** las filas pares se desplazan una celda a la derecha cada tres turnos. Motivo: es la regla más simple que produce rutas que aparecen y desaparecen y que un jugador puede predecir.
- **Diseño del tablero por búsqueda con script**, no a mano. Motivo: garantizar que la salida esté cerrada al inicio (turnos 1 a 3), abierta en los turnos 4 a 9 y 13 a 15, y cerrada en 10 a 12, con la ciudad nunca aislada.
- **Los corredores en filas pares se mueven con la fila.** Motivo: el cambio nunca mata directamente; el riesgo real es quedarse sin raciones lejos de la ciudad. Eso mantiene el foco en la decisión, no en la suerte.
- **Autor de los commits: DIAF.** Motivo: es el proyecto del autor, no del asistente. Los dos primeros commits quedan con el nombre "claude" porque reescribirlos requiere un push forzado que se dejó en manos del autor.
- **Motor: sin decidir.** Se decide en la fase 1. Recomendación en pie: Godot 4, con HTML y JavaScript como alternativa.

**Siguiente**

- Imprimir el tablero y jugar cinco partidas (issues #9 a #13).
- Subir un registro por partida a `fase-0/partidas/`.
- Revisar la puerta de decisión (issue #14) y cerrar la fase 0 (issue #1).
