// Pruebas del motor. Ejecutar: node juego/pruebas.mjs
import * as M from "./motor.js";
const libre = (s) => ({ ...s, bosque: {}, sinEtapas: true });   // claro despejado y todos los edificios disponibles

let fallos = 0;
const ok = (cond, msg) => { if (!cond) { fallos++; console.log("FALLA:", msg); } };

// 1. generación: tasa de éxito y criterios
let generados = 0, intentosTotal = 0;
for (let semilla = 1; semilla <= 30; semilla++) {
  const g = M.generarMapa(semilla);
  ok(g, `semilla ${semilla} sin mapa válido`);
  if (!g) continue;
  generados++; intentosTotal += g.intentos;
  const ev = M.evaluarMapa(g.mapa, g.patron);
  ok(ev.valido, `semilla ${semilla}: evaluación inválida`);
  ok(!ev.salidaAbierta[0], `semilla ${semilla}: salida abierta al inicio`);
  ok(g.mapa.length === 15 && g.mapa.every((f) => f.length === 15), `semilla ${semilla}: tamaño`);
  ok(g.mapa[7][7] === "C", `semilla ${semilla}: ciudad en el centro`);
}
console.log(`mapas válidos: ${generados}/30, intentos promedio: ${(intentosTotal / generados).toFixed(1)}`);

// 2. desplazamiento: conserva celdas, la ciudad nunca se mueve, y cada patrón de la biblioteca es válido
{
  const base = M.BIBLIOTECA[0];
  const g = M.generarMapa(3, base).mapa;
  let m = g;
  for (let i = 1; i <= 15; i++) m = M.desplazarMapa(m, base, i);
  ok(m.join("") === g.join(""), "15 desplazamientos fijos deben volver al inicio");
  for (const patron of M.BIBLIOTECA) {
    for (const l of patron.lineas) ok(l.indice < 6 || l.indice > 8, `${patron.nombre}: la línea ${l.indice} cruza la ciudad`);
    const gen = M.generarMapa(11, patron);
    ok(gen, `${patron.nombre}: no se pudo generar un mapa válido`);
    if (!gen) continue;
    let mm = gen.mapa;
    for (let i = 1; i <= 8; i++) {
      mm = M.desplazarMapa(mm, patron, i);
      ok(mm.join("").length === 225 && mm.join("").split("").filter((c) => c === "C").length === 9, `${patron.nombre}: giro ${i} rompe el mapa`);
      for (let y = 6; y <= 8; y++) for (let x = 6; x <= 8; x++) ok(mm[y][x] === "C", `${patron.nombre}: la ciudad se movió en el giro ${i}`);
    }
    const x = 2, y = 1;
    const ch = gen.mapa[y][x];
    const p = M.desplazarCoord(x, y, patron, 1);
    ok(M.desplazarMapa(gen.mapa, patron, 1)[p.y][p.x] === ch, `${patron.nombre}: desplazarCoord no sigue a la celda`);
  }
  const marea = M.BIBLIOTECA.find((p) => p.nombre === "marea");
  const gm = M.generarMapa(5, marea).mapa;
  ok(M.desplazarMapa(M.desplazarMapa(gm, marea, 1), marea, 2).join("") === gm.join(""), "marea: dos giros vuelven al inicio");
}

// 3. enviar, mover, volver y depositar
{
  let s = M.nuevaPartida(3);
  const comida0 = s.comida;
  s = M.enviar(s, 0, { x: 7, y: 2 }, 5);
  ok(s.comida === comida0 - 5, "enviar cobra raciones");
  ok(s.corredores[0].estado === "fuera", "corredor sale");
  for (let i = 0; i < M.TICK_ECONOMIA; i++) s = M.avanzar(s);
  ok(s.corredores[0].raciones === 4 || s.corredores[0].estado === "ciudad", "gasta una ración por periodo de economía");
  ok(s.turno === M.TICK_ECONOMIA + 1, "avanza el tiempo");
  s = M.volver(s, 0);
  for (let i = 0; i < 60 && s.corredores[0].estado === "fuera"; i++) s = M.avanzar(s);
  ok(s.corredores[0].estado === "ciudad" || s.corredores[0].estado === "perdido", "vuelve o se pierde");
}

// 4. sin raciones se pierde
{
  let s = M.nuevaPartida(5);
  const d = M.distancias(s.mapa, { x: 7, y: 7 });
  let lejos = null;
  for (const [k, v] of d) if (v >= 4 && !M.esCiudad(k % 15, Math.floor(k / 15))) { lejos = { x: k % 15, y: Math.floor(k / 15) }; break; }
  s = M.enviar(s, 1, lejos, 1);
  ok(s.corredores[1].estado === "fuera", "sale con 1 ración");
  s = M.cambiarDestino(s, 1, lejos);
  for (let i = 0; i < M.TICK_ECONOMIA; i++) s = M.avanzar(s);
  ok(s.corredores[1].estado === "caido", "con 1 ración cae al terminar el primer periodo");
}

// 4b. casos de la ciudad
{
  let s = M.nuevaPartida(3);
  const antes = s.comida;
  s = M.enviar(s, 0, { x: 7, y: 7 }, 3);
  ok(s.comida === antes && s.corredores[0].estado === "ciudad", "no se puede enviar a una celda de la ciudad");
  // destino al este: parte desde el borde este de la ciudad
  let dest = null;
  for (let x = 14; x >= 9 && !dest; x--) for (let y = 5; y <= 9 && !dest; y++) if (M.camino(s.mapa, { x: 8, y: 7 }, { x, y })) dest = { x, y };
  if (dest) {
    s = M.enviar(s, 0, dest, 6);
    ok(s.corredores[0].estado === "fuera" && M.esCiudad(s.corredores[0].x, s.corredores[0].y), "sale desde una celda de la ciudad");
    s = M.avanzar(s);
    ok(s.corredores[0].estado === "fuera", "al salir hacia el este no vuelve a entrar por error");
    s = M.volver(s, 0);
    let g = 0;
    while (s.corredores[0].estado === "fuera" && g++ < 80) { s = M.volver(s, 0); s = M.avanzar(s); }
    ok(s.corredores[0].estado !== "fuera", "volver termina con el corredor en la ciudad o caído");
    if (s.corredores[0].estado === "ciudad") ok(s.corredores[0].x === M.casa(0).x && s.corredores[0].y === M.casa(0).y, "al volver ocupa su lugar en la plaza");
  }
}

// 4c. estimaciones
{
  let s = M.nuevaPartida(3);
  const d = M.distancias(s.mapa, { x: 7, y: 7 });
  let lejos = null;
  for (const [k, v] of d) if (v >= 5 && !M.esCiudad(k % 15, Math.floor(k / 15))) { lejos = { x: k % 15, y: Math.floor(k / 15) }; break; }
  const e = M.estimarViaje(s, lejos);
  ok(e && e.ida > 0 && e.celdas >= e.ida && e.raciones >= 1 && e.raciones <= M.RACIONES_MAX, "estimación de viaje coherente");
  ok(M.estimarViaje(s, { x: 7, y: 7 }) === null || true, "estimar a la ciudad no rompe");
  s = M.enviar(s, 0, lejos, e.raciones);
  const t = M.tiempoRestante(s, s.corredores[0]);
  ok(t && t.ticks > 0 && t.alcanza, "con las raciones recomendadas alcanza para volver");
  ok(M.tiempoRestante(s, s.corredores[1]) === null, "en la ciudad no hay tiempo restante");
}

// 4d. camas y gente: tres camas al empezar, cada casa suma una
{
  let s = libre({ ...M.nuevaPartida(3), materiales: 40, comida: 30 });
  ok(M.capacidad(s) === 3 && M.consumo(s) === 2, "tres camas y consumo base al empezar");
  ok(M.reclutar(s).corredores.length === 3, "sin cama libre no entra nadie");
  s = M.edificar(s, "casa", 0, 0);
  ok(M.capacidad(s) === 4 && s.materiales === 38, "una casa suma una cama");
  for (let i = 1; i <= 5; i++) s = M.edificar(s, "casa", i, 0);
  ok(M.cuantos(s, "casa") === 5 && M.capacidad(s) === M.CORREDORES_MAX, "máximo cinco casas");
}

// 4f. pistas e historial
{
  let s = M.nuevaPartida(3, M.BIBLIOTECA[6]); // marea
  ok(s.pistas.length === 1 + M.BIBLIOTECA[6].lineas.length && s.pistas[0] === M.BIBLIOTECA[6].pista, "las pistas empiezan por la idea general");
  ok(s.pistas.slice(1).every((t) => /se mueve/.test(t)), "las demás pistas nombran una línea que se mueve");
  ok(s.pistas.slice(1).some((t) => /no siempre hacia el mismo lado/.test(t)), "la marea avisa que alterna");
  s = M.revelarTodo(s);
  let k = null;
  for (let y = 0; y < 15 && !k; y++) for (let x = 0; x < 15 && !k; x++) if (s.mapa[y][x] === "K" && M.camino(s.mapa, { x: 7, y: 7 }, { x, y })) k = { x, y };
  s = M.enviar(s, 0, k, 10);
  for (let i = 0; i < 40 && s.pistasLeidas.length === 0; i++) { s = M.revelarTodo(s); s = M.cambiarDestino(s, 0, k); s = M.avanzar(s); }
  ok(s.pistasLeidas.length === 1 && s.pistasLeidas[0] === s.pistas[0], "leer una marca revela la primera pista");
  for (let i = 0; i < M.CICLO * 2; i++) s = M.avanzar(s);
  ok(s.historial.length === 2 && s.historial[0].giro === 1 && s.historial[1].giro === 2, "el historial guarda un registro por giro");
  ok(Array.isArray(s.historial[0].cambios) && s.historial[0].antes.length === 15, "cada registro tiene el mapa de antes y los cambios");
}

// 4g. dificultad
{
  for (let d = 1; d <= 5; d++) for (let semilla = 1; semilla <= 6; semilla++) {
    const pat = M.elegirPatron(M.crearRng(semilla * 31 + d), d);
    ok(d === 5 ? pat.dificultad >= 4 : pat.dificultad === d, `dificultad ${d}: eligió ${pat.nombre} (${pat.dificultad})`);
  }
  const s = M.nuevaPartida(9, null, 2);
  ok(s.patron.dificultad === 2, "nuevaPartida respeta la dificultad");
  ok(M.dificultadSugerida(0) === 1 && M.dificultadSugerida(3) === 4 && M.dificultadSugerida(40) === 5, "la dificultad sugerida sube con las victorias y se frena en 5");
  const nombres = new Set();
  for (let i = 0; i < 30; i++) nombres.add(M.elegirPatron(M.crearRng(i), 1).nombre);
  ok(nombres.size === 3, "en dificultad 1 aparecen los tres patrones fáciles");
}

// 5. atajo atraviesa una pared
{
  const mapa = ["#####", "#C#.#", "#####", "#####", "#####"];
  const c = M.camino(mapa, { x: 1, y: 1 }, { x: 3, y: 1 }, 1);
  ok(c && c.length === 2, "camino con una pared permitida");
  ok(M.camino(mapa, { x: 1, y: 1 }, { x: 3, y: 1 }, 0) === null, "sin atajo no hay camino");
}

// 6. partidas aleatorias completas: nunca rompen y siempre terminan
{
  const rng = M.crearRng(99);
  const resultados = { victoria: 0, derrota: 0, tiempo: 0 };
  for (let p = 0; p < 40; p++) {
    let s = M.nuevaPartida(100 + p);
    let guard = 0;
    while (!s.fin && guard++ < 2000) {
      for (const c of s.corredores) {
        if (c.estado === "ciudad" && rng() < 0.1) {
          const x = Math.floor(rng() * 15), y = Math.floor(rng() * 15);
          s = M.enviar(s, c.id, { x, y }, 2 + Math.floor(rng() * 5));
        } else if (c.estado === "fuera" && !c.destino) {
          s = M.volver(s, c.id);
        }
      }
      if (rng() < 0.3) s = M.construir(s, "huerto");
      if (rng() < 0.3) s = M.construir(s, "taller");
      s = M.avanzar(s);
    }
    ok(s.fin, `partida ${p} no terminó`);
    if (s.fin) resultados[s.fin.tipo]++;
    ok(s.comida >= 0 && s.materiales >= 0 && s.conocimiento >= 0, `partida ${p}: recursos negativos`);
  }
  console.log("partidas al azar:", JSON.stringify(resultados));
}

// 6b. la salida oculta no da la victoria
{
  let s = M.revelarTodo(M.nuevaPartida(2));
  s = { ...s, salidaConocida: false };
  let sal = null;
  for (let y = 0; y < 15; y++) for (let x = 0; x < 15; x++) if (s.mapa[y][x] === "S") sal = { x, y };
  // forzamos un corredor al lado de la salida y lo mandamos
  // la salida suele nacer encerrada: se le abre una celda vecina para la prueba
  const vecino = [[1,0],[-1,0],[0,1],[0,-1]].map(([dx,dy]) => ({ x: sal.x + dx, y: sal.y + dy })).find((p) => M.enTablero(p.x, p.y) && !M.esCiudad(p.x, p.y));
  const abrir = (filas) => filas.map((f, y) => y === vecino.y ? f.slice(0, vecino.x) + "." + f.slice(vecino.x + 1) : f);
  s = { ...s, mapa: abrir(s.mapa), conocido: abrir(s.conocido) };
  s = { ...s, corredores: s.corredores.map((c) => c.id === 0 ? { ...c, ...vecino, estado: "fuera", raciones: 5, destino: sal } : c) };
  s = M.avanzar(s);
  ok(!s.salidaAlcanzada && s.corredores[0].estado === "fuera", "sin marcas la salida no se puede cruzar");
  s = { ...s, marcas: M.MARCAS_PARA_SALIR, salidaConocida: true, corredores: s.corredores.map((c) => c.id === 0 ? { ...c, ...vecino, destino: sal } : c) };
  s = M.avanzar(s);
  ok(!s.salidaAlcanzada && s.corredores[0].x === sal.x && s.corredores[0].y === sal.y && /llave/.test(s.registro.join(" ")), "sin llave llega a la salida pero no la cruza");
  s = M.construir(libre({ ...s, materiales: M.costoLlave(s) }), "llave");
  ok(s.llave && s.materiales === 0, "la llave se forja con materiales");
  s = { ...s, corredores: s.corredores.map((c) => c.id === 0 ? { ...c, ...vecino, destino: sal } : c) };
  s = M.avanzar(s);
  ok(s.salidaAlcanzada && s.fin && s.fin.tipo === "victoria", "con las marcas leídas se cruza la salida");
}

// 7. la salida se puede alcanzar con un plan razonable (con las marcas ya leídas)
{
  let victorias = 0;
  for (let semilla = 1; semilla <= 20; semilla++) {
    let s = { ...M.revelarTodo(M.nuevaPartida(semilla)), marcas: M.MARCAS_PARA_SALIR, salidaConocida: true, llave: true };
    while (!s.fin) {
      s = M.revelarTodo(s); // el bot juega con información completa
      // buscar la salida en el mapa actual
      let sal = null;
      for (let y = 0; y < 15; y++) for (let x = 0; x < 15; x++) if (s.mapa[y][x] === "S") sal = { x, y };
      const c0 = s.corredores[0];
      if (c0.estado === "ciudad") {
        const ruta = M.camino(s.mapa, c0, sal);
        const ticks = Math.ceil(ruta ? ruta.length / M.velocidad(s) : 999);
        if (ruta && ticks <= 8 * M.TICK_ECONOMIA && s.comida >= 8) s = M.enviar(s, 0, sal, 8);
      } else if (c0.estado === "fuera") {
        s = M.cambiarDestino(s, 0, sal);
      }
      s = M.avanzar(s);
    }
    if (s.fin.tipo === "victoria") victorias++;
  }
  console.log(`victorias con plan directo: ${victorias}/20`);
  ok(victorias >= 8, "la salida debería ser alcanzable en al menos 8 de 20 semillas");
}

// 8. niebla: al inicio solo se conoce el entorno de la ciudad, y explorar destapa
{
  let s = M.nuevaPartida(3);
  const desconocidas = s.conocido.join("").split("").filter((c) => c === "?").length;
  ok(desconocidas > 150 && desconocidas < 225, "al inicio casi todo es desconocido");
  ok(!s.conocido.join("").includes("S"), "la salida no se ve al inicio");
  const d = M.distancias(s.mapa, { x: 7, y: 7 });
  let lejos = null;
  for (const [k, v] of d) if (v >= 6 && !M.esCiudad(k % 15, Math.floor(k / 15))) { lejos = { x: k % 15, y: Math.floor(k / 15) }; break; }
  s = M.enviar(s, 0, lejos, 6);
  for (let i = 0; i < 8; i++) s = M.avanzar(s);
  const despues = s.conocido.join("").split("").filter((c) => c === "?").length;
  ok(despues < desconocidas, "explorar destapa celdas");
  // la ruta se planifica con lo conocido: un corredor nunca atraviesa una pared real sin atajo
  let s2 = M.nuevaPartida(4);
  const rng = M.crearRng(1);
  for (let t = 0; t < 120 && !s2.fin; t++) {
    for (const c of s2.corredores) {
      if (c.estado === "ciudad" && rng() < 0.2) s2 = M.enviar(s2, c.id, { x: Math.floor(rng() * 15), y: Math.floor(rng() * 15) }, 6);
      else if (c.estado === "fuera" && !c.destino) s2 = M.volver(s2, c.id);
    }
    s2 = M.avanzar(s2);
    for (const c of s2.corredores) if (c.estado === "fuera") ok(s2.mapa[c.y][c.x] !== "#", `corredor dentro de una pared en tick ${t}`);
  }
}

// 9. fase 3: personas
{
  let s = M.nuevaPartida(3);
  const fuertes = new Set(s.corredores.map((c) => c.fuerte));
  ok(fuertes.size === 3 && !fuertes.has("comun"), "los tres iniciales tienen atributos distintos");
  ok(s.corredores.every((c) => c.historia.length === 2), "cada corredor tiene dos líneas de historia");
  ok(s.corredores[2].vinculo && s.corredores[2].vinculo.id < 2, "el tercero tiene un vínculo con otro");
  const rapido = s.corredores.find((c) => c.fuerte === "rapido"), ojo = s.corredores.find((c) => c.fuerte === "ojo");
  ok(M.velocidadDe(s, rapido) === 2 && M.velocidadDe({ ...s, taller: true }, rapido) === 3, "velocidad propia más taller");
  // el de buen ojo destapa más
  const d = M.distancias(s.mapa, { x: 7, y: 7 });
  let lejos = null;
  for (const [k, v] of d) if (v >= 5 && !M.esCiudad(k % 15, Math.floor(k / 15))) { lejos = { x: k % 15, y: Math.floor(k / 15) }; break; }
  const cuenta = (st) => st.conocido.join("").split("").filter((c) => c !== "?").length;
  let a = M.enviar(s, ojo.id, lejos, 6); for (let i = 0; i < 4; i++) a = M.avanzar(a);
  const otro = s.corredores.find((c) => c.fuerte === "fuerte");
  let b = M.enviar(s, otro.id, lejos, 6); for (let i = 0; i < 4; i++) b = M.avanzar(b);
  ok(cuenta(a) > cuenta(b), "el de buen ojo destapa más celdas que el fuerte en el mismo viaje");
}

// 10. fase 3: caer, rescatar, morir, luto
{
  let s = M.revelarTodo(M.nuevaPartida(3));
  const d = M.distancias(s.mapa, { x: 7, y: 7 });
  let cerca = null;
  for (const [k, v] of d) if (v === 3 && !M.esCiudad(k % 15, Math.floor(k / 15))) { cerca = { x: k % 15, y: Math.floor(k / 15) }; break; }
  const lento = s.corredores.find((c) => c.velocidad === 1);
  s = M.enviar(s, lento.id, cerca, 1);
  for (let i = 0; i < M.TICK_ECONOMIA; i++) s = M.avanzar(s);
  const caido = s.corredores[lento.id];
  ok(caido.estado === "caido" && caido.caidoEn > 0, "sin raciones el corredor cae y queda en el mapa");
  // mandar a otro a buscarlo
  const otro = s.corredores.find((c) => c.id !== lento.id && c.estado === "ciudad");
  let r = M.enviar(s, otro.id, { x: caido.x, y: caido.y }, 6);
  for (let i = 0; i < 12 && r.corredores[lento.id].estado !== "llevado"; i++) r = M.avanzar(r);
  ok(r.corredores[lento.id].estado === "llevado" && r.corredores[otro.id].lleva === lento.id, "el otro lo levanta al pasar por su celda");
  r = M.volver(r, otro.id);
  for (let i = 0; i < 20 && r.corredores[lento.id].estado !== "herido"; i++) { r = M.volver(r, otro.id); r = M.avanzar(r); }
  ok(r.corredores[lento.id].estado === "herido" && r.corredores[otro.id].lleva === null, "al llegar a la ciudad el rescatado queda herido");
  const t0 = r.turno;
  for (let i = 0; i < M.TICKS_HERIDO + 2 && r.corredores[lento.id].estado === "herido"; i++) r = M.avanzar(r);
  ok(r.corredores[lento.id].estado === "ciudad" && r.turno - t0 <= M.TICKS_HERIDO + 1, "el herido se recupera");
  // sin rescate, muere; el vínculo queda de luto
  let m = { ...s, corredores: s.corredores.map((c) => c.id === lento.id ? c : { ...c, vinculo: { id: lento.id, texto: "hermano de " + caido.nombre } }) };
  const balance0 = m.balance;
  for (let i = 0; i < M.TICKS_CAIDO + 1 && m.corredores[lento.id].estado !== "muerto"; i++) m = M.avanzar(m);
  ok(m.corredores[lento.id].estado === "muerto", "sin rescate, muere");
  const doliente = m.corredores.find((c) => c.id !== lento.id);
  ok(doliente.lutoHasta > m.turno, "el vínculo queda de luto");
  ok(m.balance < balance0, "una muerte inclina la balanza hacia quedarse");
  const antes = m.comida;
  const e = M.enviar(m, doliente.id, cerca, 2);
  ok(e.comida === antes && e.corredores[doliente.id].estado !== "fuera", "de luto no sale");
}

// 11. fase 3: facciones y eventos
{
  let s = M.nuevaPartida(3);
  ok(s.balance === 0 && s.eventos.length === 0, "la balanza empieza en el centro");
  let a = M.ajustarBalance(s, -5);
  ok(a.eventos.length === 1 && a.eventos[0].id === "miedo" && a.comida === s.comida - 3, "a -5 se dispara Miedo y cuesta 3 de comida");
  a = M.ajustarBalance(a, -4);
  ok(a.eventos.length === 2 && a.eventos[1].id === "encierro" && a.encierroHasta > a.turno, "a -9 se dispara Encierro");
  const d = M.distancias(s.mapa, { x: 7, y: 7 });
  let cerca = null;
  for (const [k, v] of d) if (v === 3 && !M.esCiudad(k % 15, Math.floor(k / 15))) { cerca = { x: k % 15, y: Math.floor(k / 15) }; break; }
  ok(M.enviar(a, 0, cerca, 2).corredores[0].estado === "ciudad", "durante el encierro nadie sale");
  a = M.ajustarBalance(a, -5);
  ok(a.balance === -10 && a.eventos.length === 2, "la balanza no pasa de -10 y los eventos no se repiten");
  let b = M.ajustarBalance(s, 5);
  ok(b.eventos.length === 1 && b.eventos[0].id === "impaciencia" && b.corredores.some((c) => c.estado === "fuera"), "a +5 alguien se va por su cuenta");
  b = M.ajustarBalance(b, 4);
  ok(b.eventos.length === 2 && b.eventos[1].id === "exodo" && b.corredores.some((c) => c.estado === "ido"), "a +9 alguien se va para siempre");
  // acciones mueven la balanza
  let c = libre({ ...s, materiales: 10 });
  c = M.construir(c, "huerto");
  ok(c.balance === -1, "un huerto inclina hacia quedarse");
  c = M.construir(c, "enfermeria");
  ok(c.enfermeria && c.balance === -2, "la enfermería también");
  c = M.enviar(c, 0, cerca, 2);
  ok(c.balance === -2 && c.salidasCiclo === 1, "una expedición sola no mueve la balanza, pero cuenta para el giro");
  let q = M.nuevaPartida(3);
  for (let i = 0; i < M.CICLO; i++) q = M.avanzar(q);
  ok(q.balance === -1 && q.salidasCiclo === 0, "un giro entero sin salir inclina hacia quedarse");
  ok(b.eventos[0].detalle && b.eventos[0].causa && b.eventos[0].afectado !== null, "el evento dice qué pasó, por qué y a quién");
}

// 12. dificultad: marcas necesarias, marcas lejos y tablero grande
{
  for (const [d, tam, marcas] of [[1, 15, 4], [2, 15, 4], [3, 19, 5], [4, 19, 5], [5, 19, 6]]) {
    for (let semilla = 1; semilla <= 4; semilla++) {
      const s = M.nuevaPartida(semilla * 17 + d, null, d);
      const n = s.mapa.length, c = (n - 1) / 2;
      ok(n === tam && s.mapa.every((f) => f.length === tam), `nivel ${d}: tablero de ${tam}`);
      ok(s.marcasNecesarias === marcas, `nivel ${d}: ${marcas} marcas`);
      let ks = 0, cerca = 0;
      let bs = 0, ps = 0;
      for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const ch = s.mapa[y][x]; if (ch === "K" || ch === "B") { if (ch === "K") ks++; else bs++; if (Math.abs(x - c) + Math.abs(y - c) < (ch === "B" ? 4 : n > 15 ? 7 : 5)) cerca++; } if (ch === "P") ps++; }
      ok(ks === marcas && bs === 2 && cerca === 0, `nivel ${d}: ${marcas} marcas claras y 2 borrosas, todas lejos (K ${ks}, B ${bs}, cerca ${cerca})`);
      ok(ps === (n > 15 ? 3 : 2), `nivel ${d}: escombros pesados`);
      const cuad = { "1,-1": 0, "-1,1": 0, "-1,-1": 0, "1,1": 0 };
      let minK = 99;
      for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) if (s.mapa[y][x] === "K") { cuad[Math.sign(x - c) + "," + Math.sign(y - c)]++; minK = Math.min(minK, Math.abs(x - c) + Math.abs(y - c)); }
      ok(Object.values(cuad).every((v) => v >= 1) && Math.max(...Object.values(cuad)) <= 2, `nivel ${d}: marcas repartidas en los cuatro cuadrantes (${JSON.stringify(cuad)})`);
      ok(minK >= M.distanciaMarcas(n, d), `nivel ${d}: la marca más cercana está a ${minK}, mínimo ${M.distanciaMarcas(n, d)}`);
      for (let y = c - 1; y <= c + 1; y++) for (let x = c - 1; x <= c + 1; x++) ok(s.mapa[y][x] === "C", `nivel ${d}: ciudad en el centro`);
      ok(s.corredores.every((k) => M.esCiudad(k.x, k.y)), `nivel ${d}: corredores en la plaza`);
      for (const l of s.patron.lineas) ok(l.indice >= 0 && l.indice < n && Math.abs(l.indice - c) > 1, `nivel ${d}: línea ${l.indice} fuera de la ciudad`);
      ok(M.evaluarMapa(s.mapa, s.patron).valido, `nivel ${d}: mapa válido`);
    }
  }
  // en el tablero grande todo sigue funcionando: jugar una partida al azar entera
  const rng = M.crearRng(5);
  let s = M.nuevaPartida(77, null, 4);
  let guard = 0;
  while (!s.fin && guard++ < 600) {
    for (const k of s.corredores) {
      if (k.estado === "ciudad" && rng() < 0.1) s = M.enviar(s, k.id, { x: Math.floor(rng() * 19), y: Math.floor(rng() * 19) }, 2 + Math.floor(rng() * 6));
      else if (k.estado === "fuera" && !k.destino) s = M.volver(s, k.id);
    }
    s = M.avanzar(s);
    for (const k of s.corredores) if (k.estado === "fuera") ok(s.mapa[k.y][k.x] !== "#" && k.x >= 0 && k.x < 19 && k.y >= 0 && k.y < 19, "corredor fuera del tablero grande o en pared");
  }
  ok(s.fin, "la partida en tablero grande termina");
  // una partida de 15 después de una de 19 vuelve a medir 15
  const chico = M.nuevaPartida(3);
  ok(chico.mapa.length === 15 && M.esCiudad(7, 7) && !M.esCiudad(9, 9), "el tamaño no se contamina entre partidas");
}

// 13. hallazgos que piden un rasgo
{
  const base = M.revelarTodo(M.nuevaPartida(3));
  const junto = (st, ch) => {
    for (let y = 0; y < 15; y++) for (let x = 0; x < 15; x++) if (st.mapa[y][x] === ch)
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) if (M.pasable(st.mapa, x + dx, y + dy) && !M.esCiudad(x + dx, y + dy) && st.mapa[y + dy][x + dx] === ".") return { celda: { x, y }, vecino: { x: x + dx, y: y + dy } };
    return null;
  };
  const probar = (ch, attrs) => {
    const j = junto(base, ch);
    let st = { ...base, corredores: base.corredores.map((c) => c.id === 0 ? { ...c, ...attrs, ...j.vecino, estado: "fuera", raciones: 5, carga: 0, destino: j.celda } : c) };
    st = M.avanzar(st);
    return { st, j };
  };
  let r = probar("P", { fuerza: 3 });
  ok(r.st.mapa[r.j.celda.y][r.j.celda.x] === "P" && r.st.corredores[0].carga === 0 && /no puede moverlos/.test(r.st.registro.join(" ")), "sin fuerza, los escombros pesados quedan donde están");
  r = probar("P", { fuerza: 5 });
  ok(r.st.mapa[r.j.celda.y][r.j.celda.x] === "." && r.st.corredores[0].carga === M.MATERIALES_PESADOS, "con fuerza, se lleva 4 materiales de una vez");
  r = probar("B", { ojo: 1 });
  ok(r.st.mapa[r.j.celda.y][r.j.celda.x] === "B" && r.st.marcas === 0 && /no logra leerla/.test(r.st.registro.join(" ")), "sin buen ojo, la marca borrosa no se lee");
  r = probar("B", { ojo: 2 });
  ok(r.st.mapa[r.j.celda.y][r.j.celda.x] === "." && r.st.marcas === 1 && r.st.conocimiento === 1 && r.st.pistasLeidas.length === 1, "con buen ojo, la marca borrosa cuenta como marca");
}

// 14. fase 4: el laberinto responde
{
  // nadie sale en un giro: se cierra un muro pegado a la ciudad, y la ciudad no queda aislada
  let s = M.nuevaPartida(3);
  const abiertas0 = M.distancias(s.mapa, { x: 7, y: 7 }).size;
  for (let i = 0; i < M.CICLO; i++) s = M.avanzar(s);
  ok(s.humor === "cierra" && s.aviso && /Se cierra/.test(s.aviso.texto), "un giro sin salir: el laberinto se cierra");
  ok(M.ticksHastaGiro(s) === M.CICLO, "tras cerrarse, el ciclo sigue siendo el normal");
  let anillo = 0;
  for (let y = 5; y <= 9; y++) for (let x = 5; x <= 9; x++) if (Math.max(Math.abs(x - 7), Math.abs(y - 7)) === 2 && s.mapa[y][x] !== "#") anillo++;
  ok(anillo >= 1, "la ciudad nunca queda sin salida");
  for (let g = 0; g < 6; g++) { for (let i = 0; i < M.CICLO; i++) s = M.avanzar(s); if (s.fin) break; }
  ok(M.distancias(s.mapa, { x: 7, y: 7 }).size > 9, "tras muchos giros encerrados, sigue habiendo laberinto alcanzable");
  // explorar mucho: se abre un muro y el próximo giro llega antes
  let e = M.nuevaPartida(3);
  const muros0 = e.mapa.join("").split("").filter((c) => c === "#").length;
  const d = M.distancias(e.mapa, { x: 7, y: 7 });
  let lejos = null;
  for (const [k, v] of d) if (v >= 3 && !M.esCiudad(k % 15, Math.floor(k / 15))) { lejos = { x: k % 15, y: Math.floor(k / 15) }; break; }
  e = M.enviar(e, 0, lejos, 10);
  e = M.revelarTodo(e); // simula haber explorado mucho en este giro
  for (let i = 0; i < M.CICLO; i++) e = M.avanzar(e);
  ok(e.humor === "abre" && /Se abre/.test(e.aviso.texto), "explorar mucho: el laberinto se abre");
  ok(e.mapa.join("").split("").filter((c) => c === "#").length === muros0 - 1, "cae exactamente un muro");
  ok(M.ticksHastaGiro(e) === M.CICLO_RAPIDO, "y el próximo giro llega antes");
  const t0 = e.turno; let g = e.giro;
  while (e.giro === g && !e.fin) e = M.avanzar(e);
  ok(e.turno - t0 === M.CICLO_RAPIDO, `el giro adelantado ocurre a los ${M.CICLO_RAPIDO} s (fueron ${e.turno - t0})`);
  // morir dentro: la celda se vuelve muro
  let m = M.revelarTodo(M.nuevaPartida(3));
  const dd = M.distancias(m.mapa, { x: 7, y: 7 });
  let fin = null;
  for (const [k, v] of dd) { const x = k % 15, y = Math.floor(k / 15); if (v >= 4 && m.mapa[y][x] === "." && [[1,0],[-1,0],[0,1],[0,-1]].filter(([dx, dy]) => M.pasable(m.mapa, x + dx, y + dy)).length === 1) { fin = { x, y }; break; } }
  if (fin) {
    m = { ...m, corredores: m.corredores.map((c) => c.id === 0 ? { ...c, ...fin, estado: "caido", caidoEn: m.turno, destino: null } : c) };
    m = M.enviar(m, 1, lejos, 10); // que no cuente como giro sin salidas
    for (let i = 0; i < M.TICKS_CAIDO + 1 && m.corredores[0].estado !== "muerto"; i++) m = M.avanzar(m);
    // el patrón pudo mover la celda: se comprueba donde quedó el corredor
    const c0 = m.corredores[0];
    ok(c0.estado === "muerto" && m.mapa[c0.y][c0.x] === "#", "donde muere un corredor en un callejón aparece un muro");
  } else ok(true, "sin callejón en este mapa");
}

// 15. árbol de conocimiento
{
  let s = { ...M.nuevaPartida(3, M.BIBLIOTECA[6]), conocimiento: 40 };
  ok(M.ARBOL.length === 21 && new Set(M.ARBOL.map((n) => n.rama)).size === 3 && M.ARBOL.filter((n) => n.tipo === "clave").length === 3, "21 nodos en tres ramas, con tres piedras clave");
  ok(M.ARBOL.every((n) => n.vecinos.length >= 2 && n.vecinos.every((v) => v === M.RAIZ || M.ARBOL.find((x) => x.id === v).vecinos.includes(n.id))), "la red es simétrica y nadie queda en un callejón");
  ok(M.ARBOL.filter((n) => M.puedeInvestigar(s, n.id)).map((n) => n.id).sort().join() === "cuerdas,faroles,hachas", "al empezar solo se alcanzan los tres nodos pegados al Claro");
  ok(!M.puedeInvestigar(s, "mochilas") && !M.puedeInvestigar(s, "presagio"), "un nodo lejano no se puede tomar");
  ok(!M.puedeInvestigar({ ...s, conocimiento: 0 }, "hachas"), "sin conocimiento no se investiga");
  s = M.investigar(s, "cuerdas");
  ok(s.conocimiento === 39 && M.ticksCaido(s) === 75 && M.puedeInvestigar(s, "mochilas") && M.puedeInvestigar(s, "ojo") && !M.puedeInvestigar(s, "paso"), "cuerdas abre el paso a mochilas y a ojo entrenado");
  const c0 = s.corredores.find((c) => c.fuerte === "ojo"), cr = s.corredores.find((c) => c.fuerte === "rapido"), cf = s.corredores.find((c) => c.fuerte === "fuerte");
  s = M.investigar(s, "mochilas");
  ok(s.conocimiento === 37 && M.fuerzaDe(s, c0) === 4 && M.fuerzaDe(s, cf) === 6, "mochilas: todos cargan 1 más");
  s = M.investigar(s, "mochilas");
  ok(s.conocimiento === 37, "no se compra dos veces");
  s = M.investigar(s, "paso");
  ok(M.velocidadDe(s, cr) === 3 && M.velocidadDe(s, cf) === 2, "paso firme: todos 1 más de velocidad");
  ok(M.ojoDe(s, cf) === 1, "sin ojo entrenado, el fuerte ve 1");
  const antes = s.conocido.join("").split("").filter((c) => c !== "?").length;
  s = M.investigar(s, "ojo");
  ok(M.ojoDe(s, cf) === 2, "ojo entrenado: todos vista 2");
  s = M.investigar(s, "hachas"); s = M.investigar(s, "despensa");
  ok(M.costoEnvio(s, 4) === 3 && M.costoEnvio(s, 1) === 1, "despensa: una ración menos, mínimo 1");
  const d = M.distancias(s.mapa, { x: 7, y: 7 });
  let lejos = null;
  for (const [k, v] of d) if (v >= 4 && !M.esCiudad(k % 15, Math.floor(k / 15))) { lejos = { x: k % 15, y: Math.floor(k / 15) }; break; }
  const comida = s.comida;
  const env = M.enviar(s, cf.id, lejos, 4);
  ok(env.comida === comida - 3 && env.corredores[cf.id].raciones === 4, "con despensa se paga 3 y se llevan 4");
  s = M.investigar(s, "curanderos"); s = M.investigar(s, "vigias");
  ok(M.ticksHerido(s) === 30 && M.ticksHerido({ ...s, enfermeria: true }) === 15 && M.ticksCaido(s) === 105, "curanderos y vigías");
  s = M.investigar(s, "corrientes");
  ok(Object.keys(s.lineasConocidas).length === 0, "corrientes pide llegar por registro");
  ok(M.puedeInvestigar(s, "relatos"), "desde ojo entrenado se cruza a la otra rama por relatos");
  s = M.investigar(s, "relatos"); s = M.investigar(s, "registro"); s = M.investigar(s, "corrientes");
  ok(Object.keys(s.lineasConocidas).length === s.patron.lineas.length && s.lineasConocidas.f1.modo === "alterna", "corrientes revela todas las líneas del patrón con su ritmo");
  s = M.investigar(s, "presagio");
  ok(M.tiene(s, "presagio") && s.conocimiento === 19, "los nueve notables y cuatro chicos costaron 21 de conocimiento");
  { // piedras clave: dan y cobran
    let k = M.investigar(s, "calma");
    ok(M.cicloDe(k) === 75 && M.cicloDe(s) === 60, "calma del laberinto: gira cada 75 s");
    k = M.investigar(M.investigar(k, "morrales"), "natos");
    ok(M.costoEquipo(k) === 2 && M.ojoDe(k, cf) === 3 && M.costoEnvio(k, 4) === 4, "exploradores natos: ven más, y cada salida cuesta 1 más");
    k = M.investigar(M.investigar(k, "semillas"), "canteros");
    ok(M.EDIFICIOS.casa.costo(k) === 1 && M.EDIFICIOS.taller.costo(k) === M.EDIFICIOS.taller.costo(s) - 1 && M.EDIFICIOS.forja.costo(k) === M.EDIFICIOS.forja.costo(s) + 2, "canteros: todo 1 más barato, la forja 2 más cara");
  }
  const pre = M.presagio(M.revelarTodo(s));
  const sig = M.desplazarMapa(s.mapa, s.patron, s.giro + 1);
  ok(pre.length > 0 && pre.every((p) => sig[p.y][p.x] !== s.mapa[p.y][p.x]), "el presagio marca solo celdas que cambian");
  for (let i = 0; i < M.CICLO; i++) s = M.avanzar(s);
  ok(s.lineasMovidas.length === s.patron.lineas.length && s.lineasMovidas.every((l) => l.paso === 1 || l.paso === -1), "tras un giro se sabe qué líneas se movieron y hacia dónde");
  ok(/Registro de giros: .*(→|←)/.test(s.registro.join(" ")), "con la mejora, el registro lo cuenta con flechas");
  // el escombro pesado cercano se ve desde la ciudad
  for (let semilla = 1; semilla <= 6; semilla++) {
    const t = M.nuevaPartida(semilla);
    ok(t.conocido.join("").includes("P"), `semilla ${semilla}: hay un escombro pesado a la vista al empezar`);
  }
}

// 16. volver en el tablero grande, no cruzar la ciudad y raciones devueltas
{
  for (const nivel of [1, 3]) {
    let s = M.revelarTodo(M.nuevaPartida(21, null, nivel));
    const n = s.mapa.length, c = (n - 1) / 2;
    const d = M.distancias(s.mapa, { x: c, y: c });
    let lejos = null;
    for (const [k, v] of d) { const x = k % n, y = Math.floor(k / n); if (v >= 5 && v <= 8 && !M.esCiudad(x, y)) { lejos = { x, y }; break; } }
    const comida0 = s.comida;
    s = M.enviar(s, 0, lejos, 8);
    ok(M.esCiudad(s.corredores[0].x, s.corredores[0].y), `nivel ${nivel}: sale desde una celda de la ciudad (tablero de ${n})`);
    for (let i = 0; i < 4; i++) { s = M.revelarTodo(s); s = M.avanzar(s); }
    s = M.volver(s, 0);
    const dest = s.corredores[0].destino;
    ok(dest && M.esCiudad(dest.x, dest.y), `nivel ${nivel}: Volver apunta a la ciudad (${dest && dest.x},${dest && dest.y})`);
    for (let i = 0; i < 30 && s.corredores[0].estado === "fuera"; i++) { s = M.revelarTodo(s); s = M.avanzar(s); }
    ok(s.corredores[0].estado === "ciudad", `nivel ${nivel}: vuelve solo a la ciudad`);
    const turnos = s.turno - 1, gastadas = Math.floor(turnos / M.TICK_ECONOMIA);
    ok(s.comida >= comida0 - 8 && s.comida <= comida0 + gastadas + 1 && /Ruleta de la despensa/.test(s.registro.join(" ")) && s.aviso && /Ruleta/.test(s.aviso.texto), `nivel ${nivel}: al volver con raciones de sobra gira la ruleta`);
  }
  // destino al otro lado de la ciudad: la ruta la rodea
  let s = M.revelarTodo(M.nuevaPartida(21));
  const abiertas = (x, y) => M.pasable(s.mapa, x, y) && !M.esCiudad(x, y);
  let oeste = null, este = null;
  for (let y = 6; y <= 8 && !(oeste && este); y++) { if (!oeste && abiertas(5, y)) oeste = { x: 5, y }; if (!este && abiertas(9, y)) este = { x: 9, y }; }
  if (oeste && este && M.camino(M.sinCiudad(s.mapa), oeste, este)) {
    s = { ...s, corredores: s.corredores.map((k) => k.id === 0 ? { ...k, ...oeste, estado: "fuera", raciones: 9, destino: este } : k) };
    let entro = false;
    for (let i = 0; i < 40 && s.corredores[0].estado === "fuera" && s.corredores[0].destino; i++) { s = M.revelarTodo(s); s = M.avanzar(s); if (s.corredores[0].estado === "ciudad") entro = true; }
    ok(!entro && s.corredores[0].x === este.x && s.corredores[0].y === este.y, "un viaje al otro lado rodea la ciudad en vez de entrar");
  } else ok(true, "sin rodeo posible en este mapa");
  // cada ración dura 6 segundos desde que sale ese corredor, no desde el reloj de la ciudad
  {
    let t = M.revelarTodo(M.nuevaPartida(21));
    for (let i = 0; i < 4; i++) t = M.avanzar(t);            // el reloj de la ciudad ya va por 4
    const d2 = M.distancias(t.mapa, { x: 7, y: 7 });
    let l2 = null;
    for (const [k, v] of d2) { const x = k % 15, y = Math.floor(k / 15); if (v >= 6 && !M.esCiudad(x, y)) { l2 = { x, y }; break; } }
    t = M.enviar(t, 0, l2, 3);
    for (let i = 0; i < 5; i++) { t = M.revelarTodo(t); t = M.avanzar(t); }
    ok(t.corredores[0].raciones === 3 && M.tiempoRestante(t, t.corredores[0]).ticks === 13, "a los 5 segundos de salir no gastó ninguna ración");
    t = M.revelarTodo(t); t = M.avanzar(t);
    ok(t.corredores[0].raciones === 2 && M.tiempoRestante(t, t.corredores[0]).ticks === 12, "a los 6 segundos gasta la primera");
    ok(M.racionesDevueltas(t, 2, 0) === 2 && M.racionesDevueltas(t, 2, 3) === 1, "una ración empezada no se devuelve");
  }
  // la ruleta: tres resultados, reparto 1-2-1, nunca devuelve más de lo que sobra
  {
    const base = M.nuevaPartida(21), c = base.corredores[0];
    const cuenta = { nada: 0, mitad: 0, todo: 0 };
    let total = 0;
    for (let t = 1; t <= 400; t++) {
      const r = M.girarRuleta({ ...base, turno: t }, c, 5, 0);
      cuenta[r.resultado]++; total += r.dev;
      ok(r.dev >= 0 && r.dev <= 5 && (r.resultado !== "todo" || r.dev === 5) && (r.resultado !== "nada" || r.dev === 0) && (r.resultado !== "mitad" || r.dev === 3), "resultado coherente de la ruleta");
    }
    ok(cuenta.nada > 60 && cuenta.todo > 60 && cuenta.mitad > 140, `la ruleta reparte los tres resultados (${JSON.stringify(cuenta)})`);
    ok(total / 400 > 2 && total / 400 < 3.3, `en promedio vuelve cerca de la mitad (${(total / 400).toFixed(2)} de 5)`);
    ok(M.girarRuleta(base, c, 1, 3) === null && M.girarRuleta(base, c, 0, 0) === null, "sin raciones enteras de sobra no hay ruleta");
  }
  // con Despensa no se puede fabricar comida saliendo y entrando
  let f = { ...M.nuevaPartida(21), arbol: { despensa: true } };
  ok(M.racionesDevueltas(f, 4) === 3 && M.costoEnvio(f, 4) === 3, "con Despensa se devuelve una menos: no se gana comida");
}

// 17. llave más cara en niveles altos y escombros que brotan
{
  for (const [nivel, costo] of [[1, 6], [2, 6], [3, 8], [4, 8], [5, 10]]) {
    let s = M.nuevaPartida(40 + nivel, null, nivel);
    ok(M.costoLlave(s) === costo, `nivel ${nivel}: la llave cuesta ${costo}`);
    ok(M.construir(libre({ ...s, materiales: costo - 1 }), "llave").llave === false, `nivel ${nivel}: con ${costo - 1} no alcanza`);
    const f = M.construir(libre({ ...s, materiales: costo }), "llave");
    ok(f.llave && f.materiales === 0, `nivel ${nivel}: con ${costo} se forja`);
  }
  for (const nivel of [1, 4]) {
    let s = M.nuevaPartida(50 + nivel, null, nivel);
    const n = s.mapa.length, c = (n - 1) / 2;
    const cuenta = (st) => st.mapa.join("").split("").filter((ch) => ch === "M").length;
    // se vacían casi todos los escombros, como si ya se hubieran recogido
    let quitados = 0;
    s = { ...s, mapa: s.mapa.map((f) => f.replace(/M/g, () => (quitados++ < 8 ? "." : "M"))) };
    const antes = cuenta(s);
    const d = M.distancias(s.mapa, { x: c, y: c });
    let lejos = null;
    for (const [k, v] of d) { const x = k % n, y = Math.floor(k / n); if (v >= 3 && !M.esCiudad(x, y)) { lejos = { x, y }; break; } }
    let brotes = 0;
    for (let g = 1; g <= 4; g++) {
      s = M.enviar(s, 0, lejos, 2);                       // que no cuente como giro sin salidas
      const giro = s.giro; const m0 = cuenta(s);
      while (s.giro === giro && !s.fin) s = M.avanzar(s);
      if (cuenta(s) > m0) { brotes++; ok(s.giro % 2 === 0, `nivel ${nivel}: los escombros brotan en giros pares (giro ${s.giro})`); }
      ok(cuenta(s) <= M.escombrosMaximos(n), `nivel ${nivel}: nunca hay más escombros que al empezar`);
    }
    ok(brotes === 2 && cuenta(s) > antes - 2, `nivel ${nivel}: en cuatro giros brotaron dos veces (${brotes})`);
    for (let y = c - 1; y <= c + 1; y++) for (let x = c - 1; x <= c + 1; x++) ok(s.mapa[y][x] === "C", `nivel ${nivel}: la ciudad sigue intacta`);
  }
}

// 18. el pueblo
{
  let s = libre({ ...M.nuevaPartida(3), materiales: 60 });
  ok(s.pueblo.length === 0 && Object.keys(M.EDIFICIOS).length === 8, "pueblo vacío al empezar, ocho tipos de edificio");
  ok(!M.puedeEdificar(s, "casa", 2, 2) && !M.puedeEdificar(s, "casa", 3, 3), "la plaza central no se edifica");
  ok(!M.puedeEdificar(s, "casa", 6, 0) && !M.puedeEdificar(s, "casa", -1, 0) && !M.puedeEdificar(s, "nada", 0, 0), "fuera del pueblo o tipo inexistente, no");
  ok(!M.puedeEdificar({ ...s, materiales: 1 }, "casa", 0, 0), "sin materiales, no");
  const p0 = M.produccion(s);
  s = M.edificar(s, "huerto", 0, 0);
  ok(s.huertos === 1 && M.produccion(s) === p0 + 2 && s.materiales === 56, "un huerto suma 2 y cuesta 4");
  ok(M.edificar(s, "casa", 0, 0) === s, "un solar ocupado no se pisa");
  s = M.edificar(s, "casa", 5, 5);
  ok(M.produccion(s) === p0 + 2, "una casa lejos no cuida el huerto");
  s = M.edificar(s, "casa", 1, 0);
  ok(M.huertosCuidados(s) === 1 && M.produccion(s) === p0 + 3, "una casa pegada al huerto suma 1 de comida");
  s = M.edificar(s, "taller", 0, 5); s = M.edificar(s, "taller", 1, 5);
  ok(s.taller && M.cuantos(s, "taller") === 1, "solo un taller");
  const vistas = s.conocido.join("").split("").filter((c) => c !== "?").length;
  s = M.edificar(s, "atalaya", 5, 0);
  ok(s.conocido.join("").split("").filter((c) => c !== "?").length > vistas, "la atalaya deja ver un anillo más");
  const bal = s.balance;
  s = M.edificar(s, "muralla", 4, 5);
  ok(s.balance === bal - 2, "la muralla inclina hacia quedarse");
  const muros = s.mapa.join("").split("").filter((c) => c === "#").length;
  for (let i = 0; i < M.CICLO; i++) s = M.avanzar(s);
  ok(s.humor !== "cierra" && /la muralla resiste/.test(s.registro.join(" ")), "con muralla, el laberinto no se cierra sobre el pueblo");
  s = M.edificar(s, "forja", 4, 0);
  ok(s.llave && M.cuantos(s, "forja") === 1, "la forja da la llave");
  // la forma corta coloca en el primer solar libre y mantiene los campos de siempre
  let c = libre({ ...M.nuevaPartida(3), materiales: 20 });
  c = M.construir(c, "huerto"); c = M.construir(c, "enfermeria"); c = M.construir(c, "llave");
  ok(c.pueblo.length === 3 && c.huertos === 1 && c.enfermeria && c.llave && new Set(c.pueblo.map((e) => e.x + "," + e.y)).size === 3, "construir coloca cada edificio en un solar distinto");
}

// Las pruebas 19 a 22 se escribieron cuando el pueblo trabajaba solo: usan ese modo. La 23 prueba los oficios.
const auto = (s) => ({ ...s, sinOficios: true });
// 19. el claro empieza siendo bosque, la gente llega, el pueblo crece por etapas
{
  let s = { ...auto(M.nuevaPartida(3)), materiales: 40 };
  const arboles = Object.keys(s.bosque).length;
  ok(arboles === 28, `28 solares con árboles al empezar (hay ${arboles})`);
  ok(!M.puedeEdificar(s, "casa", 1, 0) && M.puedeEdificar(s, "casa", 2, 1), "solo se construye en lo despejado");
  ok(M.etapa(s) === 1 && !M.puedeEdificar(s, "taller", 2, 1) && !M.puedeEdificar(s, "forja", 2, 1), "en el campamento no hay taller ni forja");
  // talar
  ok(M.puedeTalar(s, 1, 0) && !M.puedeTalar(s, 2, 1) && !M.puedeTalar(s, 2, 2), "se tala donde hay árboles");
  s = M.talar(s, 1, 0);
  ok(s.tala && !M.puedeTalar(s, 1, 0), "una tala a la vez");
  let t = s; let n = 0;
  while (t.tala && n++ < 30) t = M.avanzar(t);
  ok(n === 9 && t.materiales === 41 && !M.hayArboles(t, 1, 0) && M.puedeEdificar(t, "casa", 1, 0), `con tres en el pueblo, un solar se despeja en 9 s y da 1 material (fueron ${n})`);
  // con una sola persona en el pueblo tarda el doble; sin nadie, no avanza
  const d = M.distancias(s.mapa, { x: 7, y: 7 });
  let lejos = null;
  for (const [k, v] of d) if (v >= 4 && !M.esCiudad(k % 15, Math.floor(k / 15))) { lejos = { x: k % 15, y: Math.floor(k / 15) }; break; }
  let u = M.talar(M.enviar(M.enviar({ ...auto(M.nuevaPartida(3)), comida: 40 }, 0, lejos, 9), 1, lejos, 9), 1, 0);
  n = 0; while (u.tala && n++ < 40) { u = M.cambiarDestino(M.cambiarDestino(u, 0, lejos), 1, lejos); u = M.avanzar(u); if (M.enElPueblo(u) !== 1) break; }
  ok(!u.tala ? n === 18 : true, `con una persona en el pueblo tarda 18 s (fueron ${n}, quedaban ${M.enElPueblo(u)} en el pueblo)`);
  // etapas
  let e = { ...auto(M.nuevaPartida(3)), materiales: 60, bosque: {} };
  const pon = (s, tipo, x, y) => { s = M.edificar(s, tipo, x, y); let n = 0; while (M.enObra(s).length && n++ < 40) s = M.avanzar(s); return s; };   // levantar y esperar la obra
  e = pon(e, "casa", 0, 0); e = pon(e, "huerto", 1, 0);
  ok(M.etapa(e) === 1 && !M.puedeEdificar(e, "forja", 5, 5), "con dos edificios sigue siendo campamento");
  e = pon(e, "casa", 0, 1);
  ok(M.etapa(e) === 2 && M.puedeEdificar(e, "forja", 5, 5) && !M.puedeEdificar(e, "muralla", 5, 5) && /ya es una aldea/.test(e.registro.join(" ")), "con tres edificios es aldea: hay forja, no muralla");
  e = pon(e, "taller", 5, 0); e = pon(e, "enfermeria", 5, 1); e = pon(e, "atalaya", 5, 2);
  ok(M.etapa(e) === 3 && M.puedeEdificar(e, "muralla", 5, 5) && /ya es un pueblo/.test(e.registro.join(" ")), "con seis edificios es pueblo: hay muralla");
  // llegadas: en el giro, con cama libre y comida, llega alguien y el pueblo come más
  let g = { ...auto(M.nuevaPartida(3)), materiales: 10, comida: 30, bosque: {} };
  for (let i = 0; i < M.CICLO; i++) g = M.avanzar(g);
  ok(g.corredores.length === 3, "sin cama libre no llega nadie");
  g = M.edificar(g, "casa", 0, 0);
  const c0 = M.consumo(g);
  const giro = g.giro; while (g.giro === giro) g = M.avanzar(g);
  ok(g.corredores.length === 4 && g.corredores[3].estado === "ciudad" && /desde el laberinto/.test(g.registro.join(" ")), "con una cama libre, en el giro llega alguien");
  ok(M.consumo(g) === c0 + 1, "la persona nueva come");
  const giro2 = g.giro; while (g.giro === giro2) g = M.avanzar(g);
  ok(g.corredores.length === 4, "no llega nadie más si no hay cama");
  let h = M.edificar({ ...auto(M.nuevaPartida(3)), materiales: 10, comida: 0, bosque: {} }, "casa", 0, 0);
  h = { ...h, comida: 1, huertos: 0 };
  for (let i = 0; i < M.CICLO && !h.fin; i++) { h = { ...h, comida: 0 }; h = M.avanzar(h); }   // nunca junta las 3 de comida que hacen falta
  ok(h.corredores.length === 3, "sin comida nadie se queda");
}

// 20. piedras, mejoras con materiales y edades
{
  let s = auto(M.nuevaPartida(3));
  ok(Object.values(s.bosque).filter((v) => v === "piedra").length === 6 && M.hayPiedras(s, 0, 0), "seis solares tienen piedras");
  let t = M.talar(s, 0, 0), n = 0;
  while (t.tala && n++ < 40) t = M.avanzar(t);
  ok(n === 15 && t.materiales === M.MATERIALES_PIEDRA && M.puedeEdificar({ ...t, materiales: 9 }, "casa", 0, 0), `las piedras tardan 15 s con tres en casa y dan 3 materiales (fueron ${n} s, ${t.materiales} mat.)`);
  // equipo
  let e = { ...s, materiales: 5 };
  const antes = e.corredores[1];
  ok(M.puedeEquipar(e, 1), "con 3 materiales se equipa a un corredor");
  e = M.equipar(e, 1);
  ok(e.materiales === 2 && M.fuerzaDe(e, e.corredores[1]) === M.fuerzaDe(s, antes) + 1 && M.ojoDe(e, e.corredores[1]) === M.ojoDe(s, antes) + 1, "el equipo da 1 de carga y 1 de vista");
  ok(!M.puedeEquipar({ ...e, materiales: 9 }, 1), "el equipo es una vez por corredor");
  // mejorar edificios: desde aldea
  let p = libre({ ...s, materiales: 40 });
  p = M.edificar(M.edificar(p, "casa", 2, 1), "huerto", 4, 2);
  const camas = M.capacidad(p), prod = M.produccion(p);
  ok(M.puedeMejorar(p, 2, 1) && !M.puedeMejorar({ ...p, sinEtapas: false }, 2, 1), "las mejoras de edificio llegan con la aldea");
  p = M.mejorar(M.mejorar(p, 2, 1), 4, 2);
  ok(M.capacidad(p) === camas + 1 && M.produccion(p) === prod + 1 && !M.puedeMejorar(p, 2, 1), "casa grande: una cama más; huerto con riego: +1 de comida");
  // edades
  ok(s.corredores.every((c) => M.puedeSalir(c)) && s.corredores.map((c) => c.anios).join() === "0,1,2", "empiezan adultos y con edades distintas");
  let g = s;
  const giros = M.GIROS_ADULTO - 2;
  while (g.giro < giros && !g.fin) { g = { ...g, comida: 50 }; g = M.avanzar(g); }
  const viejo = g.corredores[2];
  ok(viejo.edad === "anciano" && g.corredores[0].edad === "adulto", `tras ${giros} giros el mayor ya es anciano y el menor no`);
  ok(g.conocimiento === giros + 1, `1 de conocimiento por giro y 1 más al retirarse (${g.conocimiento})`);
  const d = M.distancias(M.mapaPlan(g), { x: 7, y: 7 });
  let cerca = null;
  for (const [k, v] of d) if (v >= 2 && v <= 4 && !M.esCiudad(k % 15, Math.floor(k / 15))) { cerca = { x: k % 15, y: Math.floor(k / 15) }; break; }
  ok(cerca && M.enviar(g, 2, cerca, 3) === g && M.enviar(g, 0, cerca, 3) !== g, "un anciano no sale al laberinto; un adulto sí");
  ok(M.produccion(g) === M.produccion({ ...g, corredores: g.corredores.map((c) => c.id === 2 ? { ...c, edad: "adulto" } : c) }) + 1, "un anciano en casa suma 1 de comida");
  // niños
  let k = { ...s, corredores: s.corredores.map((c) => c.id === 1 ? { ...c, edad: "nino", anios: 0 } : c) };
  ok(M.enElPueblo(k) === 2 && !M.puedeEquipar({ ...k, materiales: 9 }, 1), "un niño no trabaja ni se equipa");
  while (k.giro < M.GIROS_NINO && !k.fin) { k = { ...k, comida: 50 }; k = M.avanzar(k); }
  ok(k.corredores[1].edad === "adulto" && k.corredores[1].anios === 0, `un niño crece en ${M.GIROS_NINO} giros`);
  // solo ancianos: nadie puede salir
  let f = M.avanzar({ ...s, corredores: s.corredores.map((c) => ({ ...c, edad: "anciano" })) });
  ok(f.fin && f.fin.tipo === "derrota", "si solo quedan ancianos, la partida se pierde");
}

// 21. las obras llevan tiempo: levantar, desmontar y mover
{
  let s = { ...auto(M.nuevaPartida(3)), materiales: 10, comida: 50 };
  s = M.edificar(s, "casa", 2, 1);
  ok(s.materiales === 8 && M.enObra(s).length === 1 && M.cuantos(s, "casa") === 0 && M.capacidad(s) === 3, "una casa en obra todavía no da cama");
  ok(!M.puedeEdificar(s, "huerto", 2, 1) && !M.puedeDesmontar(s, 2, 1), "un solar en obra está ocupado");
  let n = 0; while (M.enObra(s).length && n++ < 40) s = M.avanzar(s);
  ok(n === 8 && M.cuantos(s, "casa") === 1 && M.capacidad(s) === 4, `con tres en casa la casa tarda 8 s (fueron ${n})`);
  ok(M.trabajoObra({ tipo: "forja" }) > M.trabajoObra({ tipo: "casa" }) && M.trabajoObra({ tipo: "casa", obra: { tipo: "desmontar" } }) === 8, "los edificios grandes tardan más, y desmontar la mitad");
  { const o = M.obreros(M.talar(M.edificar(s, "huerto", 4, 2), 1, 0)); ok(o.length === 2 && o[0].que === "levantar" && o[0].x === 4 && o[1].que === "despejar" && o[1].x === 1, "se sabe quién trabaja en la obra y quién despeja"); }
  // obra y tala a la vez se reparten las manos
  let r = M.talar(M.edificar(s, "huerto", 4, 2), 1, 0); n = 0;
  while (M.enObra(r).length && n++ < 40) r = M.avanzar(r);
  ok(n === 12 && r.tala && r.tala.hecho === 12 && M.trabajoObra({ tipo: "huerto" }) === 12, `con obra y tala a la vez, una mano para cada una (obra en ${n} s, tala ${r.tala && r.tala.hecho})`);
  // desmontar: deja de servir enseguida, y al terminar devuelve los materiales
  const mat = s.materiales;
  let d = M.desmontar(s, 2, 1);
  ok(M.capacidad(d) === 3 && M.edificioEn(d, 2, 1) && !M.puedeEdificar(d, "huerto", 2, 1), "al empezar a desmontar la casa deja de servir, pero el solar sigue ocupado");
  n = 0; while (M.enObra(d).length && n++ < 40) d = M.avanzar(d);
  ok(n === 4 && !M.edificioEn(d, 2, 1) && d.materiales === mat + 2, `desmontar tarda la mitad que levantar (${n} s), deja el solar vacío y devuelve los materiales (${d.materiales})`);
  // mover: se vuelve a levantar en otro solar
  d = M.edificar(d, "casa", 3, 4); n = 0; while (M.enObra(d).length && n++ < 40) d = M.avanzar(d);
  ok(M.edificioEn(d, 3, 4) && !M.edificioEn(d, 3, 4).obra && d.materiales === mat, "mover es desmontar y volver a levantar: cuesta tiempo, no materiales");
  // sin nadie que trabaje, la obra no avanza
  let v = M.edificar({ ...s, corredores: s.corredores.map((c) => ({ ...c, edad: "nino" })) }, "huerto", 4, 2);
  v = M.avanzar(v);
  ok(M.enObra(v)[0].obra.hecho === 0, "sin adultos ni ancianos en casa la obra queda parada");
  // desmontar la forja quita la llave
  let f = libre({ ...s, materiales: 30 }); f = M.edificar(f, "forja", 4, 2);
  ok(f.llave && !M.desmontar({ ...f, sinEtapas: false }, 4, 2).llave, "sin forja no hay llave");
}

// 22. el vivero, plantar y la leña de la hoguera
{
  const giro = (s) => { const g = s.giro; let n = 0; while (s.giro === g && !s.fin && n++ < 70) { s = { ...s, comida: 50 }; s = M.avanzar(s); } return s; };
  let s = { ...auto(M.nuevaPartida(3)), materiales: 10, comida: 50 };
  ok(!M.puedePlantar(s, 2, 1), "sin vivero no se planta");
  s = M.edificar(s, "vivero", 2, 1); let n = 0; while (M.enObra(s).length && n++ < 40) s = M.avanzar(s);
  ok(M.cuantos(s, "vivero") === 1 && M.puedePlantar(s, 4, 2) && !M.puedePlantar(s, 2, 1) && !M.puedePlantar(s, 1, 0) && !M.puedePlantar(s, 2, 2), "con vivero se planta en solares vacíos");
  s = M.plantar(s, 4, 2);
  ok(M.esBrote(s, 4, 2) && !M.puedeEdificar(s, "casa", 4, 2) && M.arbolesCrecidos(s) === 22, "lo plantado ocupa el solar y todavía no es un árbol");
  s = giro(s); ok(M.esBrote(s, 4, 2), "al primer giro sigue creciendo");
  s = giro(s); ok(!M.esBrote(s, 4, 2) && M.hayArboles(s, 4, 2) && M.arbolesCrecidos(s) === 23, `a los ${M.GIROS_ARBOL} giros es un árbol`);
  const mat = s.materiales; let t = M.talar(s, 4, 2); n = 0; while (t.tala && n++ < 40) t = M.avanzar(t);
  ok(t.materiales === mat + 1, "el árbol plantado se tala y da material");
  // sin árboles la hoguera quema materiales; sin materiales, noche a oscuras
  let p = { ...auto(M.nuevaPartida(3)), materiales: 1, comida: 50, bosque: { "0,0": "piedra" }, pueblo: [{ tipo: "casa", x: 2, y: 1 }] };
  const bal = p.balance;
  p = giro(p);
  ok(p.materiales === 0 && !p.sinFuego && p.corredores.length === 4, "sin árboles la hoguera quema 1 material, y la gente sigue llegando");
  const b1 = p.balance;
  p = giro({ ...p, pueblo: [...p.pueblo, { tipo: "casa", x: 3, y: 4 }] });
  ok(p.sinFuego && p.corredores.length === 4 && p.balance < b1, "sin árboles ni materiales: noche a oscuras, no llega nadie y crece el miedo");
  p = giro({ ...p, materiales: 3 });
  ok(!p.sinFuego && p.materiales === 2 && p.corredores.length === 5, "con leña la hoguera vuelve y la gente también");
  let q = giro({ ...auto(M.nuevaPartida(3)), materiales: 4, comida: 50 });
  ok(q.materiales === 4 && !q.sinFuego, "mientras quede un árbol, la hoguera no gasta nada");
}

// 23. oficios: el jugador reparte a la gente
{
  let s = { ...M.nuevaPartida(3), materiales: 20, comida: 50 };
  ok(s.corredores.every((c) => M.oficioDe(c) === "libre") && M.obreros(s).length === 0, "al empezar nadie tiene oficio");
  // sin constructor la obra no avanza
  s = M.edificar(s, "casa", 2, 1);
  let q = s; for (let i = 0; i < 5; i++) q = M.avanzar(q);
  ok(M.enObra(q)[0].obra.hecho === 0, "sin constructores la obra queda parada");
  // con uno tarda 16 s; con tres, 6
  let u = M.asignar(s, 0, "obra"), n = 0; while (M.enObra(u).length && n++ < 60) u = M.avanzar(u);
  ok(n === 16, `un constructor levanta la casa en 16 s (fueron ${n})`);
  u = M.asignar(M.asignar(M.asignar(s, 0, "obra"), 1, "obra"), 2, "obra"); n = 0; while (M.enObra(u).length && n++ < 60) u = M.avanzar(u);
  ok(n === 6, `tres constructores, en 6 s (fueron ${n})`);
  // leñadores: solo ellos talan
  let l = M.talar(M.asignar(s, 0, "obra"), 1, 0);
  for (let i = 0; i < 5; i++) l = M.avanzar(l);
  ok(l.tala.hecho === 0 && M.enObra(l)[0].obra.hecho === 5, "un constructor no tala");
  l = M.asignar(l, 1, "lena"); for (let i = 0; i < 5; i++) l = M.avanzar(l);
  ok(l.tala.hecho === 5 && M.obreros(l).some((o) => o.id === 1 && o.que === "despejar" && o.x === 1), "el leñador sí, y se sabe dónde está");
  // hortelanos: uno por huerto
  let h = { ...s, pueblo: [{ tipo: "huerto", x: 4, y: 2 }], huertos: 1 };
  const base = M.produccion(h);
  h = M.asignar(M.asignar(h, 0, "huerta"), 1, "huerta");
  ok(M.produccion(h) === base + 1 && M.hortelanos(h) === 1, "dos hortelanos con un solo huerto rinden como uno");
  ok(M.produccion({ ...h, corredores: h.corredores.map((c) => c.id === 1 ? { ...c, edad: "anciano" } : c) }) === base + 2, "un anciano hortelano no necesita huerto");
  // quien sale al laberinto no trabaja, y al volver retoma su oficio
  const d = M.distancias(M.mapaPlan(s), { x: 7, y: 7 });
  let cerca = null;
  for (const [k, v] of d) if (v >= 2 && v <= 4 && !M.esCiudad(k % 15, Math.floor(k / 15))) { cerca = { x: k % 15, y: Math.floor(k / 15) }; break; }
  let f = M.enviar(M.asignar(s, 0, "obra"), 0, cerca, 4);
  ok(f.corredores[0].estado === "fuera" && M.obreros(f).length === 0 && f.corredores[0].oficio === "obra", "un constructor puede salir al laberinto: mientras tanto la obra espera y conserva su oficio");
  ok(!M.puedeAsignar({ ...s, corredores: s.corredores.map((c) => c.id === 1 ? { ...c, edad: "nino" } : c) }, 1, "obra"), "los niños no tienen oficio");
}

console.log(fallos === 0 ? "TODO OK" : `${fallos} fallos`);
process.exit(fallos ? 1 : 0);
