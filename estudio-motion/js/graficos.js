/* Gráficos en movimiento: ruleta, aparatos con pantalla, pago, chat, llamada a comentar y confeti. */
(() => {
'use strict';
const { TAU, clamp, lerp, prog, curva, resorte, distancia, mezcla, conAlfa, brillo, sobre, guardado, caja, sombra, sinSombra, palomita, letra, fuentes, componer, tituloPalabras, confeti, celular, monitor, barraEstado, captura, toque } = Motor;
const mod = fuentes.moderna, media = { ...mod, w: 600, tr: -.02 }, suave = { ...mod, w: 500, tr: -.01 };
/* Colores del confeti. En croma se quitan los que el recorte se llevaría. */
const fiesta = (e, ...mas) => { const l = [e.acento, e.extra, '#ffffff', '#ff4d7d', '#19c08a', ...mas], v = l.filter(k => !e.clave || distancia(k, e.clave) > 125); return v.length ? v : ['#ffffff']; };

/* ---------- frutas dibujadas (relleno de ejemplo para las pantallas) ---------- */
const hoja = (c, x, y, s, g) => { c.save(); c.translate(x, y); c.rotate(g); c.fillStyle = '#3f8f3a'; c.beginPath(); c.moveTo(0, 0); c.quadraticCurveTo(s * .5, -s * .45, s, 0); c.quadraticCurveTo(s * .5, s * .45, 0, 0); c.fill(); c.restore(); };
const bola = (c, x, y, r, k) => { c.fillStyle = k; c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill(); c.fillStyle = 'rgba(255,255,255,.28)'; c.beginPath(); c.ellipse(x - r * .35, y - r * .4, r * .28, r * .18, -.6, 0, TAU); c.fill(); };
const FRUTAS = [
  (c, r) => { bola(c, 0, r * .06, r * .82, '#f58a1f'); hoja(c, 0, -r * .7, r * .6, -.5); },
  (c, r) => { c.rotate(-.25); for (const [q, k] of [[1, '#2f8a43'], [.88, '#eaf5d8'], [.78, '#ee4557']]) { c.fillStyle = k; c.beginPath(); c.arc(0, -r * .35, r * q, 0, Math.PI); c.fill(); } c.fillStyle = '#2b1216'; for (const [x, y] of [[-.42, -.08], [-.14, .06], [.16, .08], [.44, -.08], [0, -.16]]) { c.beginPath(); c.ellipse(x * r, y * r, r * .045, r * .075, x, 0, TAU); c.fill(); } },
  (c, r) => { c.rotate(.35); for (const [q, k] of [[1, '#2e5a2c'], [.86, '#d9e68a']]) { c.fillStyle = k; c.beginPath(); c.ellipse(0, r * .22, r * .68 * q, r * .66 * q, 0, 0, TAU); c.ellipse(0, -r * .32, r * .44 * q, r * .56 * q, 0, 0, TAU); c.fill(); } bola(c, 0, r * .24, r * .3, '#8a5530'); },
  (c, r) => { c.rotate(-.4); c.fillStyle = '#a9cf38'; c.beginPath(); c.ellipse(0, 0, r * .9, r * .66, 0, 0, TAU); c.fill(); c.beginPath(); c.arc(r * .84, 0, r * .16, 0, TAU); c.fill(); c.fillStyle = 'rgba(255,255,255,.3)'; c.beginPath(); c.ellipse(-r * .3, -r * .28, r * .3, r * .13, -.2, 0, TAU); c.fill(); },
  (c, r) => { c.fillStyle = '#e8303f'; c.beginPath(); c.moveTo(0, r * .92); c.bezierCurveTo(-r * 1.3, r * .1, -r * .75, -r * .75, 0, -r * .5); c.bezierCurveTo(r * .75, -r * .75, r * 1.3, r * .1, 0, r * .92); c.fill(); c.fillStyle = '#ffd98a'; for (const [x, y] of [[-.4, -.1], [0, -.1], [.4, -.1], [-.2, .2], [.2, .2], [0, .5]]) { c.beginPath(); c.ellipse(x * r, y * r, r * .035, r * .06, 0, 0, TAU); c.fill(); } for (const g of [-2.6, -2, -1.2, -.6]) hoja(c, 0, -r * .5, r * .5, g); },
  (c, r) => { for (const [x, y] of [[-.5, -.3], [0, -.36], [.5, -.3], [-.27, .08], [.27, .08], [0, .46]]) bola(c, x * r, y * r, r * .31, '#7a3e9d'); hoja(c, 0, -r * .6, r * .55, -.6); },
  (c, r) => { bola(c, 0, r * .08, r * .82, '#e23b2e'); for (const g of [-2.9, -2.2, -1.57, -.9, -.2]) hoja(c, 0, -r * .58, r * .42, g); },
  (c, r) => { c.strokeStyle = '#f6c829'; c.lineWidth = r * .42; c.lineCap = 'round'; c.beginPath(); c.arc(r * .1, -r * .55, r * 1.02, .5, 2.5); c.stroke(); c.strokeStyle = '#7a5a1a'; c.lineWidth = r * .14; c.beginPath(); c.arc(r * .1, -r * .55, r * 1.02, .32, .4); c.stroke(); },
];
const fruta = (c, i, x, y, r) => { c.save(); c.translate(x, y); FRUTAS[i % FRUTAS.length](c, r); c.restore(); };
/* Colores de las frutas que un croma verde borraría. */
const VERDES = ['#3f8f3a', '#2e5a2c', '#a9cf38', '#d9e68a', '#e23b2e'];
const TONOS = ['#fff0dc', '#ffe6e8', '#eef5d6', '#f3f7d2', '#ffe3e0', '#f0e6f7', '#ffe5de', '#fff5cf'];

const productos = p => p.productos.split('\n').map(l => l.split('|').map(s => s.trim())).filter(l => l[0]).slice(0, 8);
const pesos = s => Number(String(s || '').replace(/[^\d.]/g, '')) || 0;
const dinero = n => '$' + n.toLocaleString('es-MX', { maximumFractionDigits: 2 });
const txt = (c, f, z, s, x, y, k, al = 'left', max) => { letra(c, f, z); c.fillStyle = k; c.textAlign = al; c.textBaseline = 'alphabetic'; max ? c.fillText(s, x, y, max) : c.fillText(s, x, y); };

const CAMPOS_TIENDA = [
  { k: 'tienda', tipo: 'linea', n: 'Nombre de la tienda', def: 'Frutería La Esquina' },
  { k: 'productos', tipo: 'texto', n: 'Productos de ejemplo', def: 'Naranja | $28\nSandía | $15\nAguacate | $69\nLimón | $32\nFresa | $55\nUva | $62\nJitomate | $24\nPlátano | $22', ayuda: 'Un producto por renglón: nombre | precio.' },
];

/* Tienda de muestra en el celular. `st`: scroll en px, toques por producto y barra del pedido. */
function tiendaCel(c, w, h, p, col, st) {
  const l = productos(p), cw = (w - 60) / 2, ch = 292;
  c.fillStyle = '#fbfaf8'; c.fillRect(0, 0, w, h);
  c.save(); c.translate(0, -st.scroll);
  txt(c, mod, 46, 'Hoy en la tienda', 24, 226, '#1b1917', 'left', w - 48);
  txt(c, suave, 24, 'Pide y recoge en el local', 24, 264, '#77716b');
  l.forEach(([n, precio], i) => {
    const x = 20 + (i % 2) * (cw + 20), y = 296 + Math.floor(i / 2) * (ch + 16), on = st.cuenta[i] || 0, z = 1 + .05 * (st.pulso[i] || 0);
    c.save(); c.translate(x + cw / 2, y + ch / 2); c.scale(z, z); c.translate(-cw / 2, -ch / 2);
    caja(c, 0, 0, cw, ch, 24); c.fillStyle = '#fff'; c.fill(); c.lineWidth = on ? 4 : 2; c.strokeStyle = on ? col.acento : '#ece8e2'; c.stroke();
    caja(c, 10, 10, cw - 20, 156, 18); c.fillStyle = TONOS[i % 8]; c.fill(); fruta(c, i, cw / 2, 88, 54);
    txt(c, media, 27, n, 16, 204, '#1b1917', 'left', cw - 32); txt(c, suave, 25, precio || '', 16, 250, '#5b5650', 'left', cw - 90);
    c.beginPath(); c.arc(cw - 38, 244, 25, 0, TAU); c.fillStyle = on ? col.acento : '#f1ede7'; c.fill();
    if (on) txt(c, media, 26, String(on), cw - 38, 253, sobre(col.acento), 'center');
    else { c.fillStyle = '#1b1917'; c.fillRect(cw - 48, 242.5, 20, 3.5); c.fillRect(cw - 39.7, 234, 3.5, 20); }
    c.restore();
  });
  c.restore();
  c.fillStyle = '#fbfaf8'; c.fillRect(0, 0, w, 156); c.fillStyle = '#ece8e2'; c.fillRect(0, 155, w, 2);
  barraEstado(c, w, '#1b1917');
  caja(c, 24, 88, 46, 46, 14); c.fillStyle = col.acento; c.fill(); txt(c, mod, 30, (p.tienda.trim()[0] || 'T').toUpperCase(), 47, 122, sobre(col.acento), 'center');
  txt(c, mod, 28, p.tienda, 84, 121, '#1b1917', 'left', w - 120);
  if (st.barra > 0) {
    const n = Object.values(st.cuenta).reduce((a, b) => a + b, 0), total = l.reduce((a, [, q], i) => a + pesos(q) * (st.cuenta[i] || 0), 0);
    c.save(); c.translate(0, (1 - st.barra) * 150); caja(c, 16, h - 124, w - 32, 98, 30); c.fillStyle = '#1b1917'; c.fill();
    txt(c, suave, 22, n === 1 ? '1 producto' : `${n} productos`, 44, h - 84, '#b9b3ab'); txt(c, mod, 34, dinero(total), 44, h - 47, '#fff');
    caja(c, w - 206, h - 108, 172, 66, 22); c.fillStyle = col.acento; c.fill(); txt(c, media, 26, 'Ver pedido', w - 120, h - 66, sobre(col.acento), 'center'); c.restore();
  }
}
function tiendaPc(c, w, h, p, col, scroll) {
  const l = productos(p);
  c.fillStyle = '#fbfaf8'; c.fillRect(0, 0, w, h); c.save(); c.translate(0, -scroll);
  c.fillStyle = mezcla(col.acento, '#ffffff', .12); c.fillRect(0, 58, w, 350); const k = sobre(mezcla(col.acento, '#ffffff', .12));
  letra(c, mod, 66); c.textAlign = 'left'; c.fillStyle = k; ['Fresco,', 'a un toque'].forEach((s, i) => c.fillText(s, 50, 190 + i * 68));
  caja(c, 50, 300, 196, 56, 28); c.fillStyle = k; c.fill(); txt(c, media, 23, 'Hacer pedido', 148, 336, k === '#ffffff' ? '#1b1917' : '#fff', 'center');
  [[0, .66, 200, 78], [1, .82, 286, 98], [4, .9, 140, 58], [2, .72, 330, 60], [6, .56, 312, 50]].forEach(([i, x, y, r]) => fruta(c, i, w * x, y, r));
  txt(c, mod, 38, 'Lo más pedido', 50, 474, '#1b1917');
  const cw = (w - 100 - 54) / 4;
  l.forEach(([n, q], i) => { const x = 50 + (i % 4) * (cw + 18), y = 502 + Math.floor(i / 4) * 246; caja(c, x, y, cw, 228, 18); c.fillStyle = '#fff'; c.fill(); c.lineWidth = 2; c.strokeStyle = '#ece8e2'; c.stroke(); caja(c, x + 8, y + 8, cw - 16, 128, 13); c.fillStyle = TONOS[i % 8]; c.fill(); fruta(c, i, x + cw / 2, y + 72, 46); txt(c, media, 23, n, x + 14, y + 170, '#1b1917', 'left', cw - 28); txt(c, suave, 21, q || '', x + 14, y + 204, '#5b5650', 'left', cw - 28); });
  c.restore();
  c.fillStyle = '#fff'; c.fillRect(0, 0, w, 58); caja(c, 50, 13, 32, 32, 9); c.fillStyle = col.acento; c.fill(); txt(c, mod, 21, (p.tienda.trim()[0] || 'T').toUpperCase(), 66, 36.5, sobre(col.acento), 'center'); txt(c, mod, 21, p.tienda, 94, 37, '#1b1917', 'left', 360);
  ['Inicio', 'Productos', 'Contacto'].forEach((s, i) => txt(c, suave, 17, s, w - 330 + i * 104, 35, '#5b5650'));
}

/* Entrada de aparato: sube desde abajo, desenfocado y girado, y luego se queda flotando apenas. */
function llega(e, t, d, desde = 1500) {
  const q = resorte(t - d, -.4, .5), f = clamp(q);
  return { q, dy: (1 - q) * desde + Math.sin(t * 1.5) * 9, blur: (1 - f) * 34, alfa: e.croma ? 1 : clamp((t - d) / .22), giro: Math.sin(t * .9) };
}

const G = {
  ruleta: { n: 'Ruleta', alto: 1560, dur: 6.5, pose: 5.1, fondo: 'luz', campos: [
    { k: 'titulo', tipo: 'linea', n: 'Título', def: '¿Qué se te *antoja*?' },
    { k: 'opciones', tipo: 'texto', n: 'Opciones', def: 'Tacos\nPizza\nSushi\nTortas\nHamburguesa\nPozole\nBurritos\nMariscos', ayuda: 'Una por renglón, de 3 a 12.' },
    { k: 'gana', tipo: 'gana', n: 'Cae en', def: 0 },
    { k: 'confeti', tipo: 'si', n: 'Confeti al ganar', def: true },
  ], pinta(e, c, p, t, T) {
    let ops = p.opciones.split('\n').map(s => s.trim()).filter(Boolean).slice(0, 12); while (ops.length < 3) ops.push('Opción ' + (ops.length + 1));
    const n = ops.length, seg = TAU / n, g = clamp(p.gana | 0, 0, n - 1), R = 408, cy = 20, osc = '#1e1c1b';
    const para = Math.max(1.6, T * .56), ver = para + .3, q = resorte(t - .05, .1, .55), gano = resorte(t - ver, .5), ganado = t > ver;
    if (t < .05) return;
    const base = brillo(e.fondo) > .6 ? mezcla(e.fondo, '#ffffff', .45) : '#f4efe6', tonos = [e.acento, osc, base, e.extra];
    const tono = i => (n % 4 === 1 && i === n - 1 ? tonos[2] : tonos[i % 4]);
    /* giro: frena con una curva larga; la velocidad manda el desenfoque y el tic del marcador */
    const x = clamp((t - .1) / (para - .1)), vueltas = Math.max(3, Math.round(para * 1.5)), fin = TAU * vueltas - g * seg - seg * .14;
    const rot = fin * (1 - Math.pow(1 - x, 3.1)), vel = t < para ? fin * 3.1 * Math.pow(1 - x, 2.1) / (para - .1) : 0;

    const px = e.k * e.u, L = R * 2 * px;
    const cara = guardado(['cara', ops.join('|'), L.toFixed(1), tonos.join()].join(), L, L, k => {
      k.scale(px, px); k.translate(R, R);
      ops.forEach((s, i) => {
        const a = -Math.PI / 2 + i * seg; k.beginPath(); k.moveTo(0, 0); k.arc(0, 0, R - 1, a - seg / 2, a + seg / 2); k.closePath(); k.fillStyle = tono(i); k.fill(); k.lineWidth = 3; k.strokeStyle = 'rgba(0,0,0,.35)'; k.stroke();
        k.save(); k.rotate(a); let z = Math.min(46, seg * R * .3); letra(k, { ...mod, tr: -.01 }, z); const S = s.toUpperCase(), w = k.measureText(S).width; if (w > R * .6) { z *= R * .6 / w; letra(k, { ...mod, tr: -.01 }, z); }
        k.textAlign = 'right'; k.textBaseline = 'alphabetic'; k.fillStyle = sobre(tono(i)); k.fillText(S, R * .9, z * .36); k.restore();
      });
      const s = k.createRadialGradient(0, 0, R * .2, 0, 0, R); s.addColorStop(0, 'rgba(0,0,0,.16)'); s.addColorStop(.35, 'rgba(0,0,0,0)'); s.addColorStop(.93, 'rgba(0,0,0,0)'); s.addColorStop(1, 'rgba(0,0,0,.28)'); k.fillStyle = s; k.beginPath(); k.arc(0, 0, R, 0, TAU); k.fill();
    });

    c.save(); if (!e.croma) c.globalAlpha *= clamp((t - .05) / .2);
    if (!ganado || gano < 1) {
      c.save(); if (ganado) c.globalAlpha *= 1 - clamp((t - ver) / .18);
      const f = e.croma ? resorte(t - .15, .3) * (ganado ? 1 - clamp((t - ver) / .15) : 1) : 1;
      c.translate(0, cy - R - 202); c.scale(Math.max(0, f), Math.max(0, f)); if (f > 0) titulo(e, c, p.titulo); c.restore();
    }
    c.translate(0, cy); const z = q * (1 + .055 * gano); c.scale(Math.max(0, z), Math.max(0, z)); c.rotate((1 - q) * -.5);
    sombra(e, c, 'rgba(50,28,12,.42)', 80, 44); c.beginPath(); c.arc(0, 0, R + 34, 0, TAU);
    const aro = c.createLinearGradient(-R, -R, R, R); aro.addColorStop(0, '#4a474a'); aro.addColorStop(.5, '#1f1d20'); aro.addColorStop(1, '#343136'); c.fillStyle = aro; c.fill(); sinSombra(c);
    c.beginPath(); c.arc(0, 0, R + 4, 0, TAU); c.fillStyle = '#121113'; c.fill();
    const pasos = clamp(Math.round(vel * 1.4), 1, 34), abre = vel / 60 * .9, a0 = c.globalAlpha;
    for (let i = 0; i < pasos; i++) { c.save(); c.globalAlpha = a0 / (i + 1); c.rotate(rot + (pasos > 1 ? (i / (pasos - 1) - .5) * abre : 0)); c.drawImage(cara, -R, -R, R * 2, R * 2); c.restore(); }
    if (ganado) {
      const o = clamp((t - ver) / .2); c.beginPath(); c.arc(0, 0, R, 0, TAU); c.fillStyle = `rgba(28,24,22,${.56 * o})`; c.fill();
      const a = -Math.PI / 2 + g * seg + rot, r2 = R * (1 + .045 * gano);
      c.save(); c.beginPath(); c.moveTo(0, 0); c.arc(0, 0, r2, a - seg / 2, a + seg / 2); c.closePath(); c.save(); c.clip(); c.scale(r2 / R, r2 / R); c.rotate(rot); c.drawImage(cara, -R, -R, R * 2, R * 2); c.restore();
      c.lineWidth = 9 * o; c.lineJoin = 'round'; c.strokeStyle = '#fff'; c.stroke(); c.restore();
    }
    for (let i = 0; i < 24; i++) { const a = i / 24 * TAU, on = ganado ? (i + Math.floor(t * 6)) % 2 : (i - Math.floor(t * 16) % 24 + 24) % 8 < 2; c.beginPath(); c.arc(Math.cos(a) * (R + 19), Math.sin(a) * (R + 19), 7, 0, TAU); if (on) sombra(e, c, 'rgba(255,240,200,.95)', 18); c.fillStyle = on ? '#fffdf4' : '#8b7f73'; c.fill(); sinSombra(c); }
    sombra(e, c, 'rgba(0,0,0,.5)', 26, 10); c.beginPath(); c.arc(0, 0, 84, 0, TAU); const cen = c.createRadialGradient(-24, -34, 8, 0, 0, 92); cen.addColorStop(0, '#59555a'); cen.addColorStop(.6, '#262427'); cen.addColorStop(1, '#151416'); c.fillStyle = cen; c.fill(); sinSombra(c);
    if (ganado) palomita(c, 0, 0, 58, (t - ver) / .28, 13, '#fff'); else txt(c, mod, 76, '?', 0, 27, e.acento, 'center');
    c.restore();
    /* marcador: cada línea que pasa lo empuja y regresa */
    const fase = ((rot + seg / 2) % seg + seg) % seg / seg, golpe = t < para ? Math.exp(-fase * 5) * clamp(vel / 1.5) * .3 : -.12 * Math.exp(-(t - para) * 7) * Math.cos((t - para) * 26);
    c.save(); c.translate(0, cy - (R + 78) * z + 0); c.scale(Math.max(0, q), Math.max(0, q)); c.rotate(-golpe); sombra(e, c, 'rgba(40,20,8,.4)', 22, 12);
    c.beginPath(); c.arc(0, 0, 47, Math.PI * .92, Math.PI * 2.08); c.lineTo(0, 106); c.closePath(); c.lineJoin = 'round'; c.lineWidth = 11; c.strokeStyle = '#1b1917'; c.stroke(); sinSombra(c); c.fillStyle = e.acento; c.fill(); c.beginPath(); c.arc(0, -3, 17, 0, TAU); c.fillStyle = '#fff'; c.fill(); c.restore();
    if (ganado) {
      if (p.confeti) confeti(e, c, t - ver, { x: 0, y: cy, ang: -Math.PI / 2, abre: TAU, fuerza: 2300, n: 110, colores: fiesta(e), vida: T });
      const s = resorte(t - ver - .08, .6); if (s > 0) {
        c.save(); c.translate(0, cy + R + 178); c.rotate((1 - s) * -.16); c.scale(s, s); const S = ops[g].toUpperCase(); let zz = 106; letra(c, { ...mod, tr: -.02 }, zz); const w0 = c.measureText('¡' + S + '!').width; if (w0 > 860) { zz *= 860 / w0; letra(c, { ...mod, tr: -.02 }, zz); }
        const w = c.measureText('¡' + S + '!').width, a = c.measureText('¡').width, b = c.measureText('¡' + S).width; sombra(e, c, 'rgba(30,18,10,.4)', 44, 24); caja(c, -w / 2 - 56, -86, w + 112, 172, 86); c.fillStyle = osc; c.fill(); sinSombra(c);
        c.textAlign = 'left'; c.textBaseline = 'alphabetic'; c.fillStyle = '#fff'; c.fillText('¡', -w / 2, zz * .36); c.fillText('!', -w / 2 + b, zz * .36); c.fillStyle = brillo(e.extra) > .3 ? e.extra : '#fff'; c.fillText(S, -w / 2 + a, zz * .36); c.restore();
      }
    }
  } },

  celular: { n: 'Celular en 3D', alto: 1700, dur: 5.5, pose: 3.6, fondo: 'luz', campos: [
    { k: 'titulo', tipo: 'texto', n: 'Título', def: 'Eliges tu\n*mandado*', ayuda: 'Déjalo vacío si solo quieres el celular.' },
    { k: 'img', tipo: 'imagen', n: 'Tu captura de pantalla', ayuda: 'Si la imagen es larga, se desliza sola.' }, ...CAMPOS_TIENDA,
  ], usa: () => VERDES, pinta(e, c, p, t, T) {
    const hay = p.titulo.trim(), a = llega(e, t, .05), im = e.img('img'), alto = hay ? 158 : 0, s = hay ? 1.13 : 1.3;
    if (t > .05) celular(e, 'cel', (k, w, h) => {
      const v = curva.ambos(prog(t, T * .2, T * .22));
      if (im) { captura(k, im, w, h, curva.ambos(prog(t, T * .2, T * .6))); return; }
      const t1 = T * .5, t2 = T * .64, sc = 190 * v, cw = (w - 60) / 2, uno = t >= t1 ? 1 : 0, dos = t >= t2 ? 1 : 0;
      const pul = d => (d > 0 && d < .4 ? Math.sin(d / .4 * Math.PI) : 0);
      tiendaCel(k, w, h, p, e, { scroll: sc, cuenta: { 2: uno, 3: dos }, pulso: { 2: pul(t - t1), 3: pul(t - t2) }, barra: clamp(resorte(t - t1 - .1, .2), 0, 1.04) });
      const y = 296 + 308 + 244 - sc; toque(k, 20 + cw - 38, y, t - t1, e.acento); toque(k, 40 + cw * 2 - 38, y, t - t2, e.acento);
    }, { x: 0, y: alto + a.dy, ry: -.3 + .1 * a.giro + (1 - clamp(a.q)) * .7, rz: .035 + (1 - clamp(a.q)) * -.12, s, blur: a.blur, alfa: a.alfa });
    if (hay) tituloPalabras(e, c, p.titulo, 0, -594, 124, t - .5, { paso: .17 });
  } },

  pantallas: { n: 'Compu y celular', dur: 5.5, pose: 3.3, fondo: 'luz', pal: 'mercado', campos: [
    { k: 'titulo', tipo: 'texto', n: 'Título', def: 'Se ve bien\nen *todos lados*', ayuda: 'Déjalo vacío si solo quieres los aparatos.' },
    { k: 'pc', tipo: 'imagen', n: 'Captura de la compu' }, { k: 'cel', tipo: 'imagen', n: 'Captura del celular' }, ...CAMPOS_TIENDA,
  ], usa: () => VERDES, pinta(e, c, p, t, T) {
    const a = llega(e, t, .05, 1200), b = llega(e, t, .4, 1300), y = p.titulo.trim() ? 60 : -40, v = curva.ambos(prog(t, T * .3, T * .4));
    if (t > .05) monitor(e, 'mon', (k, w, h) => { const im = e.img('pc'); im ? captura(k, im, w, h, v) : tiendaPc(k, w, h, p, e, 440 * v); }, { x: -50, y: y - 40 + a.dy, ry: .2 + .08 * a.giro + (1 - clamp(a.q)) * -.6, rz: .008, s: .94, blur: a.blur, alfa: a.alfa });
    if (t > .4) celular(e, 'cel2', (k, w, h) => { const im = e.img('cel'); im ? captura(k, im, w, h, v) : tiendaCel(k, w, h, p, e, { scroll: 260 * v, cuenta: {}, pulso: {}, barra: 0 }); }, { x: 330, y: y + 250 + b.dy, ry: -.3 + .1 * b.giro, rz: .05, s: .58, blur: b.blur, alfa: b.alfa });
    if (p.titulo.trim()) tituloPalabras(e, c, p.titulo, 0, -550, 118, t - .35, { paso: .15 });
  } },

  pago: { n: 'Pago aprobado', dur: 4.6, pose: 3.1, fondo: 'luz', pal: 'cielo', campos: [
    { k: 'tienda', tipo: 'linea', n: 'Negocio', def: 'Frutería La Esquina' }, { k: 'monto', tipo: 'linea', n: 'Monto', def: '$256' },
    { k: 'listo', tipo: 'linea', n: 'Mensaje final', def: '¡Pago aprobado!' }, { k: 'nota', tipo: 'linea', n: 'Detalle', def: 'Tu pedido ya va en camino' },
  ], usa: () => ['#12a565'], pinta(e, c, p, t, T) {
    const a = llega(e, t, .05), ta = T * .28, ok = T * .46, golpe = t > ok ? Math.sin(prog(t, ok, .35) * Math.PI) * .05 : 0;
    if (t < .05) return;
    celular(e, 'cel', (k, w, h) => {
      k.fillStyle = '#f3f5f7'; k.fillRect(0, 0, w, h); k.fillStyle = e.acento; k.fillRect(0, 0, w, 330); const s = sobre(e.acento); barraEstado(k, w, s);
      txt(k, suave, 25, 'Estás pagando en', 34, 124, s); txt(k, mod, 37, p.tienda, 34, 168, s, 'left', w - 68);
      caja(k, 24, 214, w - 48, 190, 26); k.fillStyle = '#fff'; k.fill(); txt(k, suave, 24, 'Total a pagar', 52, 268, '#6d7278'); txt(k, mod, 78, p.monto, 52, 350, '#1b1917', 'left', w - 110);
      ['Tarjeta terminada en 21', 'Dinero en cuenta'].forEach((x, i) => { const y = 434 + i * 108; caja(k, 24, y, w - 48, 92, 22); k.fillStyle = '#fff'; k.fill(); if (!i) { k.lineWidth = 4; k.strokeStyle = e.acento; k.stroke(); } caja(k, 48, y + 28, 52, 36, 8); k.fillStyle = i ? '#d7dce1' : '#26303a'; k.fill(); txt(k, media, 24, x, 118, y + 54, '#1b1917', 'left', 270); k.beginPath(); k.arc(w - 60, y + 46, 13, 0, TAU); k.lineWidth = 3; k.strokeStyle = i ? '#c3c9cf' : e.acento; k.stroke(); if (!i) { k.beginPath(); k.arc(w - 60, y + 46, 7, 0, TAU); k.fillStyle = e.acento; k.fill(); } });
      const by = h - 132; caja(k, 24, by, w - 48, 92, 26); k.fillStyle = t > ta ? mezcla(e.acento, '#ffffff', .25) : e.acento; k.fill();
      if (t > ta) { k.save(); k.translate(w / 2 - 116, by + 46); k.rotate(t * 9); k.beginPath(); k.arc(0, 0, 15, 0, 4.4); k.lineWidth = 5; k.lineCap = 'round'; k.strokeStyle = s; k.stroke(); k.restore(); txt(k, media, 31, 'Procesando…', w / 2 + 22, by + 57, s, 'center'); } else txt(k, media, 31, 'Pagar ' + p.monto, w / 2, by + 57, s, 'center', w - 100);
      toque(k, w / 2, by + 46, t - ta, '#1b1917');
      const v = curva.ambos(prog(t, ok, .42)); if (v > 0) {
        k.beginPath(); k.arc(w / 2, by + 46, v * 1150, 0, TAU); k.fillStyle = '#12a565'; k.fill(); const r = resorte(t - ok - .2, .55);
        if (r > 0) { k.save(); k.translate(w / 2, h * .4); k.scale(r, r); k.beginPath(); k.arc(0, 0, 106, 0, TAU); k.fillStyle = '#fff'; k.fill(); palomita(k, 0, 0, 88, (t - ok - .36) / .3, 21, '#12a565'); k.restore(); }
        [[p.listo, mod, 45, .6, .35], [p.monto, mod, 88, .7, .47], [p.nota, suave, 26, .755, .59]].forEach(([x, f, z, y, d]) => { const q = resorte(t - ok - d, .3); if (q > 0) { k.save(); k.globalAlpha = clamp(q); txt(k, f, z, x, w / 2, h * y + (1 - q) * 50, '#fff', 'center', w - 60); k.restore(); } });
      }
    }, { x: 0, y: a.dy, ry: .24 + .1 * a.giro - (1 - clamp(a.q)) * .7 - .2 * curva.ambos(prog(t, ok, .5)), rz: -.03, s: 1.22 * (1 + golpe), blur: a.blur, alfa: a.alfa });
    if (t > ok) for (const l of [-1, 1]) confeti(e, c, t - ok - .22, { x: l * 250, y: -80, ang: l > 0 ? -.75 : Math.PI + .75, abre: 1.7, fuerza: 1900, n: 48, colores: fiesta(e, '#12a565'), semilla: l + 5, vida: T });
  } },

  chat: { n: 'Mensajes', dur: 5.5, pose: 4.4, fondo: 'puntos', pal: 'mercado', campos: [
    { k: 'mensajes', tipo: 'texto', n: 'Mensajes', def: '¿Tienen aguacate?\n> Sí, llegó hoy bien maduro\n¡Apártame *dos kilos*!\n> Listo, pasa cuando quieras', ayuda: 'Un mensaje por renglón. Empieza con > los tuyos.' },
  ], usa: () => ['#d5f5c8', '#ffffff'], pinta(e, c, p, t, T) {
    const ms = p.mensajes.split('\n').map(s => s.trim()).filter(Boolean).slice(0, 7).map(s => ({ mio: s[0] === '>', s: s.replace(/^>\s*/, '') })); if (!ms.length) return;
    const f = { ...media, lh: 1.24 }, z = 53, an = Math.min(930, e.anchoUtil), hueco = 30; let y = 0;
    for (const m of ms) { m.l = componer(c, m.s, f, z, an * .74); m.w = Math.max(130, m.l.ancho + 84); m.h = m.l.total + 60; m.y = y; y += m.h + hueco; }
    const total = y - hueco, cada = Math.min(1.15, (T - 1.3) / ms.length);
    ms.forEach((m, i) => {
      const ini = .15 + i * cada, espera = m.mio ? 0 : Math.min(.5, cada * .5), q = resorte(t - ini, .45), abre = t > ini + espera; if (q <= 0) return;
      const r = abre && espera ? resorte(t - ini - espera, .45) : 1, w = abre ? lerp(170, m.w, r) : 170, h = abre ? lerp(104, m.h, r) : 104, lado = m.mio ? 1 : -1, x = lado * an / 2, k = m.mio ? '#d5f5c8' : '#ffffff';
      const W = m.mio ? m.w : w, H = m.mio ? m.h : h;
      c.save(); c.translate(x, m.y - total / 2 + m.h); c.rotate((1 - q) * .12 * lado); c.scale(Math.max(0, q), Math.max(0, q));
      sombra(e, c, 'rgba(20,30,20,.22)', 34, 16); caja(c, m.mio ? -W : 0, -H, W, H, 40); c.fillStyle = k; c.fill();
      sinSombra(c); c.beginPath(); c.moveTo(-lado * 46, 0); c.lineTo(lado * 20, 0); c.quadraticCurveTo(-lado * 2, -12, 0, -50); c.lineTo(-lado * 46, -40); c.fill();
      if (!abre) for (let d = 0; d < 3; d++) { c.beginPath(); c.arc(52 + d * 33, -52 - 10 * Math.max(0, Math.sin((t - ini) * 13 - d * .9)), 10, 0, TAU); c.fillStyle = '#9aa39a'; c.fill(); }
      else { c.save(); caja(c, m.mio ? -W : 0, -H, W, H, 40); c.clip(); letra(c, f, m.l.size); c.textAlign = 'left'; c.textBaseline = 'alphabetic'; const bx = m.mio ? -m.w + 42 : 42; for (const o of m.l.palabras) { const x0 = -Math.max(...m.l.palabras.filter(v => v.renglon === o.renglon).map(v => v.x + v.w)); c.fillStyle = o.ac ? (Math.abs(brillo(e.acento) - .92) < .2 ? '#1b1917' : e.acento) : '#1b1f1b'; c.fillText(o.txt, bx + o.x - x0, o.y - m.h / 2); } c.restore(); }
      c.restore();
    });
  } },

  comenta: { n: 'Comenta la palabra', dur: 4.8, pose: 4, fondo: 'luz', campos: [
    { k: 'marca', tipo: 'linea', n: 'Tu marca', def: 'Frutería La Esquina' }, { k: 'giro', tipo: 'linea', n: 'Qué haces', def: 'Fruta y verdura a domicilio' }, { k: 'logo', tipo: 'imagen', n: 'Logo (opcional)' },
    { k: 'titulo', tipo: 'texto', n: 'Pregunta', def: '¿Quieres que te\nllegue *hasta\ntu casa*?' }, { k: 'palabra', tipo: 'linea', n: 'Palabra a comentar', def: 'PEDIDO' }, { k: 'nota', tipo: 'linea', n: 'Instrucción', def: 'Comenta PEDIDO y te paso la lista' },
  ], pinta(e, c, p, t, T) {
    const q0 = resorte(t - .1, .4), hay = p.marca.trim(), im = e.img('logo');
    if (hay && q0 > 0) {
      let z = 48; letra(c, mod, z); const w0 = Math.max(c.measureText(p.marca).width, 0); if (w0 > 640) z *= 640 / w0; letra(c, mod, z); const w1 = c.measureText(p.marca).width; letra(c, suave, 32); const w = Math.max(w1, c.measureText(p.giro).width) + 126;
      c.save(); c.translate(0, -430); c.scale(q0, q0); c.save(); caja(c, -w / 2, -50, 100, 100, 28); c.fillStyle = e.acento; c.fill(); if (im) { c.clip(); const s = Math.max(100 / im.naturalWidth, 100 / im.naturalHeight), a = im.naturalWidth * s, b = im.naturalHeight * s; c.drawImage(im, -w / 2 + 50 - a / 2, -b / 2, a, b); } else txt(c, mod, 62, p.marca.trim()[0].toUpperCase(), -w / 2 + 50, 22, sobre(e.acento), 'center'); c.restore();
      txt(c, mod, z, p.marca, -w / 2 + 126, p.giro ? -4 : 16, e.tinta); txt(c, suave, 32, p.giro, -w / 2 + 126, 40, e.croma ? e.tinta : conAlfa(e.tinta, .66)); c.restore();
    }
    tituloPalabras(e, c, p.titulo, 0, -130, 132, t - .4, { paso: .11 });
    const tb = T * .3, te = T * .4, cada = Math.min(.13, T * .22 / Math.max(1, p.palabra.length)), fin = te + p.palabra.length * cada + .22, q = resorte(t - tb, .42), listo = t > fin, w = Math.min(880, e.anchoUtil), h = 148;
    if (q > 0) {
      const ap = listo ? Math.sin(prog(t, fin, .28) * Math.PI) : 0;
      c.save(); c.translate(0, 220); c.scale(q * (1 + .03 * ap), q * (1 + .03 * ap)); sombra(e, c, 'rgba(60,34,18,.24)', 54, 26); caja(c, -w / 2, -h / 2, w, h, h / 2); c.fillStyle = '#fff'; c.fill(); sinSombra(c); if (listo) { c.lineWidth = 6; c.strokeStyle = e.acento; c.stroke(); }
      c.beginPath(); c.arc(-w / 2 + 76, 0, 43, 0, TAU); c.fillStyle = '#e9e5df'; c.fill(); c.fillStyle = '#aaa39a'; c.beginPath(); c.arc(-w / 2 + 76, -11, 13, 0, TAU); c.fill(); c.beginPath(); c.arc(-w / 2 + 76, 27, 23, Math.PI, 0); c.fill();
      const v = p.palabra.slice(0, Math.max(0, Math.floor((t - te) / cada))), x = -w / 2 + 144; if (v) txt(c, mod, 66, v, x, 23, '#1b1917', 'left', w - 300); else if (t < te) txt(c, suave, 46, 'Agrega un comentario', x, 16, '#a9a29a', 'left', w - 300);
      if (!listo && t > te - .3) { letra(c, mod, 66); const cx = v ? x + Math.min(w - 300, c.measureText(v).width) + 6 : x - 4; if (v || (t * 3) % 1 < .6) { c.fillStyle = e.acento; c.fillRect(cx, -36, 5, 72); } }
      c.beginPath(); c.arc(w / 2 - 76, 0, 50 * (1 + .12 * ap), 0, TAU); c.fillStyle = e.acento; c.fill(); const s = sobre(e.acento);
      if (listo) palomita(c, w / 2 - 76, 0, 42, (t - fin) / .25, 9, s); else { c.beginPath(); c.moveTo(w / 2 - 76, 21); c.lineTo(w / 2 - 76, -20); c.moveTo(w / 2 - 95, -2); c.lineTo(w / 2 - 76, -21); c.lineTo(w / 2 - 57, -2); c.lineWidth = 8; c.lineCap = c.lineJoin = 'round'; c.strokeStyle = s; c.stroke(); }
      c.restore();
    }
    if (listo) tituloPalabras(e, c, p.nota, 0, 366, 47, t - fin - .1, { paso: .035, f: media, color: e.croma ? e.tinta : conAlfa(e.tinta, .74) });
  } },

  confeti: { n: 'Confeti', dur: 3.5, pose: .75, fondo: 'liso', pal: 'fiesta', campos: [
    { k: 'desde', tipo: 'lista', n: 'Sale desde', def: 'lados', ops: [['lados', 'Las esquinas'], ['centro', 'El centro'], ['arriba', 'Arriba']] },
    { k: 'cuanto', tipo: 'rango', n: 'Cantidad', def: 220, min: 40, max: 500, paso: 10 },
  ], pinta(e, c, p, t, T) {
    const X = e.W / e.u / 2, Y = e.H / e.u / 2, col = fiesta(e, e.tinta), g = Math.hypot(X, Y) * 2.6;
    c.translate(0, -e.dy);
    if (p.desde === 'centro') confeti(e, c, t - .05, { x: 0, y: 0, ang: -Math.PI / 2, abre: TAU, fuerza: g, n: p.cuanto, colores: col, vida: T - .6 });
    else if (p.desde === 'arriba') for (let i = 0; i < 6; i++) confeti(e, c, t - .02 - i * .13, { x: lerp(-X, X, (i * 2 % 6 + .5) / 6), y: -Y - 60, ang: Math.PI / 2, abre: 2.2, fuerza: g * .4, n: p.cuanto / 6, colores: col, semilla: i + 2, vida: T - .6 });
    else for (const l of [-1, 1]) confeti(e, c, t - .05, { x: l * (X + 20), y: Y * .55, ang: l > 0 ? -Math.PI + 1.08 : -1.08, abre: .8, fuerza: g * 1.5, n: p.cuanto / 2, colores: col, semilla: l + 9, vida: T - .6 });
  } },
};
/* Título corto de la ruleta, en mayúsculas y con más aire entre letras. */
function titulo(e, c, s) {
  const f = { ...mod, tr: .03, may: true }, m = componer(c, s, f, 74, e.anchoUtil); letra(c, f, m.size); c.textAlign = 'left'; c.textBaseline = 'alphabetic';
  for (const o of m.palabras) { c.fillStyle = o.ac ? e.acento : e.tinta; c.fillText(o.txt, o.x, o.y); }
}
for (const k in G) G[k].grupo = 'graficos';
window.Graficos = G;
})();
