/* Motor de animación: todo es función del tiempo (t), sin estado entre cuadros.
   Por eso la vista previa y el archivo exportado salen idénticos. */
(() => {
'use strict';

const TAU = Math.PI * 2;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, t) => a + (b - a) * t;
const prog = (t, ini, dur) => clamp((t - ini) / dur);

const curva = {
  sale: x => 1 - Math.pow(1 - x, 3),
  saleFuerte: x => (x >= 1 ? 1 : 1 - Math.pow(2, -10 * x)),
  entra: x => x * x * x,
  ambos: x => (x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2),
  entraAtras: x => 2.7 * x * x * x - 1.7 * x * x,
  pelota: x => {
    const n = 7.5625, d = 2.75;
    if (x < 1 / d) return n * x * x;
    if (x < 2 / d) return n * (x -= 1.5 / d) * x + .75;
    if (x < 2.5 / d) return n * (x -= 2.25 / d) * x + .9375;
    return n * (x -= 2.625 / d) * x + .984375;
  },
};

/* Resorte: va de 0 a 1 pasándose un poco. `rebote` 0 = seco, 1 = muy elástico. */
function resorte(t, rebote = .5, vel = 1) {
  if (t <= 0) return 0;
  const w = 15 * vel, d = lerp(13, 4.6, rebote) * vel;
  return 1 - Math.exp(-d * t) * (Math.cos(w * t) + (d / w) * Math.sin(w * t));
}

function azar(semilla) {
  let a = semilla >>> 0;
  return () => {
    a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/* ---------- color ---------- */
const rgb = h => {
  h = h.replace('#', '');
  if (h.length === 3) h = [...h].map(x => x + x).join('');
  return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16));
};
const hex = a => '#' + a.map(v => Math.round(clamp(v, 0, 255)).toString(16).padStart(2, '0')).join('');
const mezcla = (a, b, t) => { const x = rgb(a), y = rgb(b); return hex(x.map((v, i) => lerp(v, y[i], t))); };
const conAlfa = (h, a) => { const [r, g, b] = rgb(h); return `rgba(${r},${g},${b},${a})`; };
const brillo = h => { const [r, g, b] = rgb(h); return (.299 * r + .587 * g + .114 * b) / 255; };
const sobre = h => (brillo(h) > .58 ? '#1b1917' : '#ffffff');

/* Color de croma: el que más se aleja de los colores usados (en CbCr, como lo mide un keyer). */
const cromas = [['verde', '#00ff00', 20], ['azul', '#0000ff', 6], ['magenta', '#ff00ff', 0]];
const cc = h => { const [r, g, b] = rgb(h); return [-.169 * r - .331 * g + .5 * b, .5 * r - .419 * g - .081 * b]; };
const distancia = (h, k) => { const [a, b] = cc(h), [x, y] = cc(k); return Math.hypot(a - x, b - y); };
function elegirCroma(usados) {
  let mejor = null;
  for (const [nombre, h, ventaja] of cromas) {
    const lejos = Math.min(...usados.map(u => distancia(u, h)));
    if (!mejor || lejos + ventaja > mejor.v) mejor = { nombre, hex: h, v: lejos + ventaja };
  }
  return mejor;
}

/* ---------- lienzos auxiliares ---------- */
const lienzos = new Map();
function lienzo(nombre, w, h, limpio = true) {
  w = Math.max(1, Math.ceil(w)); h = Math.max(1, Math.ceil(h));
  let l = lienzos.get(nombre);
  if (!l) { l = document.createElement('canvas'); lienzos.set(nombre, l); }
  const c = l.getContext('2d');
  if (l.width !== w || l.height !== h) { l.width = w; l.height = h; }
  else if (limpio) { c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, w, h); }
  c.setTransform(1, 0, 0, 1, 0, 0);
  c.globalAlpha = 1;
  return l;
}
/* Dibujo que no cambia entre cuadros (la cara de la ruleta): se guarda por clave. */
const guardados = new Map();
function guardado(clave, w, h, pinta) {
  let l = guardados.get(clave);
  if (l) return l;
  if (guardados.size > 24) guardados.delete(guardados.keys().next().value);
  l = document.createElement('canvas');
  l.width = Math.max(1, Math.ceil(w)); l.height = Math.max(1, Math.ceil(h));
  pinta(l.getContext('2d'));
  guardados.set(clave, l);
  return l;
}
const hayFiltro = 'filter' in CanvasRenderingContext2D.prototype;

/* ---------- formas ---------- */
function caja(c, x, y, w, h, r) {
  r = Math.min(r, Math.abs(w) / 2, Math.abs(h) / 2);
  c.beginPath();
  c.moveTo(x + r, y);
  c.arcTo(x + w, y, x + w, y + h, r);
  c.arcTo(x + w, y + h, x, y + h, r);
  c.arcTo(x, y + h, x, y, r);
  c.arcTo(x, y, x + w, y, r);
  c.closePath();
}
/* La sombra se mide en pixeles reales del lienzo; en croma se apaga porque ensucia el recorte. */
function sombra(e, c, color, blur, dy = 0, esc = e.k * e.u) {
  if (e.croma) return;
  c.shadowColor = color; c.shadowBlur = blur * esc; c.shadowOffsetX = 0; c.shadowOffsetY = dy * esc;
}
const sinSombra = c => { c.shadowColor = 'transparent'; c.shadowBlur = 0; c.shadowOffsetY = 0; };

function palomita(c, x, y, r, avance, grosor, color) {
  const p = [[-.46, .04], [-.12, .36], [.5, -.34]].map(([a, b]) => [x + a * r, y + b * r]);
  const l1 = Math.hypot(p[1][0] - p[0][0], p[1][1] - p[0][1]), l2 = Math.hypot(p[2][0] - p[1][0], p[2][1] - p[1][1]);
  let d = clamp(avance) * (l1 + l2);
  if (d <= 0) return;
  c.beginPath(); c.moveTo(...p[0]);
  const a = Math.min(1, d / l1);
  c.lineTo(lerp(p[0][0], p[1][0], a), lerp(p[0][1], p[1][1], a));
  if (d > l1) { const b = (d - l1) / l2; c.lineTo(lerp(p[1][0], p[2][0], b), lerp(p[1][1], p[2][1], b)); }
  c.strokeStyle = color; c.lineWidth = grosor; c.lineCap = c.lineJoin = 'round'; c.stroke();
}

/* ---------- tipografía ---------- */
const fuentes = {
  moderna: { n: 'Moderna', f: 'Inter', w: 800, tr: -.045, lh: 1.08 },
  impacto: { n: 'Impacto', f: 'Anton', w: 400, tr: 0, lh: 1.14, may: true },
  redonda: { n: 'Redonda', f: 'Fredoka', w: 700, tr: -.01, lh: 1.06 },
  tecnica: { n: 'Técnica', f: 'Space Grotesk', w: 700, tr: -.04, lh: 1.08 },
  editorial: { n: 'Editorial', f: 'Instrument Serif', w: 400, tr: -.02, lh: 1.0 },
  codigo: { n: 'Código', f: 'JetBrains Mono', w: 500, tr: -.03, lh: 1.16 },
};
function letra(c, f, size, peso) {
  c.font = `${peso || f.w} ${size}px "${f.f}", system-ui, sans-serif`;
  if ('letterSpacing' in c) c.letterSpacing = (f.tr * size).toFixed(2) + 'px';
}
function cargarFuentes() {
  return Promise.all(Object.values(fuentes).map(f => document.fonts.load(`${f.w} 40px "${f.f}"`, 'Añ¿¡')).concat(
    document.fonts.load('500 40px Inter'), document.fonts.load('600 40px Inter')));
}

/* Acomoda un texto en renglones centrados. *asteriscos* = color de acento.
   Devuelve cada palabra con su posición para poder animarla por separado. */
function componer(c, texto, f, size, maxW) {
  let acento = false;
  const parrafos = String(texto).split('\n').map(l => l.trim()).map(l => l.split(/\s+/).filter(Boolean).map(w => {
    const abre = w.startsWith('*') || /^[¡¿(]\*/.test(w);
    if (abre) acento = true;
    const cierra = /\*[.,;:!?)…]*$/.test(w) && (w.length > 1);
    const o = { txt: w.replace(/\*/g, ''), ac: acento };
    if (cierra && !(abre && w.replace(/[^*]/g, '').length === 1)) acento = false;
    if (f.may) o.txt = o.txt.toUpperCase();
    return o;
  }).filter(o => o.txt));
  letra(c, f, size);
  const masAncha = Math.max(1, ...parrafos.flat().map(o => c.measureText(o.txt).width));
  if (masAncha > maxW) { size *= maxW / masAncha; letra(c, f, size); }
  const esp = c.measureText('a b').width - c.measureText('ab').width;
  const renglones = [];
  for (const par of parrafos) {
    let r = [], w = 0;
    for (const o of par) {
      o.w = c.measureText(o.txt).width;
      if (r.length && w + esp + o.w > maxW) { renglones.push({ r, w }); r = []; w = 0; }
      o.x = r.length ? w + esp : 0; w = o.x + o.w; r.push(o);
    }
    renglones.push({ r, w });
  }
  const alto = size * f.lh, total = alto * renglones.length, palabras = [];
  renglones.forEach((g, j) => g.r.forEach(o => {
    o.x -= g.w / 2; o.y = -total / 2 + alto * (j + .5) + size * .35; o.renglon = j; o.i = palabras.length;
    palabras.push(o);
  }));
  return { palabras, size, alto, total, ancho: Math.max(0, ...renglones.map(g => g.w)) };
}

/* Entrada palabra por palabra: cada una sube desde su renglón y se asoma por una máscara. */
function tituloPalabras(e, c, texto, x, y, size, t, op = {}) {
  const f = op.f || e.f, m = componer(c, texto, f, size, op.maxW || e.anchoUtil);
  const paso = op.paso || .13;
  c.save(); c.translate(x, y); c.textAlign = 'left'; c.textBaseline = 'alphabetic';
  letra(c, f, m.size);
  for (const o of m.palabras) {
    const q = t - o.i * paso;
    if (q <= 0) continue;
    const s = resorte(q, .18, .95), a = e.croma ? 1 : clamp(q / .16);
    c.save();
    c.beginPath(); c.rect(o.x - m.size * .3, o.y - m.size * 1.12, o.w + m.size * .6, m.size * 1.44); c.clip();
    c.globalAlpha *= a;
    c.fillStyle = o.ac ? e.acento : (op.color || e.tinta);
    c.fillText(o.txt, o.x, o.y + (1 - s) * m.size * (e.croma ? 1.4 : .62));
    c.restore();
  }
  c.restore();
  return { ...m, fin: m.palabras.length * paso + .3 };
}

/* ---------- confeti ---------- */
function confeti(e, c, t, op) {
  if (t <= 0) return;
  const r = azar(op.semilla || 7), n = op.n || 90, col = op.colores;
  for (let i = 0; i < n; i++) {
    const ang = op.ang + (r() - .5) * op.abre, v = op.fuerza * (.35 + r() * .9);
    const roce = 2.1 + r() * 1.4, cae = 210 + r() * 260, giro = (r() - .5) * 16, fase = r() * TAU;
    const w = 17 + r() * 21, h = w * (.45 + r() * .5), color = col[(r() * col.length) | 0], redondo = r() < .18;
    const f = (1 - Math.exp(-roce * t)) / roce;
    const x = op.x + Math.cos(ang) * v * f + Math.sin(t * 3 + fase) * 14 * Math.min(1, t);
    const y = op.y + Math.sin(ang) * v * f + cae * (t - f) * 1.5;
    const vida = 1 - prog(t, (op.vida || 2.4) * (.7 + r() * .3), .5);
    if (vida <= 0) continue;
    c.save(); c.translate(x, y); c.rotate(fase + giro * t);
    if (e.croma) c.scale(vida, vida); else c.globalAlpha *= vida;
    c.scale(1, .25 + .75 * Math.abs(Math.cos(t * 7 + fase)));
    c.fillStyle = color;
    if (redondo) { c.beginPath(); c.arc(0, 0, w * .45, 0, TAU); c.fill(); } else c.fillRect(-w / 2, -h / 2, w, h);
    c.restore();
  }
}

/* ---------- aparatos en 3D ---------- */
/* Dibuja el aparato plano y luego lo pasa columna por columna con perspectiva real (giro en Y). */
function enPerspectiva(e, nombre, w, h, pinta, pos) {
  const m = 18, R = Math.min(2.2, e.k * e.u * (pos.s || 1)), W = w + m * 2, H = h + m * 2;
  const plano = lienzo(nombre + ':plano', W * R, H * R), pc = plano.getContext('2d');
  pc.save(); pc.scale(R, R); pc.translate(m, m); pinta(pc); pc.restore();

  const sen = Math.sin(pos.ry || 0), cos = Math.cos(pos.ry || 0), D = pos.lente || 1700;
  const dw = Math.ceil(W * R * 1.16), dh = Math.ceil(H * R * 1.3);
  const l = lienzo(nombre + ':3d', dw, dh), lc = l.getContext('2d');
  lc.imageSmoothingQuality = 'high';
  const de = X => X * D / (D * cos - X * sen);
  for (let i = 0; i < dw; i++) {
    const x = (i + .5 - dw / 2) / R, u = de(x);
    if (Math.abs(u) > W / 2) continue;
    const s = D / (D + u * sen), ancho = Math.max(.6, Math.abs(de(x + .5 / R) - de(x - .5 / R)) * R);
    const sx = clamp((u + W / 2) * R - ancho / 2, 0, plano.width - ancho), alto = H * R * s;
    lc.drawImage(plano, sx, 0, ancho, plano.height, i, (dh - alto) / 2, 1, alto);
  }
  const c = e.c;
  c.save(); c.translate(pos.x || 0, pos.y || 0); c.rotate(pos.rz || 0); c.scale(pos.s || 1, pos.s || 1);
  c.globalAlpha *= pos.alfa ?? 1;
  c.imageSmoothingQuality = 'high';
  if (pos.blur > .4 && hayFiltro && !e.croma) c.filter = `blur(${(pos.blur * e.k * e.u).toFixed(1)}px)`;
  if (!e.croma && !(pos.blur > .4)) sombra(e, c, 'rgba(40,24,14,.34)', 70, 46);
  c.drawImage(l, -dw / 2 / R, -dh / 2 / R, dw / R, dh / R);
  c.restore();
}

const CEL = { w: 500, h: 1030, b: 17, r: 82 };
function celular(e, nombre, pantalla, pos) {
  const { w, h, b, r } = CEL;
  enPerspectiva(e, nombre, w, h, c => {
    c.fillStyle = '#3a3a3e';
    for (const [x, y, a] of [[-5, 210, 60], [-5, 300, 100], [-5, 416, 100], [w - 5, 330, 150]]) { caja(c, x, y, 10, a, 4); c.fill(); }
    const g = c.createLinearGradient(0, 0, w, 0);
    g.addColorStop(0, '#6d6d73'); g.addColorStop(.03, '#1c1c1f'); g.addColorStop(.97, '#1c1c1f'); g.addColorStop(1, '#808087');
    caja(c, 0, 0, w, h, r); c.fillStyle = g; c.fill();
    caja(c, 4, 4, w - 8, h - 8, r - 4); c.fillStyle = '#060607'; c.fill();
    c.save(); caja(c, b, b, w - b * 2, h - b * 2, r - b); c.clip(); c.translate(b, b);
    pantalla(c, w - b * 2, h - b * 2);
    c.restore();
    caja(c, w / 2 - 72, b + 16, 144, 40, 20); c.fillStyle = '#060607'; c.fill();
  }, pos);
}
function barraEstado(c, w, color) {
  c.fillStyle = color; c.textAlign = 'left'; c.textBaseline = 'middle';
  letra(c, { f: 'Inter', w: 600, tr: 0 }, 23); c.fillText('9:41', 46, 37);
  for (let i = 0; i < 4; i++) { caja(c, w - 104 + i * 8, 44 - (6 + i * 4), 5, 6 + i * 4, 1.5); c.fill(); }
  caja(c, w - 64, 27, 32, 17, 5); c.lineWidth = 2; c.strokeStyle = color; c.stroke();
  caja(c, w - 61, 30, 22, 11, 2.5); c.fill();
}
const MON = { w: 940, h: 590, b: 18 };
function monitor(e, nombre, pantalla, pos) {
  const { w, h, b } = MON, pie = 128;
  enPerspectiva(e, nombre, w, h + pie, c => {
    const g = c.createLinearGradient(w / 2 - 90, 0, w / 2 + 90, 0);
    g.addColorStop(0, '#8e8f96'); g.addColorStop(.35, '#d9dade'); g.addColorStop(1, '#8b8c93');
    c.fillStyle = g; c.beginPath(); c.moveTo(w / 2 - 72, h - 4); c.lineTo(w / 2 + 72, h - 4); c.lineTo(w / 2 + 88, h + pie - 16); c.lineTo(w / 2 - 88, h + pie - 16); c.fill();
    c.fillStyle = 'rgba(0,0,0,.22)'; c.fillRect(w / 2 - 76, h - 4, 152, 16);
    caja(c, w / 2 - 170, h + pie - 20, 340, 16, 8); c.fillStyle = '#b9bac0'; c.fill();
    caja(c, 0, 0, w, h, 24); c.fillStyle = '#121214'; c.fill();
    c.save(); caja(c, b, b, w - b * 2, h - b * 2 - 8, 8); c.clip(); c.translate(b, b);
    pantalla(c, w - b * 2, h - b * 2 - 8);
    c.restore();
  }, pos);
}

/* Captura del usuario dentro de una pantalla: llena el ancho y, si sobra alto, hace scroll. */
function captura(c, img, w, h, avance) {
  const iw = img.naturalWidth || img.width, ih = img.naturalHeight || img.height;
  const s = Math.max(w / iw, h / ih), aw = iw * s, ah = ih * s;
  c.fillStyle = '#fff'; c.fillRect(0, 0, w, h);
  c.imageSmoothingQuality = 'high';
  c.drawImage(img, (w - aw) / 2, -(ah - h) * avance, aw, ah);
}

function toque(c, x, y, t, color) {
  if (t < -.35 || t > .7) return;
  const baja = prog(t, -.35, .3), onda = prog(t, 0, .6);
  c.save();
  if (t > 0) { c.globalAlpha = (1 - onda) * .8; c.lineWidth = 4; c.strokeStyle = color; c.beginPath(); c.arc(x, y, 22 + onda * 58, 0, TAU); c.stroke(); }
  c.globalAlpha = baja * (1 - prog(t, .35, .3));
  c.beginPath(); c.arc(x, y, 24 - 5 * Math.max(0, 1 - Math.abs(t) * 6), 0, TAU);
  c.fillStyle = conAlfa(color, .35); c.fill(); c.lineWidth = 3; c.strokeStyle = color; c.stroke();
  c.restore();
}

window.Motor = {
  TAU, clamp, lerp, prog, curva, resorte, azar, rgb, mezcla, conAlfa, brillo, sobre, distancia, elegirCroma, lienzo, guardado, hayFiltro,
  caja, sombra, sinSombra, palomita, fuentes, letra, cargarFuentes, componer, tituloPalabras, confeti,
  celular, monitor, barraEstado, captura, toque, CEL, MON,
};
})();
