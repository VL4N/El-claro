// Motor de El Claro, fase 1. Lógica pura: cada función recibe un estado y devuelve uno nuevo.
// No toca el DOM. Se prueba con node y se usa desde index.html.

// El tablero es cuadrado. Su tamaño depende de la partida (15 o 19), así que es un valor del módulo
// que cada función pública fija a partir del mapa que recibe.
export let ANCHO = 15;
export let ALTO = 15;
let CX = 7;                        // centro del tablero: ahí está la ciudad
export const LETRAS = "ABCDEFGHIJKLMNOPQRS";
export function fijarTamano(n) { if (n && n !== ANCHO) { ANCHO = n; ALTO = n; CX = (n - 1) / 2; } }
export const centro = () => CX;
export const COSTO_LLAVE = 6;      // materiales para forjar la llave de la salida en los niveles 1 y 2
export const costoLlaveDe = (nivel) => [6, 6, 8, 8, 10][Math.max(1, Math.min(5, nivel || 1)) - 1];
export const costoLlave = (s) => s.costoLlave || COSTO_LLAVE;
export const CADA_CUANTOS_GIROS_BROTA = 2;   // cada cuántos giros aparecen escombros nuevos
export const FUERZA_PESADOS = 4;   // carga mínima para mover escombros pesados
export const MATERIALES_PESADOS = 4;
export const CICLO_RAPIDO = 45;    // giro adelantado cuando el laberinto "se abre"
// El tiempo avanza en "ticks" (un segundo de juego a velocidad normal).
export const TICK_ECONOMIA = 6;    // cada cuántos ticks la ciudad produce y consume, y los corredores gastan una ración
export const CICLO = 60;           // cada cuántos ticks gira el laberinto (un minuto)
export const TURNOS_MAX = 480;     // duración de la partida en ticks (8 minutos)
export const CAPACIDAD = 3;        // materiales que carga un corredor sin atributo especial
export const TICKS_CAIDO = 60;     // tiempo para rescatar a un corredor caído antes de que muera
export const TICKS_HERIDO = 60;    // recuperación de un herido sin enfermería
export const TICKS_HERIDO_ENFERMERIA = 30;
export const COSTO_ENFERMERIA = 4;
export const TICKS_LUTO = 60;      // un corredor de luto no sale
export const TICKS_ENCIERRO = 30;  // evento de facción: nadie sale
export const COSTO_HUERTO = 4;
export const COSTO_TALLER = 5;
export const COSTO_ATAJO = 2;      // conocimiento para atravesar una pared
export const PUNTOS_SALIDA = 10;
export const RACIONES_MAX = 10;
export const MARCAS_PARA_SALIR = 4;   // marcas leídas que hacen falta para que la salida se abra

const NOMBRES = ["Ira", "Teo", "Noa", "Sol", "Bru", "Lía", "Eli", "Dan", "Uma", "Rai", "Vera", "Nilo", "Ada", "Tomé", "Luz",
  "Cai", "Mara", "Iván", "Ona", "Rufo", "Sira", "Beni", "Zoe", "Lalo", "Nila", "Gael", "Pía", "Koa", "Dalia", "Ciro"];

// ---------- quién es cada corredor ----------
export const FUERTES = {
  rapido: { nombre: "rápido", velocidad: 2, fuerza: 2, ojo: 1, frase: "Corre más que nadie, pero carga poco." },
  fuerte: { nombre: "fuerte", velocidad: 1, fuerza: 5, ojo: 1, frase: "Carga casi el doble que los demás." },
  ojo: { nombre: "buen ojo", velocidad: 1, fuerza: 3, ojo: 2, frase: "Ve más lejos: destapa el doble de laberinto a su paso." },
  comun: { nombre: "sin destacar", velocidad: 1, fuerza: 3, ojo: 1, frase: "No destaca en nada y no falla en nada." },
};
const ORIGENES = [
  "Nació en El Claro y nunca vio el cielo abierto.", "Llegó de niño con la última generación que intentó salir.",
  "Aprendió a leer con las marcas de los muros.", "Cuida el huerto cuando no sale.",
  "Dice que oye girar el laberinto por las noches.", "Dibuja mapas de memoria en la pared de su casa.",
  "No habla de lo que vio en su primera expedición.", "Es quien más veces ha vuelto con las manos vacías, y sigue saliendo.",
  "Repara las herramientas del taller.", "Cuenta historias de la salida a los más chicos.",
  "Perdió a alguien en el laberinto y no lo nombra.", "Guarda una piedra de cada expedición.",
];
const PARENTESCOS = ["hermana", "hermano", "pareja", "amiga de infancia", "amigo de infancia", "madre", "padre", "hija", "hijo", "prima", "primo"];

export function crearCorredor(id, rng, existentes, fuerteId = null, forzarVinculo = false) {
  const claves = Object.keys(FUERTES);
  const fuerte = fuerteId || claves[Math.floor(rng() * claves.length)];
  const f = FUERTES[fuerte];
  let vinculo = null;
  const vivos = existentes.filter((c) => c.estado !== "muerto" && c.estado !== "ido");
  if (vivos.length && (forzarVinculo || rng() < 0.65)) {
    const otro = vivos[Math.floor(rng() * vivos.length)];
    vinculo = { id: otro.id, texto: `${PARENTESCOS[Math.floor(rng() * PARENTESCOS.length)]} de ${otro.nombre}` };
  }
  const origen = ORIGENES[Math.floor(rng() * ORIGENES.length)];
  const historia = [f.frase, vinculo ? `${origen} Es ${vinculo.texto}.` : origen];
  return {
    id, nombre: NOMBRES[id % NOMBRES.length], ...casa(id), raciones: 0, carga: 0, destino: null, estado: "ciudad", atajo: false,
    fuerte, velocidad: f.velocidad, fuerza: f.fuerza, ojo: f.ojo, historia, vinculo,
    lleva: null, caidoEn: null, heridoEn: null, lutoHasta: 0,
    oficio: "libre",   // qué hace cuando está en el pueblo: lo decide el jugador
    edad: "adulto", anios: 0, equipo: false,   // anios: giros que lleva en su edad
  };
}

// Están unidos si uno es vínculo del otro.
export function unidos(a, b) {
  return (a.vinculo && a.vinculo.id === b.id) || (b.vinculo && b.vinculo.id === a.id);
}
// ---------- las edades ----------
// Cada giro del laberinto es un año. Los niños no salen y crecen; los adultos son los corredores;
// los ancianos ya no salen, pero trabajan en el pueblo y se alimentan solos cuidando la huerta.
export const GIROS_NINO = 2;       // giros hasta que un niño es adulto
export const GIROS_ADULTO = 7;     // giros que un adulto puede salir al laberinto
export const edadDe = (c) => c.edad || "adulto";
export const puedeSalir = (c) => edadDe(c) === "adulto";
export const girosQueLeQuedan = (c) => edadDe(c) === "nino" ? GIROS_NINO - (c.anios || 0) : edadDe(c) === "adulto" ? GIROS_ADULTO - (c.anios || 0) : null;
export const CORREDORES_MAX = 8;                           // tope absoluto; el real depende de las casas
export const COSTO_RECLUTA = { materiales: 1, comida: 2 };
// lugar de cada corredor en la plaza cuando está en la ciudad
export const casa = (id) => ({ x: CX - 1 + (id % 3), y: CX - 1 + Math.floor(id / 3) % 3 });
// ---------- azar determinista ----------
export function crearRng(semilla) {
  let a = semilla >>> 0;
  return function () {
    a |= 0; a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// ---------- celdas ----------
export const esCiudad = (x, y) => Math.abs(x - CX) <= 1 && Math.abs(y - CX) <= 1;
export const enTablero = (x, y) => x >= 0 && x < ANCHO && y >= 0 && y < ALTO;
export const celda = (mapa, x, y) => mapa[y][x];
export const pasable = (mapa, x, y) => enTablero(x, y) && mapa[y][x] !== "#";

function ponerCelda(mapa, x, y, ch) {
  const fila = mapa[y].split("");
  fila[x] = ch;
  const copia = mapa.slice();
  copia[y] = fila.join("");
  return copia;
}

// ---------- biblioteca de reglas ----------
// Un patrón es una lista de líneas (filas o columnas) y cómo se mueven en cada giro.
//   tipo: "fila" | "columna"; indice: base 0; dir: +1 (derecha/abajo) o -1 (izquierda/arriba)
//   modo: "fijo" (cada giro), "alterna" (cambia de sentido cada giro), "cada2" (solo en giros pares)
// Las filas 6, 7 y 8 y las columnas 6, 7 y 8 nunca se mueven: ahí está la ciudad.
const F = (indice, dir, modo = "fijo") => ({ tipo: "fila", indice, dir, modo });
const C = (indice, dir, modo = "fijo") => ({ tipo: "columna", indice, dir, modo });

export const BIBLIOTECA = [
  { nombre: "norte y sur", dificultad: 1, pista: "las filas pares del norte van hacia un lado y las del sur hacia el otro",
    lineas: [F(1, 1), F(3, 1), F(5, 1), F(9, -1), F(11, -1), F(13, -1)] },
  { nombre: "corriente", dificultad: 1, pista: "todas las filas pares van al mismo lado",
    lineas: [F(1, 1), F(3, 1), F(5, 1), F(9, 1), F(11, 1), F(13, 1)] },
  { nombre: "espejo", dificultad: 1, pista: "como norte y sur, pero al revés",
    lineas: [F(1, -1), F(3, -1), F(5, -1), F(9, 1), F(11, 1), F(13, 1)] },
  { nombre: "anillos", dificultad: 2, pista: "las filas se alternan según su distancia a la ciudad",
    lineas: [F(1, 1), F(3, -1), F(5, 1), F(9, 1), F(11, -1), F(13, 1)] },
  { nombre: "cascada", dificultad: 2, pista: "aquí lo que se mueve son columnas, no filas",
    lineas: [C(1, 1), C(3, 1), C(5, 1), C(9, -1), C(11, -1), C(13, -1)] },
  { nombre: "cruz", dificultad: 2, pista: "dos filas y dos columnas, nada más",
    lineas: [F(3, 1), F(11, 1), C(3, 1), C(11, 1)] },
  { nombre: "marea", dificultad: 3, pista: "las filas van y vuelven: un giro hacia un lado, el siguiente hacia el otro",
    lineas: [F(1, 1, "alterna"), F(3, 1, "alterna"), F(5, 1, "alterna"), F(9, -1, "alterna"), F(11, -1, "alterna"), F(13, -1, "alterna")] },
  { nombre: "lento", dificultad: 3, pista: "solo se mueve en giros pares",
    lineas: [F(1, 1, "cada2"), F(5, 1, "cada2"), F(9, -1, "cada2"), F(13, -1, "cada2")] },
  { nombre: "borde", dificultad: 3, pista: "el borde del laberinto gira como una rueda",
    lineas: [F(0, 1), C(14, 1), F(14, -1), C(0, -1)] },
  { nombre: "mixto", dificultad: 4, pista: "algunas filas y algunas columnas, con comportamientos distintos",
    lineas: [F(1, 1), F(3, 1), C(11, -1, "alterna"), C(13, -1, "alterna")] },
  { nombre: "respiración", dificultad: 4, pista: "las filas cercanas a la ciudad van y vuelven; las lejanas, solo a veces",
    lineas: [F(5, 1, "alterna"), F(9, -1, "alterna"), F(1, 1, "cada2"), F(13, -1, "cada2")] },
  { nombre: "remolino", dificultad: 5, pista: "filas y columnas, en sentidos cruzados y con ritmo propio",
    lineas: [F(2, 1, "alterna"), F(12, -1, "alterna"), C(2, -1), C(12, 1), F(5, 1, "cada2"), F(9, -1, "cada2")] },
];

export const DIFICULTAD_MAX = 5;

// La biblioteca está escrita para un tablero de 15. En uno más grande las líneas conservan su
// distancia a la ciudad, y el borde sigue siendo el borde.
export function patronParaTamano(patron, n) {
  const c = (n - 1) / 2;
  const idx = (i) => i === 0 ? 0 : i === 14 ? n - 1 : i - 7 + c;
  return { ...patron, lineas: patron.lineas.map((l) => ({ ...l, indice: idx(l.indice) })) };
}
const CUADRANTES = [[1, -1], [-1, 1], [-1, -1], [1, 1]];
// A cuántas celdas de la ciudad, como mínimo, quedan las marcas claras. Crece con el nivel en el tablero grande.
export const distanciaMarcas = (n, dificultad) => n > 15 ? 4 + Math.max(3, Math.min(5, dificultad || 3)) : 5;
export const tamanoDe = (dificultad) => dificultad && dificultad >= 3 ? 19 : 15;
export const marcasDe = (dificultad) => [4, 4, 5, 5, 6][Math.max(1, Math.min(5, dificultad || 1)) - 1];

// Elige un patrón al azar. Con `dificultad` (1 a 5) elige solo entre los de ese nivel;
// en el nivel máximo mezcla los dos niveles más altos para que no se repita siempre el mismo.
export function elegirPatron(rng, dificultad = null) {
  let candidatos = BIBLIOTECA;
  if (dificultad) {
    const d = Math.max(1, Math.min(DIFICULTAD_MAX, dificultad | 0));
    candidatos = BIBLIOTECA.filter((p) => d === DIFICULTAD_MAX ? p.dificultad >= d - 1 : p.dificultad === d);
    if (!candidatos.length) candidatos = BIBLIOTECA;
  }
  return candidatos[Math.floor(rng() * candidatos.length)];
}

// Nivel sugerido según las partidas ya jugadas con estas reglas: sube una dificultad por victoria.
export function dificultadSugerida(victorias) {
  return Math.max(1, Math.min(DIFICULTAD_MAX, 1 + (victorias | 0)));
}

// Lo que dicen las marcas, en orden de lectura: primero la idea general del patrón,
// después una línea por marca, sin decir hacia dónde (eso lo confirma la sala de mapas).
export function pistasDePatron(patron, rng) {
  const lineas = patron.lineas.slice();
  for (let i = lineas.length - 1; i > 0; i--) { const j = Math.floor(rng() * (i + 1)); [lineas[i], lineas[j]] = [lineas[j], lineas[i]]; }
  const deLinea = (l) => {
    const nombre = nombreLinea(l.tipo, l.indice);
    const ritmo = l.modo === "alterna" ? ", y no siempre hacia el mismo lado" : l.modo === "cada2" ? ", pero no en todos los giros" : "";
    return `la ${nombre} se mueve${ritmo}`;
  };
  return [patron.pista, ...lineas.map(deLinea)];
}

// Desplazamiento real de una línea en el giro número `giro` (el primero es 1). 0 si no se mueve.
export function pasoLinea(linea, giro) {
  if (linea.modo === "alterna") return giro % 2 === 1 ? linea.dir : -linea.dir;
  if (linea.modo === "cada2") return giro % 2 === 0 ? linea.dir : 0;
  return linea.dir;
}

export function lineaDePatron(patron, tipo, indice) {
  return patron.lineas.find((l) => l.tipo === tipo && l.indice === indice) || null;
}

function rotarTexto(fila, paso) {
  const n = fila.length; const k = ((paso % n) + n) % n;
  return k ? fila.slice(n - k) + fila.slice(0, n - k) : fila;
}

// ---------- cambio del laberinto ----------
export function desplazarMapa(mapa, patron, giro) {
  fijarTamano(mapa.length);
  let m = mapa.slice();
  for (const l of patron.lineas) {
    const paso = pasoLinea(l, giro);
    if (!paso) continue;
    if (l.tipo === "fila") m[l.indice] = rotarTexto(m[l.indice], paso);
    else {
      const col = m.map((f) => f[l.indice]).join("");
      const nueva = rotarTexto(col, paso);
      m = m.map((f, y) => f.slice(0, l.indice) + nueva[y] + f.slice(l.indice + 1));
    }
  }
  return m;
}

export function desplazarCoord(x, y, patron, giro) {
  for (const l of patron.lineas) {
    const paso = pasoLinea(l, giro);
    if (!paso) continue;
    if (l.tipo === "fila" && l.indice === y) x = (x + paso + ANCHO) % ANCHO;
    else if (l.tipo === "columna" && l.indice === x) y = (y + paso + ALTO) % ALTO;
  }
  return { x, y };
}

// ---------- caminos ----------
// BFS con hasta `paredes` celdas de pared permitidas. Devuelve lista de pasos (sin el origen) o null.
export function camino(mapa, desde, hasta, paredes = 0) {
  fijarTamano(mapa.length);
  const clave = (x, y, p) => (y * ANCHO + x) * 2 + p;
  const previo = new Map();
  const cola = [[desde.x, desde.y, 0]];
  previo.set(clave(desde.x, desde.y, 0), null);
  while (cola.length) {
    const [x, y, p] = cola.shift();
    if (x === hasta.x && y === hasta.y) {
      const pasos = [];
      let k = clave(x, y, p);
      while (previo.get(k)) {
        const [px, py, pp, cx, cy] = previo.get(k);
        pasos.push({ x: cx, y: cy });
        k = clave(px, py, pp);
      }
      return pasos.reverse();
    }
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      const nx = x + dx, ny = y + dy;
      if (!enTablero(nx, ny)) continue;
      if (mapa[ny][nx] === "X") continue;   // celda vedada para esta ruta
      const muro = mapa[ny][nx] === "#";
      const np = p + (muro ? 1 : 0);
      if (np > paredes) continue;
      const k = clave(nx, ny, np);
      if (previo.has(k)) continue;
      previo.set(k, [x, y, p, nx, ny]);
      cola.push([nx, ny, np]);
    }
  }
  return null;
}

export function distancias(mapa, desde) {
  fijarTamano(mapa.length);
  const dist = new Map();
  const cola = [desde];
  dist.set(desde.y * ANCHO + desde.x, 0);
  while (cola.length) {
    const { x, y } = cola.shift();
    const d = dist.get(y * ANCHO + x);
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      const nx = x + dx, ny = y + dy;
      if (!pasable(mapa, nx, ny) || dist.has(ny * ANCHO + nx)) continue;
      dist.set(ny * ANCHO + nx, d + 1);
      cola.push({ x: nx, y: ny });
    }
  }
  return dist;
}

export function celdaCiudadMasCercana(mapa, desde) {
  fijarTamano(mapa.length);
  let mejor = null;
  for (let y = CX - 1; y <= CX + 1; y++) for (let x = CX - 1; x <= CX + 1; x++) {
    const c = camino(mapa, desde, { x, y });
    if (c && (!mejor || c.length < mejor.pasos)) mejor = { x, y, pasos: c.length };
  }
  return mejor;
}

// ---------- generación ----------
function mapaAleatorio(rng) {
  const mapa = [];
  for (let y = 0; y < ALTO; y++) {
    let fila = "";
    for (let x = 0; x < ANCHO; x++) {
      if (esCiudad(x, y)) fila += "C";
      else fila += rng() < 0.32 ? "#" : ".";
    }
    mapa.push(fila);
  }
  return mapa;
}

function colocar(mapa, rng, ch, cantidad, filtro) {
  let m = mapa;
  let intentos = 0;
  while (cantidad > 0 && intentos < 2000) {
    intentos++;
    const x = Math.floor(rng() * ANCHO), y = Math.floor(rng() * ALTO);
    if (m[y][x] !== "." || !filtro(x, y)) continue;
    m = ponerCelda(m, x, y, ch);
    cantidad--;
  }
  return m;
}

export function evaluarMapa(mapa, patron) {
  fijarTamano(mapa.length);
  const estados = [];
  let m = mapa;
  for (let i = 0; i <= Math.floor(TURNOS_MAX / CICLO); i++) {
    estados.push(m);
    m = desplazarMapa(m, patron, i + 1);
  }
  const origen = { x: CX, y: CX };
  const resumen = estados.map((e) => {
    const dist = distancias(e, origen);
    let salida = null;
    const hallazgos = [];
    for (let y = 0; y < ALTO; y++) for (let x = 0; x < ANCHO; x++) {
      const ch = e[y][x];
      if (ch === "S") salida = dist.get(y * ANCHO + x) ?? null;
      if (ch === "M" || ch === "K" || ch === "P" || ch === "B") hallazgos.push(dist.has(y * ANCHO + x));
    }
    const abiertas = e.join("").split("").filter((c) => c !== "#").length;
    return { alcanzables: dist.size, abiertas, salida, hallazgos };
  });
  const salidaAbierta = resumen.map((r) => r.salida !== null);
  const ventanas = salidaAbierta.slice(1).filter(Boolean).length;
  const distanciasOk = resumen.every((r) => r.salida === null || (r.salida >= (mapa.length > 15 ? 13 : 10) && r.salida <= (mapa.length > 15 ? 24 : 16)));
  const ciudadOk = resumen.every((r) => r.alcanzables >= r.abiertas * 0.6);
  const nh = resumen[0].hallazgos.length;
  const hallazgosOk = Array.from({ length: nh }, (_, i) => resumen.filter((r) => r.hallazgos[i]).length >= Math.ceil(resumen.length / 2)).every(Boolean);
  const n = resumen.length - 1;
  const valido = !salidaAbierta[0] && ventanas >= Math.ceil(n / 4) && ventanas <= Math.ceil(n * 0.6) && distanciasOk && ciudadOk && hallazgosOk;
  return { valido, salidaAbierta, resumen };
}

export function generarMapa(semilla, patronFijo = null, dificultad = null) {
  const rng = crearRng(semilla);
  const n = tamanoDe(dificultad);
  fijarTamano(n);
  const patron = patronParaTamano(patronFijo || elegirPatron(rng, dificultad), n);
  const marcasNecesarias = marcasDe(dificultad);
  const grande = n > 15;
  for (let intento = 0; intento < 6000; intento++) {
    let m = mapaAleatorio(rng);
    // la salida va en un borde, lejos del centro
    const lado = Math.floor(rng() * 4);
    const k = 1 + Math.floor(rng() * (ANCHO - 2));
    const [sx, sy] = [[k, 0], [k, ALTO - 1], [0, k], [ANCHO - 1, k]][lado];
    if (m[sy][sx] === "#") m = ponerCelda(m, sx, sy, ".");
    m = ponerCelda(m, sx, sy, "S");
    const dist = (x, y) => Math.abs(x - CX) + Math.abs(y - CX);
    m = colocar(m, rng, "M", grande ? 16 : 10, (x, y) => dist(x, y) >= 3);
    // las marcas quedan lejos de la ciudad: hay que salir de verdad para leerlas
    // y repartidas: una por cuadrante, en ronda, para que no se lean todas saliendo en una sola dirección
    const lejosMarca = distanciaMarcas(n, dificultad);
    for (let i = 0; i < marcasNecesarias; i++) {
      const [qx, qy] = CUADRANTES[i % 4];
      m = colocar(m, rng, "K", 1, (x, y) => dist(x, y) >= lejosMarca && Math.sign(x - CX) === qx && Math.sign(y - CX) === qy);
    }
    // hallazgos que piden un rasgo: escombros pesados (solo alguien fuerte) y marcas borrosas (solo buen ojo)
    m = colocar(m, rng, "P", 1, (x, y) => Math.max(Math.abs(x - CX), Math.abs(y - CX)) === 2);   // a la vista desde la ciudad
    m = colocar(m, rng, "P", grande ? 2 : 1, (x, y) => dist(x, y) >= 4);
    m = colocar(m, rng, "B", 2, (x, y) => dist(x, y) >= 4 && dist(x, y) <= (grande ? 8 : 7));
    if (evaluarMapa(m, patron).valido) return { mapa: m, patron, marcasNecesarias, intentos: intento + 1 };
  }
  return null;
}

// ---------- estado ----------
export const VISION = 1;            // radio de visión de un corredor (celdas, en cuadrado)
export const VISION_CIUDAD = 1;     // anillo visible alrededor de la ciudad

export function nuevaPartida(semilla = Date.now() % 1000000, patronFijo = null, dificultad = null) {
  const gen = generarMapa(semilla, patronFijo, dificultad);
  if (!gen) throw new Error("No se pudo generar un mapa válido con la semilla " + semilla);
  fijarTamano(gen.mapa.length);
  const conocido = Array.from({ length: ALTO }, () => "?".repeat(ANCHO));
  const vistoEn = Array.from({ length: ALTO }, () => new Array(ANCHO).fill(-1));
  const rngGente = crearRng(semilla + 99);
  const fuertes = ["rapido", "fuerte", "ojo"];
  for (let i = 2; i > 0; i--) { const j = Math.floor(rngGente() * (i + 1)); [fuertes[i], fuertes[j]] = [fuertes[j], fuertes[i]]; }
  const corredores = [];
  for (let i = 0; i < 3; i++) corredores.push({ ...crearCorredor(i, rngGente, corredores, fuertes[i], i === 2), anios: i });   // no envejecen todos a la vez
  const s = {
    semilla, turno: 1, mapa: gen.mapa, patron: gen.patron, conocido, vistoEn, giro: 0,
    pistas: pistasDePatron(gen.patron, crearRng(semilla + 7)), pistasLeidas: [],
    historial: [],        // un registro por giro: { giro, antes, despues, cambios }
    proximoGiro: CICLO,   // tick en el que ocurre el próximo giro
    conocidasPrev: 0,     // celdas conocidas al último giro, para medir cuánto se exploró
    humor: "quieto",      // cómo reaccionó el laberinto en el último giro: quieto, cierra, abre
    aviso: null,          // { turno, texto }: lo último que hizo el laberinto, para mostrarlo
    comida: 14, materiales: 0, conocimiento: 0, hambre: 0, marcas: 0,
    huertos: 0, taller: false, enfermeria: false, llave: false,
    bosque: bosqueInicial(), tala: null,
    pueblo: [],           // edificios colocados: { tipo, x, y } en la cuadrícula de 6 x 6 solares
    marcasNecesarias: gen.marcasNecesarias, nivel: dificultad || gen.patron.dificultad,
    costoLlave: costoLlaveDe(dificultad || gen.patron.dificultad),
    balance: 0,           // facciones: -10 (quedarse) a +10 (salir)
    salidasCiclo: 0,      // expediciones enviadas desde el último giro
    eventos: [], eventosDisparados: [], encierroHasta: 0, pendientes: [],
    corredores, salidaAlcanzada: false, salidaConocida: false,
    conocidoAnterior: null, cambiosGiro: [], cambiosEn: -100,
    lineasConocidas: {},  // "f3" o "c5" -> líneas cuyo comportamiento ya se conoce
    arbol: {},            // mejoras investigadas
    lineasMovidas: [],    // líneas que se desplazaron en el último giro
    registro: [`El Claro despierta. Nadie sabe dónde está la salida: las marcas (K) del laberinto la señalan. Hacen falta ${gen.marcasNecesarias}. Y para cruzarla, una llave que se forja en la ciudad.`],
    fin: null,
  };
  const r = revelar(s);
  return { ...r, conocidasPrev: contarConocidas(r) };
}

const contarConocidas = (s) => s.conocido.join("").split("").filter((ch) => ch !== "?").length;

// ---------- el laberinto responde ----------
// Tres reacciones, siempre las mismas, que el jugador puede aprender:
//   1. Si en todo un giro nadie salió, el laberinto se cierra: levanta un muro pegado a la ciudad.
//   2. Si en un giro se exploró mucho, se abre: cae un muro en algún lugar, pero el próximo giro llega antes.
//   3. Si alguien muere dentro, el laberinto se lo queda: su celda se vuelve muro.
export const UMBRAL_EXPLORADO = (n) => n > 15 ? 30 : 20;

function ocupada(s, x, y) { return s.corredores.some((c) => (c.estado === "fuera" || c.estado === "caido") && c.x === x && c.y === y); }

function cerrarCerca(s) {
  const cand = [];
  for (let y = CX - 2; y <= CX + 2; y++) for (let x = CX - 2; x <= CX + 2; x++)
    if (Math.max(Math.abs(x - CX), Math.abs(y - CX)) === 2 && s.mapa[y][x] === "." && !ocupada(s, x, y)) cand.push({ x, y });
  if (!cand.length) return null;
  const antes = distancias(s.mapa, { x: CX, y: CX }).size;
  const inicio = hash(s.semilla, s.giro, 11) % cand.length;
  for (let i = 0; i < cand.length; i++) {
    const p = cand[(inicio + i) % cand.length];
    const m = ponerCelda(s.mapa, p.x, p.y, "#");
    if (distancias(m, { x: CX, y: CX }).size >= antes - 1) return { mapa: m, p };
  }
  return null;
}

function abrirLejos(s) {
  const cand = [];
  const libre = (x, y) => enTablero(x, y) && s.mapa[y][x] !== "#";
  for (let y = 1; y < ALTO - 1; y++) for (let x = 1; x < ANCHO - 1; x++) {
    if (s.mapa[y][x] !== "#" || Math.max(Math.abs(x - CX), Math.abs(y - CX)) < 3) continue;
    if ((libre(x - 1, y) && libre(x + 1, y)) || (libre(x, y - 1) && libre(x, y + 1))) cand.push({ x, y });
  }
  if (!cand.length) return null;
  const p = cand[hash(s.semilla, s.giro, 12) % cand.length];
  return { mapa: ponerCelda(s.mapa, p.x, p.y, "."), p };
}

function marcarConocido(s, p, ch) {
  const fila = s.conocido[p.y].split(""); fila[p.x] = ch;
  const conocido = s.conocido.slice(); conocido[p.y] = fila.join("");
  return { ...s, conocido };
}

// Cada dos giros el laberinto deja escombros nuevos: 2 en el tablero chico, 3 en el grande.
// Nunca hay más escombros que al empezar, ni brotan pegados a la ciudad ni bajo un corredor.
export const escombrosMaximos = (n) => n > 15 ? 16 : 10;
function brotar(s) {
  if (s.giro % CADA_CUANTOS_GIROS_BROTA !== 0) return s;
  const n = s.mapa.length;
  let hay = s.mapa.join("").split("").filter((ch) => ch === "M").length;
  const cand = [];
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++)
    if (s.mapa[y][x] === "." && Math.abs(x - CX) + Math.abs(y - CX) >= 3 && !ocupada(s, x, y)) cand.push({ x, y });
  let mapa = s.mapa, nuevos = 0;
  const quiere = n > 15 ? 3 : 2;
  for (let i = 0; i < quiere && hay < escombrosMaximos(n) && cand.length; i++) {
    const k = hash(s.semilla, s.giro, 31 + i) % cand.length;
    const p = cand.splice(k, 1)[0];
    mapa = ponerCelda(mapa, p.x, p.y, "M"); hay++; nuevos++;
  }
  if (!nuevos) return s;
  return log({ ...s, mapa }, `Con el giro, el laberinto deja ${nuevos} ${nuevos === 1 ? "montón de escombros nuevo" : "montones de escombros nuevos"} en alguna parte.`);
}

// En cada giro, si hay una cama libre y comida, llega alguien del laberinto y se queda.
function llegar(s) {
  const vivos = s.corredores.filter(activo).length;
  if (vivos >= capacidad(s) || s.comida < comidaParaLlegar(s) || s.sinFuego) return s;
  const id = s.corredores.length;
  if (id >= NOMBRES.length) return s;
  const nino = hash(s.semilla, id, 7) % 3 === 0;   // uno de cada tres llega siendo niño
  const nuevo = { ...crearCorredor(id, crearRng(s.semilla * 13 + id), s.corredores), edad: nino ? "nino" : "adulto" };
  const come = consumo({ ...s, corredores: [...s.corredores, nuevo] });
  return log({ ...s, corredores: [...s.corredores, nuevo], aviso: { turno: s.turno, texto: nino ? `Llega ${nuevo.nombre}, que todavía es un niño` : `Llega ${nuevo.nombre} desde el laberinto` } },
    nino ? `Con el giro llega ${nuevo.nombre} desde el laberinto. Es un niño todavía: no sale, y en ${GIROS_NINO} giros será corredor. Ahora el pueblo come ${come} por periodo.`
      : `Con el giro llega ${nuevo.nombre} desde el laberinto y se queda en el pueblo. ${nuevo.historia.join(" ")} Ahora el pueblo come ${come} por periodo.`);
}

// Con cada giro pasa un año para todos.
function envejecer(s) {
  const notas = [];
  let conocimiento = s.conocimiento + 1, aviso = s.aviso;   // cada año vivido en el claro enseña algo: +1 de conocimiento por giro
  const corredores = s.corredores.map((c) => {
    if (!activo(c)) return c;
    const anios = (c.anios || 0) + 1, edad = edadDe(c);
    if (edad === "nino" && anios >= GIROS_NINO) {
      notas.push(`${c.nombre} ya tiene edad de salir al laberinto. ${c.historia[0]}`);
      aviso = { turno: s.turno, texto: `${c.nombre} creció: ya es corredor` };
      return { ...c, edad: "adulto", anios: 0 };
    }
    if (edad === "adulto" && anios >= GIROS_ADULTO && c.estado === "ciudad") {   // si está fuera, se retira cuando vuelva y gire
      conocimiento += 1 + (tiene(s, "relatos") ? 1 : 0);
      notas.push(`${c.nombre} ya no tiene piernas para el laberinto. Se queda en el pueblo: cuida la huerta, ayuda a despejar y cuenta lo que aprendió (+1 de conocimiento).`);
      aviso = { turno: s.turno, texto: `${c.nombre} envejeció: ya no sale` };
      return { ...c, edad: "anciano", anios: 0, oficio: "huerta" };
    }
    return { ...c, anios };
  });
  s = { ...s, corredores, conocimiento, aviso };
  for (const n of notas) s = log(s, n);
  return s;
}

function reaccionar(s, salidas) {
  const conocidas = contarConocidas(s);
  const nuevas = conocidas - s.conocidasPrev;
  let humor = "quieto", ciclo = cicloDe(s);
  if (salidas === 0 && cuantos(s, "muralla") > 0) {
    s = log(s, "El laberinto empuja contra el pueblo, pero la muralla resiste.");
  } else if (salidas === 0) {
    const r = cerrarCerca(s);
    if (r) {
      humor = "cierra";
      const texto = `El laberinto se cierra sobre la ciudad: un muro nuevo en ${coord(r.p)}. Pasa cuando en todo un giro no sale nadie.`;
      s = log(marcarConocido({ ...s, mapa: r.mapa, aviso: { turno: s.turno, texto: `Se cierra: muro en ${coord(r.p)}` } }, r.p, "#"), texto);
    }
  } else if (nuevas >= UMBRAL_EXPLORADO(ANCHO)) {
    const r = abrirLejos(s);
    if (r) {
      humor = "abre"; ciclo = CICLO_RAPIDO;
      const texto = `El laberinto se abre: cae un muro en ${coord(r.p)}. Pero se inquieta: el próximo giro llega en ${CICLO_RAPIDO} s. Pasa cuando en un giro se explora mucho.`;
      s = log(marcarConocido({ ...s, mapa: r.mapa, aviso: { turno: s.turno, texto: `Se abre en ${coord(r.p)} · próximo giro en ${CICLO_RAPIDO} s` } }, r.p, "."), texto);
    }
  }
  return { ...s, humor, conocidasPrev: conocidas, proximoGiro: s.turno + ciclo };
}

// ---------- niebla ----------
// Lo que el jugador sabe del laberinto. '?' es desconocido. La salida solo aparece cuando se leyeron las marcas.
export function revelar(s) {
  fijarTamano(s.mapa.length);
  const conocido = s.conocido.map((f) => f.split(""));
  const vistoEn = s.vistoEn.map((f) => f.slice());
  const ver = (cx, cy, r) => {
    for (let y = cy - r; y <= cy + r; y++) for (let x = cx - r; x <= cx + r; x++) {
      if (!enTablero(x, y)) continue;
      let ch = s.mapa[y][x];
      if (ch === "S" && !s.salidaConocida) ch = ".";
      conocido[y][x] = ch; vistoEn[y][x] = s.giro;
    }
  };
  ver(CX, CX, 1 + VISION_CIUDAD + cuantos(s, "atalaya") + (tiene(s, "faroles") ? 1 : 0));
  for (const c of s.corredores) if (c.estado === "fuera") ver(c.x, c.y, ojoDe(s, c));
  return { ...s, conocido: conocido.map((f) => f.join("")), vistoEn };
}

export function visibleAhora(s) {
  fijarTamano(s.mapa.length);
  const v = new Set();
  const marcar = (cx, cy, r) => { for (let y = cy - r; y <= cy + r; y++) for (let x = cx - r; x <= cx + r; x++) if (enTablero(x, y)) v.add(y * ANCHO + x); };
  marcar(CX, CX, 1 + VISION_CIUDAD + cuantos(s, "atalaya") + (tiene(s, "faroles") ? 1 : 0));
  for (const c of s.corredores) if (c.estado === "fuera") marcar(c.x, c.y, ojoDe(s, c));
  return v;
}

// Mapa para planificar rutas: lo desconocido se supone transitable.
// Para rutas que no terminan en la ciudad: la ciudad no se cruza, porque entrar termina el viaje.
export const sinCiudad = (plan) => plan.map((f) => f.replace(/C/g, "X"));
// Raciones que vuelven a la despensa al regresar. Con Despensa se descuenta la que salió gratis.
// Una ración empezada cuenta como gastada.
export const racionesDevueltas = (s, raciones, reloj = 0) => Math.max(0, raciones - (reloj > 0 ? 1 : 0) - (tiene(s, "despensa") ? 1 : 0));
// Ruleta de la despensa: al volver con raciones enteras de sobra, se apuesta cuántas regresan.
// Una de cada cuatro veces vuelven todas, dos de cada cuatro la mitad (redondeando hacia arriba), una de cada cuatro ninguna.
export const RULETA = ["nada", "mitad", "mitad", "todo"];
export function girarRuleta(s, c, raciones, reloj = 0) {
  const sobran = racionesDevueltas(s, raciones, reloj);
  if (sobran <= 0) return null;
  const resultado = RULETA[hash(s.semilla, s.turno, c.id, 77) % RULETA.length];
  const dev = resultado === "todo" ? sobran : resultado === "mitad" ? Math.ceil(sobran / 2) : 0;
  const texto = resultado === "todo" ? `vuelven las ${sobran}` : resultado === "mitad" ? `vuelve la mitad, ${dev} de ${sobran}` : `no vuelve ninguna de las ${sobran}`;
  return { sobran, dev, resultado, texto: `Ruleta de la despensa para ${c.nombre}: ${texto}.`, corto: `Ruleta de ${c.nombre}: ${resultado === "todo" ? "todo" : resultado === "mitad" ? "la mitad" : "nada"} (+${dev} comida)` };
}
export function mapaPlan(s) { fijarTamano(s.mapa.length); return s.conocido.map((f) => f.replace(/\?/g, ".")); }

// Para pruebas y depuración: destapa todo el mapa.
export function revelarTodo(s) {
  return { ...s, salidaConocida: true, conocido: s.mapa.slice(), vistoEn: s.vistoEn.map((f) => f.map(() => s.giro)) };
}

const log = (s, texto) => ({ ...s, registro: [...s.registro, texto] });

export function velocidad(s) { return s.taller ? 2 : 1; }
// ---------- árbol de conocimiento ----------
// Una red de nodos que nace del Claro, al estilo de los árboles pasivos de los juegos de rol: solo se puede tomar
// un nodo pegado a uno que ya se tiene. Chicos (1 de conocimiento), notables (2) y tres piedras clave (3) que dan
// algo fuerte y cobran algo a cambio. Tres ramas, y tres nodos que las unen. x, y: lugar en un lienzo de 300 por 300.
export const RAIZ = "claro";
export const ARBOL = [
  { id: "cuerdas", rama: "Corredores", tipo: "chico", nombre: "Cuerdas", costo: 1, x: 112, y: 172, vecinos: ["claro", "mochilas", "ojo"], texto: "Un corredor caído aguanta 15 segundos más." },
  { id: "mochilas", rama: "Corredores", tipo: "notable", nombre: "Mochilas", costo: 2, x: 98, y: 214, vecinos: ["cuerdas", "paso", "andamios"], texto: "Todos cargan 1 material más. Quien llegue a carga 4 puede con los escombros pesados." },
  { id: "paso", rama: "Corredores", tipo: "notable", nombre: "Paso firme", costo: 2, x: 65, y: 232, vecinos: ["mochilas", "natos"], texto: "Todos caminan 1 celda más por segundo." },
  { id: "ojo", rama: "Corredores", tipo: "notable", nombre: "Ojo entrenado", costo: 2, x: 69, y: 163, vecinos: ["cuerdas", "morrales", "relatos"], texto: "Todos tienen al menos vista 2: destapan más laberinto y leen las marcas borrosas." },
  { id: "morrales", rama: "Corredores", tipo: "chico", nombre: "Morrales baratos", costo: 1, x: 37, y: 183, vecinos: ["ojo", "natos"], texto: "Equipar a un corredor cuesta 2 materiales en vez de 3." },
  { id: "natos", rama: "Corredores", tipo: "clave", nombre: "Exploradores natos", costo: 3, x: 24, y: 223, vecinos: ["paso", "morrales"], texto: "Todos ven 1 celda más lejos. Pero cada expedición cuesta 1 de comida más." },
  { id: "faroles", rama: "Cartografía", tipo: "chico", nombre: "Faroles", costo: 1, x: 150, y: 106, vecinos: ["claro", "registro", "tiza"], texto: "Desde el pueblo se ve un anillo más de laberinto." },
  { id: "registro", rama: "Cartografía", tipo: "notable", nombre: "Registro de giros", costo: 2, x: 121, y: 73, vecinos: ["faroles", "corrientes", "relatos"], texto: "Tras cada giro, flechas en el borde del tablero muestran qué filas y columnas se movieron y hacia dónde." },
  { id: "corrientes", rama: "Cartografía", tipo: "notable", nombre: "Lectura de corrientes", costo: 2, x: 121, y: 36, vecinos: ["registro", "presagio", "calma"], texto: "Las flechas quedan fijas y dicen la regla de cada línea: si va siempre igual, si va y vuelve, o si solo se mueve a veces." },
  { id: "tiza", rama: "Cartografía", tipo: "chico", nombre: "Tiza", costo: 1, x: 179, y: 73, vecinos: ["faroles", "presagio", "acogida"], texto: "Cada marca leída da 1 de conocimiento más." },
  { id: "presagio", rama: "Cartografía", tipo: "notable", nombre: "Presagio", costo: 2, x: 179, y: 36, vecinos: ["tiza", "corrientes", "calma"], texto: "Diez segundos antes del giro, se marcan las celdas conocidas que van a cambiar." },
  { id: "calma", rama: "Cartografía", tipo: "clave", nombre: "Calma del laberinto", costo: 3, x: 150, y: 4, vecinos: ["corrientes", "presagio"], texto: "El laberinto gira cada 75 segundos en vez de 60. Pero todo lo que llega con el giro tarda más: gente nueva, años, conocimiento." },
  { id: "hachas", rama: "Pueblo", tipo: "chico", nombre: "Hachas", costo: 1, x: 188, y: 172, vecinos: ["claro", "despensa", "curanderos"], texto: "Talar un solar da 1 material más." },
  { id: "despensa", rama: "Pueblo", tipo: "notable", nombre: "Despensa", costo: 2, x: 231, y: 163, vecinos: ["hachas", "semillas", "acogida"], texto: "Cada expedición cuesta 1 de comida menos (mínimo 1)." },
  { id: "semillas", rama: "Pueblo", tipo: "chico", nombre: "Semillas", costo: 1, x: 263, y: 183, vecinos: ["despensa", "canteros"], texto: "Con al menos un huerto, +1 de comida por periodo." },
  { id: "curanderos", rama: "Pueblo", tipo: "notable", nombre: "Curanderos", costo: 2, x: 202, y: 214, vecinos: ["hachas", "vigias", "andamios"], texto: "Los heridos se recuperan en la mitad de tiempo." },
  { id: "vigias", rama: "Pueblo", tipo: "notable", nombre: "Vigías", costo: 2, x: 235, y: 232, vecinos: ["curanderos", "canteros"], texto: "Un corredor caído aguanta 30 segundos más." },
  { id: "canteros", rama: "Pueblo", tipo: "clave", nombre: "Canteros", costo: 3, x: 276, y: 223, vecinos: ["semillas", "vigias"], texto: "Todos los edificios cuestan 1 material menos (mínimo 1). Pero la forja de la llave cuesta 2 más." },
  { id: "relatos", rama: "Corredores", tipo: "chico", nombre: "Relatos", costo: 1, x: 67, y: 102, vecinos: ["ojo", "registro"], texto: "Un corredor que se retira deja 1 de conocimiento más." },
  { id: "acogida", rama: "Cartografía", tipo: "chico", nombre: "Acogida", costo: 1, x: 233, y: 102, vecinos: ["tiza", "despensa"], texto: "Llega gente nueva con solo 1 de comida en la despensa, en vez de 3." },
  { id: "andamios", rama: "Pueblo", tipo: "chico", nombre: "Andamios", costo: 1, x: 150, y: 246, vecinos: ["curanderos", "mochilas"], texto: "Cada obra con alguien trabajando avanza como si tuviera una persona más." },
];
export const ARISTAS = [["claro", "cuerdas"], ["cuerdas", "mochilas"], ["cuerdas", "ojo"], ["mochilas", "paso"], ["ojo", "morrales"], ["paso", "natos"], ["morrales", "natos"], ["claro", "faroles"], ["faroles", "registro"], ["faroles", "tiza"], ["registro", "corrientes"], ["tiza", "presagio"], ["corrientes", "presagio"], ["corrientes", "calma"], ["presagio", "calma"], ["claro", "hachas"], ["hachas", "despensa"], ["hachas", "curanderos"], ["despensa", "semillas"], ["curanderos", "vigias"], ["semillas", "canteros"], ["vigias", "canteros"], ["ojo", "relatos"], ["relatos", "registro"], ["tiza", "acogida"], ["acogida", "despensa"], ["curanderos", "andamios"], ["andamios", "mochilas"]];
export const tiene = (s, id) => !!(s.arbol && s.arbol[id]);
// Se alcanza un nodo si toca al Claro o a un nodo ya tomado.
export function alcanzable(s, id) { const n = ARBOL.find((x) => x.id === id); return !!n && n.vecinos.some((v) => v === RAIZ || tiene(s, v)); }
export function puedeInvestigar(s, id) {
  const n = ARBOL.find((x) => x.id === id);
  if (!n || s.fin || tiene(s, id)) return false;
  if (!alcanzable(s, id)) return false;
  return s.conocimiento >= n.costo;
}
export function investigar(s, id) {
  if (!puedeInvestigar(s, id)) return s;
  const n = ARBOL.find((x) => x.id === id);
  s = { ...s, conocimiento: s.conocimiento - n.costo, arbol: { ...s.arbol, [id]: true } };
  if (id === "corrientes") {
    const lineasConocidas = { ...s.lineasConocidas };
    for (const l of s.patron.lineas) lineasConocidas[claveLinea(l.tipo, l.indice)] = { tipo: l.tipo, indice: l.indice, ...comportamientoLinea(s.patron, l.tipo, l.indice) };
    s = { ...s, lineasConocidas };
  }
  return revelar(log(s, `${n.tipo === "clave" ? "Piedra clave" : "Se aprende"}: ${n.nombre}. ${n.texto}`));
}
export const fuerzaDe = (s, c) => (c.fuerza || CAPACIDAD) + (tiene(s, "mochilas") ? 1 : 0);
export const ojoDe = (s, c) => Math.max(c.ojo || VISION, tiene(s, "ojo") ? 2 : 1) + (tiene(s, "natos") ? 1 : 0);
export const ticksCaido = (s) => TICKS_CAIDO + (tiene(s, "vigias") ? 30 : 0) + (tiene(s, "cuerdas") ? 15 : 0);
export const ticksHerido = (s) => Math.round((s.enfermeria ? TICKS_HERIDO_ENFERMERIA : TICKS_HERIDO) / (tiene(s, "curanderos") ? 2 : 1));
export const costoEnvio = (s, raciones) => (tiene(s, "despensa") ? Math.max(1, raciones - 1) : raciones) + (tiene(s, "natos") ? 1 : 0);
export const costoEquipo = (s) => tiene(s, "morrales") ? 2 : COSTO_EQUIPO;
export const comidaParaLlegar = (s) => tiene(s, "acogida") ? 1 : COMIDA_PARA_LLEGAR;
export const cicloDe = (s) => tiene(s, "calma") ? 75 : CICLO;
const precio = (s, base) => tiene(s, "canteros") ? Math.max(1, base - 1) : base;
// Celdas conocidas que cambiarán en el próximo giro (para el Presagio).
export function presagio(s) {
  fijarTamano(s.mapa.length);
  const sig = desplazarMapa(s.mapa, s.patron, s.giro + 1);
  const out = [];
  for (let y = 0; y < ALTO; y++) for (let x = 0; x < ANCHO; x++) if (s.conocido[y][x] !== "?" && sig[y][x] !== s.mapa[y][x]) out.push({ x, y });
  return out;
}

export function velocidadDe(s, c) { return (c && c.velocidad ? c.velocidad : 1) + (s.taller ? 1 : 0) + (tiene(s, "paso") ? 1 : 0); }
export const activo = (c) => c.estado === "ciudad" || c.estado === "fuera" || c.estado === "herido" || c.estado === "caido" || c.estado === "llevado";
export const ancianosEnCasa = (s) => s.corredores.filter((c) => c.estado === "ciudad" && edadDe(c) === "anciano").length;
export function produccion(s) { return 3 + 2 * s.huertos + huertosCuidados(s) + listos(s).filter((e) => e.tipo === "huerto" && e.nivel === 2).length + (s.sinOficios ? ancianosEnCasa(s) : hortelanos(s)) + (tiene(s, "semillas") && s.huertos > 0 ? 1 : 0); }
export const CONSUMO = 2;

// ---------- acciones del jugador (durante el turno) ----------
// ---------- el pueblo ----------
// El claro mide 3 x 3 celdas (18 x 18 m). Por dentro es una cuadrícula de 6 x 6 solares de 3 m.
// Los cuatro del centro son la plaza, donde se reúnen los corredores; en los otros 32 se edifica.
export const SOLARES = 6;
export const esPlaza = (lx, ly) => lx >= 2 && lx <= 3 && ly >= 2 && ly <= 3;
// Al empezar el claro es bosque: solo la plaza y cuatro solares junto a ella están despejados.
const DESPEJADOS = ["2,1", "4,2", "3,4", "1,3"];
export const claveSolar = (lx, ly) => lx + "," + ly;
const PIEDRAS = ["0,0", "5,0", "0,5", "5,5", "3,0", "2,5"];   // solares con piedras en vez de árboles
export function bosqueInicial() {
  const b = {};
  for (let y = 0; y < SOLARES; y++) for (let x = 0; x < SOLARES; x++) if (!esPlaza(x, y) && !DESPEJADOS.includes(claveSolar(x, y))) b[claveSolar(x, y)] = PIEDRAS.includes(claveSolar(x, y)) ? "piedra" : true;
  return b;
}
export const hayPiedras = (s, lx, ly) => !!(s.bosque && s.bosque[claveSolar(lx, ly)] === "piedra");
export const hayArboles = (s, lx, ly) => !!(s.bosque && s.bosque[claveSolar(lx, ly)]);
export const TRABAJO_TALA = 18;    // árboles: 18 s con una persona en el pueblo, 9 con dos o más. Dan 1 material
export const TRABAJO_PIEDRA = 30;  // piedras: 30 s con una, 15 con dos o más. Dan 3 materiales
export const MATERIALES_TALA = 1, MATERIALES_PIEDRA = 3;
// Árboles plantados: "brote" recién plantado, "joven" un giro después, y al segundo giro ya es un árbol (true).
export const esBrote = (s, lx, ly) => { const v = s.bosque && s.bosque[claveSolar(lx, ly)]; return v === "brote" || v === "joven"; };
export const TRABAJO_BROTE = 6;    // arrancar lo plantado es rápido y no da nada
export const trabajoDe = (s, lx, ly) => hayPiedras(s, lx, ly) ? TRABAJO_PIEDRA : esBrote(s, lx, ly) ? TRABAJO_BROTE : TRABAJO_TALA;
export const arbolesCrecidos = (s) => Object.values(s.bosque || {}).filter((v) => v === true).length;
// Plantar: hace falta un vivero. Se elige un solar vacío y en dos giros hay árboles para talar otra vez.
export function puedePlantar(s, lx, ly) {
  if (s.fin || cuantos(s, "vivero") === 0) return false;
  if (lx < 0 || ly < 0 || lx >= SOLARES || ly >= SOLARES || esPlaza(lx, ly) || edificioEn(s, lx, ly)) return false;
  return !(s.bosque && s.bosque[claveSolar(lx, ly)]);
}
export function plantar(s, lx, ly) {
  if (!puedePlantar(s, lx, ly)) return s;
  return log({ ...s, bosque: { ...s.bosque, [claveSolar(lx, ly)]: "brote" } }, `Plantan árboles en un solar. En ${GIROS_ARBOL} giros se pueden talar.`);
}
export const GIROS_ARBOL = 2;
// En cada giro lo plantado crece. Y la hoguera: mientras quede un árbol crecido en el claro se alimenta de ramas;
// sin árboles quema 1 material por giro, y sin materiales la noche pasa a oscuras.
function bosqueYFuego(s) {
  const bosque = {};
  let crecieron = 0;
  for (const [k, v] of Object.entries(s.bosque || {})) { bosque[k] = v === "brote" ? "joven" : v === "joven" ? true : v; if (v === "joven") crecieron++; }
  s = { ...s, bosque };
  if (crecieron) s = log(s, `${crecieron === 1 ? "Un solar plantado ya tiene" : `${crecieron} solares plantados ya tienen`} árboles para talar.`);
  if (s.sinEtapas || arbolesCrecidos(s) > 0) return { ...s, sinFuego: false };
  if (s.materiales > 0) return log({ ...s, materiales: s.materiales - 1, sinFuego: false }, "No queda ni un árbol crecido en el claro: la hoguera quema 1 material para pasar la noche. Un vivero permite plantar.");
  s = log({ ...s, sinFuego: true, aviso: { turno: s.turno, texto: "Noche sin fuego: no hay leña" } },
    "No hay árboles ni materiales: la hoguera se apaga y la noche pasa a oscuras. Nadie se acerca a un pueblo sin luz, y el miedo crece.");
  return ajustarBalance(s, -2);
}
// trabajan los adultos y los ancianos que están en casa; los niños no
export const enElPueblo = (s) => s.corredores.filter((c) => c.estado === "ciudad" && edadDe(c) !== "nino").length;
export function puedeTalar(s, lx, ly) { return !s.fin && !s.tala && hayArboles(s, lx, ly); }
export function talar(s, lx, ly) {
  if (!puedeTalar(s, lx, ly)) return s;
  return log({ ...s, tala: { x: lx, y: ly, hecho: 0 } }, hayPiedras(s, lx, ly) ? "Se marca un solar para sacarle las piedras. Lo trabajan los leñadores que estén en el pueblo." : "Se marca un solar para talar. Lo trabajan los leñadores que estén en el pueblo.");
}
// Las etapas del pueblo: crece con lo que se construye, y cada etapa permite edificios nuevos.
export const ETAPAS = [{ nombre: "Campamento", desde: 0 }, { nombre: "Aldea", desde: 3 }, { nombre: "Pueblo", desde: 6 }];
// Un edificio en obra (levantándose o desmontándose) no cuenta ni funciona.
export const listos = (s) => (s.pueblo || []).filter((e) => !e.obra);
export const etapa = (s) => { const n = listos(s).length; return n >= ETAPAS[2].desde ? 3 : n >= ETAPAS[1].desde ? 2 : 1; };
export const COMIDA_PARA_LLEGAR = 3;   // con menos comida que esto, nadie se queda
export const EDIFICIOS = {
  casa: { nombre: "Casa", letra: "C", costo: (s) => precio(s, 2), max: 5, etapa: 1, balance: 0, texto: "Una cama más. Con cama libre y comida, en el próximo giro llega alguien del laberinto." },
  huerto: { nombre: "Huerto", letra: "H", costo: (s) => precio(s, COSTO_HUERTO), etapa: 1, max: 6, balance: -1, texto: "+2 de comida por periodo, y +1 más si tiene una casa al lado." },
  taller: { nombre: "Taller", letra: "T", costo: (s) => precio(s, COSTO_TALLER), etapa: 2, max: 1, balance: 0, texto: "Los corredores caminan una celda más por segundo." },
  enfermeria: { nombre: "Enfermería", letra: "E", costo: (s) => precio(s, COSTO_ENFERMERIA), etapa: 2, max: 1, balance: -1, texto: "Los heridos se recuperan en la mitad de tiempo." },
  atalaya: { nombre: "Atalaya", letra: "A", costo: (s) => precio(s, 3), etapa: 2, max: 2, balance: 1, texto: "Desde el pueblo se ve un anillo más de laberinto." },
  muralla: { nombre: "Muralla", letra: "M", costo: (s) => precio(s, 4), etapa: 3, max: 1, balance: -2, texto: "El laberinto ya no puede cerrarse sobre el pueblo." },
  vivero: { nombre: "Vivero", letra: "V", costo: (s) => precio(s, 3), etapa: 1, max: 1, balance: 0, texto: "Permite plantar árboles en los solares vacíos que elijas. Sin árboles, la hoguera quema materiales." },
  forja: { nombre: "Forja", letra: "L", costo: (s) => costoLlave(s) + (tiene(s, "canteros") ? 2 : 0), etapa: 2, max: 1, balance: 2, texto: "Forja la llave de la salida." },
};
export const cuantos = (s, tipo) => listos(s).filter((e) => e.tipo === tipo).length;
const cuantosConObras = (s, tipo) => (s.pueblo || []).filter((e) => e.tipo === tipo && !(e.obra && e.obra.tipo === "desmontar")).length;
export const edificioEn = (s, lx, ly) => (s.pueblo || []).find((e) => e.x === lx && e.y === ly) || null;
export const capacidad = (s) => Math.min(CORREDORES_MAX, 3 + cuantos(s, "casa") + listos(s).filter((e) => e.tipo === "casa" && e.nivel === 2).length);
// Cada persona de más come: los tres primeros entran en el consumo base.
export const consumo = (s) => CONSUMO + Math.max(0, s.corredores.filter(activo).length - 3);
// Huertos que tienen una casa pegada (arriba, abajo o a los lados): alguien los cuida.
export function huertosCuidados(s) {
  const p = listos(s);
  return p.filter((e) => e.tipo === "huerto" && p.some((c) => c.tipo === "casa" && Math.abs(c.x - e.x) + Math.abs(c.y - e.y) === 1)).length;
}
export function puedeEdificar(s, tipo, lx, ly) {
  const d = EDIFICIOS[tipo];
  if (!d || s.fin) return false;
  if (lx < 0 || ly < 0 || lx >= SOLARES || ly >= SOLARES || esPlaza(lx, ly) || edificioEn(s, lx, ly)) return false;
  if (hayArboles(s, lx, ly)) return false;                       // primero hay que talar
  if (s.tala && s.tala.x === lx && s.tala.y === ly) return false;
  if (!s.sinEtapas && d.etapa > etapa(s)) return false;          // sinEtapas: interruptor para pruebas y modo libre
  if (cuantosConObras(s, tipo) >= d.max) return false;
  return s.materiales >= d.costo(s);
}
// Levantar y desmontar llevan trabajo de la gente que está en el pueblo, igual que despejar.
export const TRABAJO_OBRA = 12;    // valor de referencia; cada edificio tiene el suyo en TRABAJO_EDIFICIO
// Segundos de trabajo de una persona para levantar cada edificio. Con dos en la obra, la mitad. Desmontar lleva la mitad.
export const TRABAJO_EDIFICIO = { casa: 16, huerto: 12, vivero: 12, atalaya: 20, taller: 24, enfermeria: 24, muralla: 32, forja: 32 };
export const trabajoObra = (e) => Math.ceil((TRABAJO_EDIFICIO[e.tipo] || TRABAJO_OBRA) * (e.obra && e.obra.tipo === "desmontar" ? 0.5 : 1));
export const avanceObra = (e) => e.obra ? Math.min(1, e.obra.hecho / trabajoObra(e)) : 1;
// Quién está trabajando ahora y dónde: hasta dos personas del pueblo. Primero la obra; si hay dos manos y también
// se despeja un solar, una va a cada cosa. Lo usa la pantalla para mostrar a la gente en su tarea.
// ---------- oficios ----------
// El jugador reparte a la gente. Cada uno trabaja en lo suyo mientras está en el pueblo; si sale al laberinto,
// al volver retoma su oficio. Los niños no tienen oficio.
export const OFICIOS = {
  libre: { nombre: "Libre", quien: "sin oficio", texto: "Espera en la plaza, listo para salir al laberinto." },
  obra: { nombre: "Constructor", quien: "constructor", texto: "Levanta y desmonta edificios. Hasta tres en la misma obra." },
  lena: { nombre: "Leñador", quien: "leñador", texto: "Tala árboles y saca piedras del solar que elijas. Hasta tres a la vez." },
  huerta: { nombre: "Hortelano", quien: "hortelano", texto: "+1 de comida por periodo. Hace falta un huerto por cada hortelano; los ancianos no lo necesitan." },
};
export const MANOS_MAX = 3;
export const oficioDe = (c) => edadDe(c) === "nino" ? null : (c.oficio || "libre");
export const conOficio = (s, o) => s.corredores.filter((c) => c.estado === "ciudad" && oficioDe(c) === o);
export function puedeAsignar(s, id, oficio) { const c = s.corredores[id]; return !!c && !s.fin && !!OFICIOS[oficio] && activo(c) && edadDe(c) !== "nino" && oficioDe(c) !== oficio; }
export function asignar(s, id, oficio) {
  if (!puedeAsignar(s, id, oficio)) return s;
  const c = s.corredores[id];
  return log({ ...s, corredores: s.corredores.map((k) => k.id === id ? { ...k, oficio } : k) }, oficio === "libre" ? `${c.nombre} deja su oficio y queda libre.` : `${c.nombre} ahora es ${OFICIOS[oficio].quien}.`);
}
// Hortelanos que rinden: los adultos necesitan un huerto cada uno; los ancianos cuidan su propia huerta.
export function hortelanos(s) {
  const h = conOficio(s, "huerta");
  return Math.min(h.filter((c) => edadDe(c) !== "anciano").length, s.huertos || 0) + h.filter((c) => edadDe(c) === "anciano").length;
}
// Quién está trabajando ahora y dónde. Lo usan las reglas (cuántas manos hay en cada tarea) y la pantalla.
export function obreros(s) {
  const obra = enObra(s)[0];
  if (s.sinOficios) {   // modo de antes, para pruebas: hasta dos del pueblo trabajan solos, primero la obra
    const gente = s.corredores.filter((c) => c.estado === "ciudad" && edadDe(c) !== "nino").slice(0, 2);
    return gente.map((c, i) => {
      if (obra && !(s.tala && gente.length === 2 && i === 1)) return { id: c.id, x: obra.x, y: obra.y, que: obra.obra.tipo };
      if (s.tala) return { id: c.id, x: s.tala.x, y: s.tala.y, que: "despejar" };
      return null;
    }).filter(Boolean);
  }
  const out = [];
  if (obra) for (const c of conOficio(s, "obra").slice(0, MANOS_MAX)) out.push({ id: c.id, x: obra.x, y: obra.y, que: obra.obra.tipo });
  if (s.tala) for (const c of conOficio(s, "lena").slice(0, MANOS_MAX)) out.push({ id: c.id, x: s.tala.x, y: s.tala.y, que: "despejar" });
  const huertos = listos(s).filter((e) => e.tipo === "huerto");
  conOficio(s, "huerta").filter((c) => edadDe(c) !== "anciano").slice(0, huertos.length).forEach((c, i) => out.push({ id: c.id, x: huertos[i].x, y: huertos[i].y, que: "huerta" }));
  return out;
}
export const enObra = (s) => (s.pueblo || []).filter((e) => e.obra);
// los campos de siempre se mantienen al día: el resto del motor los sigue leyendo
const sincronizar = (s) => ({ ...s, huertos: cuantos(s, "huerto"), taller: cuantos(s, "taller") > 0, enfermeria: cuantos(s, "enfermeria") > 0, llave: cuantos(s, "forja") > 0 });
const articulo = (tipo) => tipo === "enfermeria" || tipo === "muralla" || tipo === "atalaya" || tipo === "casa" || tipo === "forja" ? "una" : "un";
const costoDe = (s, e) => EDIFICIOS[e.tipo].costo(s) + (e.nivel === 2 ? MEJORAS_EDIFICIO[e.tipo].costo : 0);
export function edificar(s, tipo, lx, ly) {
  if (!puedeEdificar(s, tipo, lx, ly)) return s;
  const d = EDIFICIOS[tipo];
  s = { ...s, materiales: s.materiales - d.costo(s), pueblo: [...(s.pueblo || []), { tipo, x: lx, y: ly, obra: { tipo: "levantar", hecho: 0 } }] };
  if (s.sinEtapas) return terminarObra(s, lx, ly);   // modo libre y pruebas: al instante
  return log(s, `Empiezan a levantar ${articulo(tipo)} ${d.nombre.toLowerCase()}. Lo trabajan los constructores que estén en el pueblo.`);
}
export function puedeDesmontar(s, lx, ly) { const e = edificioEn(s, lx, ly); return !!e && !e.obra && !s.fin; }
// Desmontar: el edificio deja de servir en el momento y se va desarmando. Al terminar el solar queda vacío
// y los materiales vuelven. Mover un edificio es desmontarlo y levantarlo en otro solar.
export function desmontar(s, lx, ly) {
  if (!puedeDesmontar(s, lx, ly)) return s;
  const e = edificioEn(s, lx, ly), d = EDIFICIOS[e.tipo];
  s = sincronizar({ ...s, pueblo: s.pueblo.map((k) => k === e ? { ...k, obra: { tipo: "desmontar", hecho: 0 } } : k) });
  s = log(s, `Empiezan a desmontar ${articulo(e.tipo)} ${d.nombre.toLowerCase()}. Deja de servir desde ahora; al terminar vuelven ${costoDe(s, e)} materiales.`);
  if (d.balance) s = ajustarBalance(s, -d.balance);
  return s.sinEtapas ? terminarObra(s, lx, ly) : revelar(s);
}
function terminarObra(s, lx, ly) {
  const e = edificioEn(s, lx, ly), d = EDIFICIOS[e.tipo], tipo = e.tipo;
  if (e.obra.tipo === "desmontar") {
    const vuelve = costoDe(s, e);
    s = sincronizar({ ...s, materiales: s.materiales + vuelve, pueblo: s.pueblo.filter((k) => k !== e) });
    return revelar(log(s, `Terminan de desmontar ${articulo(tipo)} ${d.nombre.toLowerCase()}: el solar queda vacío y vuelven ${vuelve} materiales.`));
  }
  const antesEtapa = etapa(s);
  s = sincronizar({ ...s, pueblo: s.pueblo.map((k) => { if (k !== e) return k; const { obra, ...resto } = k; return resto; }) });
  const extra = tipo === "huerto" ? ` Producción: ${produccion(s)} de comida por periodo.`
    : tipo === "casa" ? ` Caben ${capacidad(s)} corredores.${huertosCuidados(s) ? ` Producción: ${produccion(s)} de comida por periodo.` : ""}`
    : tipo === "forja" ? " Cualquier corredor puede cruzar la salida cuando sepan dónde está." : "";
  s = log({ ...s, aviso: { turno: s.turno, texto: `${d.nombre} lista` } }, `Se levanta ${articulo(tipo)} ${d.nombre.toLowerCase()} en el pueblo. ${d.texto}${extra}`);
  s = d.balance ? ajustarBalance(s, d.balance) : s;
  const e1 = etapa(s);
  if (e1 > antesEtapa) {
    const nuevos = Object.values(EDIFICIOS).filter((x) => x.etapa === e1).map((x) => x.nombre.toLowerCase()).join(", ");
    s = log({ ...s, aviso: { turno: s.turno, texto: `El ${ETAPAS[antesEtapa - 1].nombre.toLowerCase()} ya es ${e1 === 2 ? "una aldea" : "un pueblo"}` } },
      `El ${ETAPAS[antesEtapa - 1].nombre.toLowerCase()} crece: ya es ${e1 === 2 ? "una aldea" : "un pueblo"}. Ahora se puede levantar: ${nuevos}. De noche se encienden más luces.`);
  }
  return revelar(s);
}
// Mejorar un edificio ya levantado, con materiales. Desde que el lugar es aldea.
export const MEJORAS_EDIFICIO = {
  casa: { costo: 3, texto: "Casa grande: una cama más." },
  huerto: { costo: 3, texto: "Huerto con riego: +1 de comida por periodo." },
};
export function puedeMejorar(s, lx, ly) {
  const e = edificioEn(s, lx, ly), m = e && MEJORAS_EDIFICIO[e.tipo];
  return !!m && !s.fin && !e.obra && e.nivel !== 2 && (s.sinEtapas || etapa(s) >= 2) && s.materiales >= m.costo;
}
export function mejorar(s, lx, ly) {
  if (!puedeMejorar(s, lx, ly)) return s;
  const e = edificioEn(s, lx, ly), m = MEJORAS_EDIFICIO[e.tipo];
  s = { ...s, materiales: s.materiales - m.costo, pueblo: s.pueblo.map((k) => k === e ? { ...k, nivel: 2 } : k) };
  return log(s, `Mejoran ${e.tipo === "casa" ? "una casa" : "un huerto"} del pueblo. ${m.texto}`);
}
// Equipar a un corredor, con materiales: una vez cada uno.
export const COSTO_EQUIPO = 3;
export function puedeEquipar(s, id) {
  const c = s.corredores[id];
  return !!c && !s.fin && c.estado === "ciudad" && puedeSalir(c) && !c.equipo && s.materiales >= costoEquipo(s);
}
export function equipar(s, id) {
  if (!puedeEquipar(s, id)) return s;
  const c = s.corredores[id];
  return log({ ...s, materiales: s.materiales - costoEquipo(s), corredores: s.corredores.map((k) => k.id === id ? { ...k, equipo: true, fuerza: (k.fuerza || CAPACIDAD) + 1, ojo: (k.ojo || VISION) + 1 } : k) },
    `${c.nombre} recibe equipo: morral y farol. Carga 1 material más y ve 1 celda más lejos.`);
}
// Forma corta de siempre: construye en el primer solar libre. "llave" es la forja.
export function construir(s, que) {
  const tipo = que === "llave" ? "forja" : que;
  for (let ly = 0; ly < SOLARES; ly++) for (let lx = 0; lx < SOLARES; lx++) if (puedeEdificar(s, tipo, lx, ly)) return edificar(s, tipo, lx, ly);
  return s;
}
// ---------- facciones ----------
export const EVENTOS = {
  impaciencia: { umbral: 5, titulo: "Impaciencia", texto: "Los que quieren salir ya no esperan órdenes." },
  exodo: { umbral: 9, titulo: "Éxodo", texto: "Un grupo decide que la salida no vale la espera y abandona la ciudad." },
  miedo: { umbral: -5, titulo: "Miedo", texto: "Los que quieren quedarse esconden comida por si llega lo peor." },
  encierro: { umbral: -9, titulo: "Encierro", texto: "Los que quieren quedarse cierran las puertas." },
};

export function ajustarBalance(s, delta) {
  const balance = Math.max(-10, Math.min(10, s.balance + delta));
  s = { ...s, balance };
  for (const [id, ev] of Object.entries(EVENTOS)) {
    if (s.eventosDisparados.includes(id)) continue;
    if ((ev.umbral > 0 && balance >= ev.umbral) || (ev.umbral < 0 && balance <= ev.umbral)) s = dispararEvento(s, id);
  }
  return s;
}

function dispararEvento(s, id) {
  const ev = EVENTOS[id];
  s = { ...s, eventosDisparados: [...s.eventosDisparados, id] };
  let detalle = "", afectado = null;
  const enCasa = s.corredores.filter((c) => c.estado === "ciudad" && c.lutoHasta <= s.turno && puedeSalir(c));
  if (id === "impaciencia" && enCasa.length) {
    const c = enCasa[Math.floor(hash(s.semilla, s.turno, 1) % enCasa.length)];
    const plan = mapaPlan(s);
    const lejos = [];
    for (let y = 0; y < ALTO; y++) for (let x = 0; x < ANCHO; x++) if (s.conocido[y][x] === "?" && Math.abs(x - CX) + Math.abs(y - CX) >= 5) lejos.push({ x, y });
    const destino = lejos.length ? lejos[hash(s.semilla, s.turno, 2) % lejos.length] : null;
    const salida = destino && celdaCiudadMasCercana(plan, destino);
    if (salida) {
      const raciones = Math.min(3, s.comida);
      s = { ...s, comida: s.comida - raciones, corredores: s.corredores.map((k) => k.id === c.id ? { ...k, x: salida.x, y: salida.y, raciones: Math.max(1, raciones), reloj: 0, destino, estado: "fuera" } : k) };
      detalle = `${c.nombre} salió por su cuenta hacia ${coord(destino)} con ${Math.max(1, raciones)} raciones. Puedes darle órdenes: tócalo y pulsa Volver, o déjalo explorar.`; afectado = c.id;
    }
  }
  if (id === "impaciencia" && !detalle) detalle = "Esta vez no había nadie en la plaza para irse. Queda en una discusión.";
  if (id === "exodo" && enCasa.length) {
    const c = enCasa[Math.floor(hash(s.semilla, s.turno, 3) % enCasa.length)];
    s = { ...s, corredores: s.corredores.map((k) => k.id === c.id ? { ...k, estado: "ido", destino: null } : k) };
    detalle = `${c.nombre} se fue de la ciudad y no vuelve. Su tarjeta queda marcada como "se fue".`; afectado = c.id;
  }
  if (id === "exodo" && !detalle) detalle = "Esta vez no había corredores en la plaza: se van otros habitantes.";
  if (id === "miedo") { const antes = s.comida; s = { ...s, comida: Math.max(0, s.comida - 3) }; detalle = `La comida baja de ${antes} a ${s.comida}.`; }
  if (id === "encierro") { s = { ...s, encierroHasta: s.turno + TICKS_ENCIERRO }; detalle = `Nadie puede salir durante ${TICKS_ENCIERRO} segundos. Los que ya están fuera siguen.`; }
  const causa = ev.umbral > 0
    ? "Pasó porque la balanza se inclinó mucho hacia salir (la llave, reclutas, rescates, muchas expediciones)."
    : "Pasó porque la balanza se inclinó mucho hacia quedarse (huertos, enfermería, muertes, giros enteros sin que nadie salga).";
  s = { ...s, eventos: [...s.eventos, { id, turno: s.turno, titulo: ev.titulo, texto: ev.texto, detalle, causa, afectado }] };
  return log(s, `${ev.titulo}: ${ev.texto} ${detalle}`);
}

export function reclutar(s) {
  if (s.fin) return s;
  const vivos = s.corredores.filter(activo).length;
  if (vivos >= capacidad(s)) return s;
  if (s.materiales < COSTO_RECLUTA.materiales || s.comida < COSTO_RECLUTA.comida) return s;
  const id = s.corredores.length;
  if (id >= NOMBRES.length) return s;
  const nuevo = crearCorredor(id, crearRng(s.semilla * 13 + id), s.corredores);
  return ajustarBalance(log({ ...s, materiales: s.materiales - COSTO_RECLUTA.materiales, comida: s.comida - COSTO_RECLUTA.comida,
    corredores: [...s.corredores, nuevo] }, `${nuevo.nombre} se une a los corredores. ${nuevo.historia[0]}`), 1);
}

// ---------- líneas del patrón ----------
export const claveLinea = (tipo, indice) => (tipo === "fila" ? "f" : "c") + indice;
export const nombreLinea = (tipo, indice) => tipo === "fila" ? `fila ${indice + 1}` : `columna ${LETRAS[indice]}`;

// Describe lo que hace una línea: { glifo, texto, dir, modo }
export function comportamientoLinea(patron, tipo, indice) {
  const l = lineaDePatron(patron, tipo, indice);
  const h = tipo === "fila";
  if (!l) return { modo: "quieta", dir: 0, glifo: "•", texto: "no se mueve nunca" };
  const lado = (d) => h ? (d > 0 ? "derecha" : "izquierda") : (d > 0 ? "abajo" : "arriba");
  if (l.modo === "alterna") return { modo: l.modo, dir: l.dir, glifo: h ? "⇄" : "⇅", texto: `va y vuelve: un giro hacia la ${lado(l.dir)}, el siguiente hacia la ${lado(-l.dir)}` };
  const flecha = h ? (l.dir > 0 ? "→" : "←") : (l.dir > 0 ? "↓" : "↑");
  if (l.modo === "cada2") return { modo: l.modo, dir: l.dir, glifo: flecha + "₂", texto: `se desplaza una celda hacia la ${lado(l.dir)}, pero solo en los giros pares` };
  return { modo: l.modo, dir: l.dir, glifo: flecha, texto: `se desplaza una celda hacia la ${lado(l.dir)} en cada giro` };
}

// ---------- órdenes a los corredores ----------
export function enviar(s, id, destino, raciones) {
  fijarTamano(s.mapa.length);
  if (s.fin) return s;
  const c = s.corredores[id];
  if (c.estado !== "ciudad" || !puedeSalir(c)) return s;
  if (c.lutoHasta > s.turno || s.encierroHasta > s.turno) return s;
  const plan = mapaPlan(s);
  if (!pasable(plan, destino.x, destino.y) || celda(plan, destino.x, destino.y) === "C") return s;
  raciones = Math.max(1, Math.min(RACIONES_MAX, raciones | 0));
  const costo = costoEnvio(s, raciones);
  if (s.comida < costo) return s;
  const salida = celdaCiudadMasCercana(plan, destino);
  if (!salida) return s;
  const corredores = s.corredores.map((k) => k.id === id ? { ...k, x: salida.x, y: salida.y, raciones, reloj: 0, destino, estado: "fuera" } : k);
  return log({ ...s, comida: s.comida - costo, corredores, salidasCiclo: s.salidasCiclo + 1 },
    `${c.nombre} sale con ${raciones} ${raciones === 1 ? "ración" : "raciones"}.`);
}

export function cambiarDestino(s, id, destino) {
  if (s.fin) return s;
  const c = s.corredores[id];
  if (c.estado !== "fuera" || !pasable(mapaPlan(s), destino.x, destino.y)) return s;
  return { ...s, corredores: s.corredores.map((k) => k.id === id ? { ...k, destino } : k) };
}

export function volver(s, id) {
  fijarTamano(s.mapa.length);
  const c = s.corredores[id];
  if (c.estado !== "fuera") return s;
  if (celda(s.mapa, c.x, c.y) === "C") return entrar(s, c);
  const objetivo = celdaCiudadMasCercana(mapaPlan(s), c) || { x: CX, y: CX };
  return cambiarDestino(s, id, { x: objetivo.x, y: objetivo.y });
}

export function usarAtajo(s, id) {
  if (s.fin) return s;
  const c = s.corredores[id];
  if (c.estado !== "fuera" || c.atajo || s.conocimiento < COSTO_ATAJO) return s;
  return log({ ...s, conocimiento: s.conocimiento - COSTO_ATAJO,
    corredores: s.corredores.map((k) => k.id === id ? { ...k, atajo: true } : k) },
    `${c.nombre} estudia las marcas: podrá atravesar una pared.`);
}

function entrar(s, c) {
  const texto = c.carga > 0
    ? `${c.nombre} vuelve a la ciudad y deposita ${c.carga} ${c.carga === 1 ? "material" : "materiales"}.`
    : `${c.nombre} vuelve a la ciudad.`;
  const k = { ...c, ...casa(c.id), carga: 0, estado: "ciudad", destino: null, raciones: 0, atajo: false, lleva: null };
  const r = girarRuleta(s, c, c.raciones, c.reloj || 0);
  let out = log({ ...s, comida: s.comida + (r ? r.dev : 0), materiales: s.materiales + c.carga, corredores: s.corredores.map((q) => q.id === c.id ? k : q),
    aviso: r ? { turno: s.turno, texto: r.corto } : s.aviso }, texto + (r ? " " + r.texto : ""));
  if (c.lleva !== null) out = { ...out, pendientes: [...out.pendientes, { tipo: "herido", id: c.lleva }] };
  return out;
}

// ---------- fin de turno ----------
function moverCorredor(s, c) {
  if (c.estado !== "fuera" || !c.destino) return { s, c };
  let mapa = s.mapa;
  const plan = mapaPlan(s);
  if (plan[c.destino.y][c.destino.x] === "#") {
    return { s: log(s, `${c.nombre} descubre que su destino ${coord(c.destino)} es pared. Espera órdenes.`), c: { ...c, destino: null } };
  }
  const aCiudad = plan[c.destino.y][c.destino.x] === "C";
  const ruta = camino(aCiudad ? plan : sinCiudad(plan), c, c.destino, c.atajo ? 1 : 0);
  if (!ruta) {
    return { s: log(s, `${c.nombre} no encuentra camino hacia ${coord(c.destino)} con lo que se sabe del laberinto. Espera.`), c };
  }
  let pasos = Math.min(velocidadDe(s, c), ruta.length);
  let { x, y, carga, atajo } = c;
  let comida = s.comida, materiales = s.materiales, conocimiento = s.conocimiento, marcas = s.marcas;
  let registro = s.registro.slice();
  let salidaAlcanzada = s.salidaAlcanzada, salidaConocida = s.salidaConocida, pistasLeidas = s.pistasLeidas;
  let estado = c.estado, destino = c.destino, raciones = c.raciones, lleva = c.lleva;
  let marcaLeida = false, rescate = null, avisoRuleta = null;
  for (let i = 0; i < pasos; i++) {
    const p = ruta[i];
    const ch = mapa[p.y][p.x];
    const veniaDeFuera = mapa[y][x] !== "C";
    if (ch === "#") {
      if (!atajo) { registro.push(`${c.nombre} se topa con una pared en ${coord(p)}.`); break; }
      atajo = false; registro.push(`${c.nombre} atraviesa una pared en ${coord(p)}.`);
    }
    x = p.x; y = p.y;
    if (ch === "M") {
      const n = 1 + (hash(s.semilla, s.turno, c.id, i) % 2);
      const toma = Math.min(n, fuerzaDe(s, c) - carga);
      carga += toma;
      mapa = ponerCelda(mapa, x, y, ".");
      registro.push(`${c.nombre} encuentra escombros en ${coord(p)}: ${toma} ${toma === 1 ? "material" : "materiales"}.${toma < n ? " No puede cargar más." : ""}`);
    } else if (ch === "P") {
      const fuerza = fuerzaDe(s, c);
      if (fuerza < FUERZA_PESADOS) registro.push(`${c.nombre} encuentra escombros pesados en ${coord(p)}, pero no puede moverlos. Hace falta alguien con carga ${FUERZA_PESADOS} o más.`);
      else if (fuerza - carga <= 0) registro.push(`${c.nombre} encuentra escombros pesados en ${coord(p)}, pero ya va cargado hasta el tope.`);
      else {
        const toma = Math.min(MATERIALES_PESADOS, fuerza - carga);
        carga += toma;
        mapa = ponerCelda(mapa, x, y, ".");
        registro.push(`${c.nombre} arranca los escombros pesados de ${coord(p)}: ${toma} materiales de una vez.`);
      }
    } else if (ch === "B" && ojoDe(s, c) < 2) {
      registro.push(`${c.nombre} ve una marca borrosa en ${coord(p)}, pero no logra leerla. Hace falta alguien con vista 2.`);
    } else if (ch === "K" || ch === "B") {
      conocimiento += 1 + (tiene(s, "tiza") ? 1 : 0); marcas += 1;
      mapa = ponerCelda(mapa, x, y, ".");
      const pista = s.pistas[pistasLeidas.length];
      if (pista) { pistasLeidas = [...pistasLeidas, pista]; registro.push(`La marca de ${coord(p)} dice: «${pista}».`); }
      const faltan = s.marcasNecesarias - marcas;
      marcaLeida = true;
      if (faltan > 0) registro.push(`${c.nombre} lee una marca en ${coord(p)}: +1 conocimiento. Faltan ${faltan} para saber dónde está la salida.`);
      else if (!salidaConocida) {
        salidaConocida = true;
        let sp = null;
        for (let yy = 0; yy < ALTO; yy++) for (let xx = 0; xx < ANCHO; xx++) if (s.mapa[yy][xx] === "S") sp = { x: xx, y: yy };
        registro.push(`${c.nombre} lee la última marca en ${coord(p)}. Juntas, señalan la salida: está en ${coord(sp)}.`);
      } else registro.push(`${c.nombre} lee una marca en ${coord(p)}: +1 conocimiento.`);
    } else if (ch === "S" && salidaConocida && !s.llave) {
      registro.push(`${c.nombre} llega a la salida en ${coord(p)}, pero está cerrada. Hace falta la llave: se forja en la ciudad con ${costoLlave(s)} materiales.`);
      destino = null;
      break;
    } else if (ch === "S" && salidaConocida) {
      salidaAlcanzada = true;
      registro.push(`${c.nombre} cruza la salida en ${coord(p)}.`);
      estado = "salio"; destino = null;
      break;
    } else if (ch === "C" && veniaDeFuera) {
      if (carga > 0) registro.push(`${c.nombre} vuelve a la ciudad y deposita ${carga} ${carga === 1 ? "material" : "materiales"}.`);
      else registro.push(`${c.nombre} vuelve a la ciudad.`);
      materiales += carga; carga = 0;
      { const r = girarRuleta(s, c, raciones, c.reloj || 0); if (r) { comida += r.dev; registro.push(r.texto); avisoRuleta = { turno: s.turno, texto: r.corto }; } }
      estado = "ciudad"; destino = null; raciones = 0; atajo = false;
      break;
    }
  }
  if (estado === "fuera" && destino && x === destino.x && y === destino.y) destino = null;
  if (estado === "fuera" && !destino && mapa[y][x] === "C") {
    if (carga > 0) registro.push(`${c.nombre} vuelve a la ciudad y deposita ${carga} ${carga === 1 ? "material" : "materiales"}.`);
    else registro.push(`${c.nombre} vuelve a la ciudad.`);
    materiales += carga; carga = 0;
    { const r = girarRuleta(s, c, raciones, c.reloj || 0); if (r) { comida += r.dev; registro.push(r.texto); avisoRuleta = { turno: s.turno, texto: r.corto }; } }
    estado = "ciudad"; raciones = 0; atajo = false;
  }
  if (estado === "ciudad") {
    ({ x, y } = casa(c.id));
    if (lleva !== null) { rescate = lleva; lleva = null; }
  }
  let sOut = { ...s, mapa, comida, materiales, conocimiento, marcas, registro, salidaAlcanzada, salidaConocida, pistasLeidas };
  if (avisoRuleta) sOut = { ...sOut, aviso: avisoRuleta };
  if (rescate !== null) sOut = { ...sOut, pendientes: [...sOut.pendientes, { tipo: "herido", id: rescate }] };
  if (salidaConocida && !s.salidaConocida) {
    // la salida aparece en el mapa conocido
    const conocido = sOut.conocido.map((f) => f.split(""));
    for (let yy = 0; yy < ALTO; yy++) for (let xx = 0; xx < ANCHO; xx++) if (mapa[yy][xx] === "S") conocido[yy][xx] = "S";
    sOut = { ...sOut, conocido: conocido.map((f) => f.join("")) };
  }
  return { s: sOut, c: { ...c, x, y, carga, atajo, estado, destino, raciones, lleva } };
}

function hash(...nums) {
  let h = 2166136261;
  for (const n of nums) { h ^= n + 1; h = Math.imul(h, 16777619); }
  return (h >>> 0) % 1000;
}

export const coord = (p) => LETRAS[p.x] + (p.y + 1);

export function avanzar(s) {
  fijarTamano(s.mapa.length);
  if (s.fin) return s;
  const economia = s.turno % TICK_ECONOMIA === 0;
  // 1. ciudad
  if (economia) {
    let comida = Math.max(0, s.comida + produccion(s) - consumo(s));
    const hambre = comida === 0 ? s.hambre + 1 : 0;
    s = { ...s, comida, hambre };
    if (hambre >= 2) {
      return { ...s, fin: { tipo: "derrota", motivo: "La ciudad pasó demasiado tiempo sin comida." },
        registro: [...s.registro, "Sigue sin haber comida. La ciudad cae."] };
    }
    if (hambre === 1) s = log(s, "No queda comida. Si sigue así, la ciudad cae.");
  }
  // 1b. la tala avanza mientras haya gente en el pueblo
  // la gente del pueblo trabaja según el oficio que le dio el jugador
  const trabajan = obreros(s), obra = enObra(s)[0], manosObra = trabajan.filter((o) => o.que === "levantar" || o.que === "desmontar").length, manosTala = trabajan.filter((o) => o.que === "despejar").length;
  if (obra && manosObra) {
    const hecho = obra.obra.hecho + manosObra + (tiene(s, "andamios") ? 1 : 0);
    if (hecho >= trabajoObra(obra)) s = terminarObra(s, obra.x, obra.y);
    else s = { ...s, pueblo: s.pueblo.map((k) => k === obra ? { ...k, obra: { ...k.obra, hecho } } : k) };
  }
  if (s.tala) {
    const hecho = s.tala.hecho + manosTala;
    if (hecho >= trabajoDe(s, s.tala.x, s.tala.y)) {
      const piedra = hayPiedras(s, s.tala.x, s.tala.y), brote = esBrote(s, s.tala.x, s.tala.y), gana = piedra ? MATERIALES_PIEDRA : brote ? 0 : MATERIALES_TALA + (tiene(s, "hachas") ? 1 : 0);
      const bosque = { ...s.bosque }; delete bosque[claveSolar(s.tala.x, s.tala.y)];
      if (!piedra && !brote && arbolesCrecidos({ bosque }) === 0) s = log({ ...s, aviso: { turno: s.turno, texto: "Era el último árbol del claro" } }, "Era el último árbol crecido del claro. Desde el próximo giro la hoguera va a quemar materiales, salvo que se plante.");
      s = log({ ...s, bosque, tala: null, materiales: s.materiales + gana }, piedra ? `Sacan las piedras de un solar: +${gana} materiales. Ya se puede construir ahí.` : brote ? "Arrancan lo plantado: el solar queda vacío." : `Un solar del claro queda despejado: +${gana} material de la madera. Ya se puede construir ahí.`);
    } else s = { ...s, tala: { ...s.tala, hecho } };
  }
  // 2. expediciones
  let corredores = s.corredores.slice();
  for (let i = 0; i < corredores.length; i++) {
    const r = moverCorredor(s, corredores[i]);
    s = r.s; corredores[i] = r.c;
  }
  // 2b. rescates: un corredor que pasa por donde cayó otro lo levanta y lo lleva
  corredores = corredores.map((c) => ({ ...c }));
  for (const c of corredores) {
    if (c.estado !== "fuera" || c.lleva !== null) continue;
    const caido = corredores.find((k) => k.estado === "caido" && k.x === c.x && k.y === c.y);
    if (caido) {
      c.lleva = caido.id; caido.estado = "llevado"; caido.destino = null;
      s = ajustarBalance(log(s, `${c.nombre} encuentra a ${caido.nombre} en ${coord(c)} y lo carga de vuelta.`), 1);
    }
  }
  // los llevados van donde va quien los lleva
  for (const c of corredores) if (c.lleva !== null) { const k = corredores.find((q) => q.id === c.lleva); if (k) { k.x = c.x; k.y = c.y; } }
  // llegados a la ciudad con alguien a cuestas: el rescatado queda herido
  for (const pend of s.pendientes) {
    if (pend.tipo !== "herido") continue;
    const k = corredores.find((q) => q.id === pend.id);
    if (k && k.estado === "llevado") { Object.assign(k, { estado: "herido", heridoEn: s.turno, ...casa(k.id), raciones: 0, carga: 0 }); s = log(s, `${k.nombre} llega a la enfermería. Se recupera en ${ticksHerido(s)} s.`); }
  }
  s = { ...s, pendientes: [] };
  // 3. raciones
  corredores = corredores.map((c) => {
    if (c.estado !== "fuera") return c;
    // cada corredor lleva su propia cuenta: una ración dura TICK_ECONOMIA segundos desde que sale
    const reloj = (c.reloj || 0) + 1;
    if (reloj < TICK_ECONOMIA) return { ...c, reloj };
    const raciones = c.raciones - 1;
    if (raciones <= 0) {
      s = log(s, `${c.nombre} se queda sin raciones en ${coord(c)} y cae. Alguien tiene ${ticksCaido(s)} s para llegar hasta ${c.nombre === "Ira" ? "ella" : "él o ella"}.`);
      return { ...c, raciones: 0, reloj: 0, estado: "caido", caidoEn: s.turno, destino: null };
    }
    return { ...c, raciones, reloj: 0 };
  });
  // quien era llevado por alguien que acaba de caer, cae también
  for (const c of corredores) if (c.estado === "caido" && c.lleva !== null) {
    const k = corredores.find((q) => q.id === c.lleva);
    if (k && k.estado === "llevado") { Object.assign(k, { estado: "caido", caidoEn: s.turno, x: c.x, y: c.y }); }
    c.lleva = null;
  }
  // 3b. caídos que nadie alcanzó, y heridos que se recuperan
  corredores = corredores.map((c) => {
    if (c.estado === "caido" && s.turno - c.caidoEn >= ticksCaido(s)) {
      s = log(s, `${c.nombre} muere en ${coord(c)}. Nadie llegó a tiempo.`);
      if (s.mapa[c.y][c.x] === "." && !corredores.some((q) => q.id !== c.id && (q.estado === "fuera" || q.estado === "caido") && q.x === c.x && q.y === c.y)) {
        const m = ponerCelda(s.mapa, c.x, c.y, "#");
        if (distancias(m, { x: CX, y: CX }).size >= distancias(s.mapa, { x: CX, y: CX }).size - 1) {
          s = log(marcarConocido({ ...s, mapa: m, aviso: { turno: s.turno, texto: `El laberinto se queda con ${c.nombre}: muro en ${coord(c)}` } }, c, "#"),
            `El laberinto se lo queda: donde cayó ${c.nombre} ahora hay un muro.`);
        }
      }
      let delta = -2;
      for (const q of corredores) if (q.id !== c.id && activo(q) && unidos(c, q)) { q.lutoHasta = s.turno + TICKS_LUTO; delta -= 1; s = log(s, `${q.nombre} está de luto y no saldrá en ${TICKS_LUTO} s.`); }
      s = ajustarBalance(s, delta);
      return { ...c, estado: "muerto", destino: null };
    }
    if (c.estado === "herido" && s.turno - c.heridoEn >= ticksHerido(s)) {
      s = log(s, `${c.nombre} se recupera y vuelve a la plaza.`);
      return { ...c, estado: "ciudad", heridoEn: null };
    }
    return c;
  });
  s = revelar({ ...s, corredores });
  // 4. ciclo
  if (s.turno >= s.proximoGiro) {
    const giroNum = s.giro + 1;
    const mapa = desplazarMapa(s.mapa, s.patron, giroNum);
    s = { ...s, lineasMovidas: s.patron.lineas.filter((l) => pasoLinea(l, giroNum) !== 0).map((l) => ({ tipo: l.tipo, indice: l.indice, paso: pasoLinea(l, giroNum) })) };
    corredores = s.corredores.map((c) => {
      if (c.estado !== "fuera" && c.estado !== "caido" && c.estado !== "llevado") return c;
      const p = desplazarCoord(c.x, c.y, s.patron, giroNum);
      return { ...c, x: p.x, y: p.y };
    });
    const anterior = s.conocido;
    s = revelar(log({ ...s, mapa, corredores, giro: s.giro + 1, conocidoAnterior: anterior }, "El laberinto gira. Algo cambió en las paredes."));
    const vis = visibleAhora(s);
    const cambios = [];
    for (const k of vis) {
      const x = k % ANCHO, y = Math.floor(k / ANCHO);
      if (anterior[y][x] !== "?" && anterior[y][x] !== s.conocido[y][x]) cambios.push({ x, y });
    }
    if (tiene(s, "registro") && s.lineasMovidas.length) {
      const fl = (l) => l.tipo === "fila" ? (l.paso > 0 ? "→" : "←") : (l.paso > 0 ? "↓" : "↑");
      s = log(s, "Registro de giros: " + s.lineasMovidas.map((l) => `${nombreLinea(l.tipo, l.indice)} ${fl(l)}`).join(", ") + ".");
    } else if (tiene(s, "registro")) s = log(s, "Registro de giros: en este giro no se movió ninguna línea.");
    const salidas = s.salidasCiclo;
    s = { ...s, salidasCiclo: 0 };
    if (salidas === 0) s = ajustarBalance(log(s, "Nadie salió en todo este giro. Los que quieren quedarse ganan voz."), -1);
    else if (salidas >= 4) s = ajustarBalance(log(s, `Salieron ${salidas} expediciones en un solo giro. Los que quieren salir ganan voz.`), 1);
    s = { ...s, cambiosGiro: cambios, cambiosEn: s.turno,
      historial: [...s.historial, { giro: giroNum, antes: anterior, despues: s.conocido, cambios }] };
    if (cambios.length) {
      const filas = [...new Set(cambios.map((p) => p.y + 1))].sort((a, b) => a - b);
      s = log(s, `A la vista cambiaron ${cambios.length} celdas, en ${filas.length === 1 ? "la fila" : "las filas"} ${filas.join(", ")}. Compara con el mapa de antes del giro.`);
    }
    s = revelar(reaccionar(brotar(llegar(envejecer(bosqueYFuego(s)))), salidas));
  }
  // 5. fin
  if (s.salidaAlcanzada) {
    s = { ...s, fin: { tipo: "victoria", motivo: "Un corredor encontró la salida." } };
  } else if (!s.corredores.some((c) => (c.estado === "ciudad" || c.estado === "fuera" || c.estado === "herido") && edadDe(c) !== "anciano")) {
    s = { ...s, fin: { tipo: "derrota", motivo: s.corredores.some((c) => c.estado === "ciudad") ? "Solo quedan ancianos: ya nadie puede salir al laberinto." : "No quedan corredores." } };
  } else if (s.turno >= TURNOS_MAX) {
    s = { ...s, fin: { tipo: "tiempo", motivo: "Se acabaron los turnos." } };
  }
  if (s.fin) return s;
  return { ...s, turno: s.turno + 1 };
}

export const terminarTurno = avanzar;
export const ticksHastaGiro = (s) => Math.max(1, s.proximoGiro - s.turno + 1);
export const ticksHastaRacion = (s) => TICK_ECONOMIA - ((s.turno - 1) % TICK_ECONOMIA);

// Estima un viaje de ida y vuelta desde la ciudad hasta `destino` con el laberinto como está ahora.
// Devuelve null si no hay camino. `margen` suma raciones por si el laberinto gira en el camino.
export function estimarViaje(s, destino, margen = 1, c = null) {
  fijarTamano(s.mapa.length);
  const plan = mapaPlan(s);
  const salida = celdaCiudadMasCercana(plan, destino);
  if (!salida) return null;
  const ida = camino(sinCiudad(plan), salida, destino);
  if (!ida) return null;
  const vuelta = celdaCiudadMasCercana(plan, destino);
  const celdas = ida.length + (vuelta ? vuelta.pasos : ida.length);
  const ticks = Math.ceil(celdas / (c ? velocidadDe(s, c) : velocidad(s)));
  // lo desconocido puede esconder paredes: cada 4 celdas sin explorar en la ida suman una ración de margen
  const desconocidas = ida.filter((p) => s.conocido[p.y][p.x] === "?").length;
  const margenNiebla = Math.ceil(desconocidas / 4);
  const raciones = Math.min(RACIONES_MAX, Math.ceil(ticks / TICK_ECONOMIA) + margen + margenNiebla);
  return { ida: ida.length, vuelta: vuelta ? vuelta.pasos : null, celdas, ticks, raciones, desconocidas, margenNiebla };
}

// Ticks que le quedan a un corredor fuera antes de perderse, y si le alcanza para volver.
export function tiempoRestante(s, c) {
  fijarTamano(s.mapa.length);
  if (c.estado !== "fuera") return null;
  const ticks = c.raciones * TICK_ECONOMIA - (c.reloj || 0);
  const casa = celdaCiudadMasCercana(mapaPlan(s), c);
  const ticksVuelta = casa ? Math.ceil(casa.pasos / velocidadDe(s, c)) : null;
  return { ticks, ticksVuelta, alcanza: ticksVuelta !== null && ticksVuelta <= ticks };
}

export function puntos(s) {
  return s.materiales + s.conocimiento + (s.salidaAlcanzada ? PUNTOS_SALIDA : 0);
}
