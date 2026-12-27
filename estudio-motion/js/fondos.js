/* Fondos animados. Todos cierran en bucle exacto: el último cuadro empata con el primero,
   así que en CapCut se pueden duplicar uno tras otro sin que se note el corte. */
(() => {
'use strict';
const { TAU, clamp, lerp, azar, mezcla, conAlfa, caja, letra } = Motor;

function mancha(c, x, y, r, color, a) {
  const g = c.createRadialGradient(x, y, 0, x, y, r);
  for (let i = 0; i <= 6; i++) { const q = i / 6; g.addColorStop(q, conAlfa(color, a * Math.pow(Math.cos(q * Math.PI / 2), 2))); }
  c.fillStyle = g; c.fillRect(x - r, y - r, r * 2, r * 2);
}

const F = {
  luz: { n: 'Luz suave', pinta({ c, W, H, col, fz, a }) {
    c.fillStyle = col.fondo; c.fillRect(0, 0, W, H);
    const M = Math.max(W, H);
    mancha(c, W * (.9 + .12 * Math.cos(a)), H * (.12 + .06 * Math.sin(a)), M * .5, col.acento, .12 + .4 * fz);
    mancha(c, W * (.12 + .16 * Math.sin(a + 1)), H * (.55 + .1 * Math.cos(a)), M * .46, col.extra, .1 + .4 * fz);
    mancha(c, W * (.7 + .2 * Math.sin(a + 3)), H * (.92 + .06 * Math.cos(a + 2)), M * .42, mezcla(col.acento, col.extra, .5), .08 + .34 * fz);
    const p = 54;
    c.fillStyle = col.tinta;
    for (let y = p / 2; y < H; y += p) for (let x = p / 2; x < W; x += p) {
      const o = .5 + .5 * Math.sin((x + y) / 260 - a);
      c.globalAlpha = .04 + .13 * o; c.beginPath(); c.arc(x, y, 1.8 + 1.4 * o, 0, TAU); c.fill();
    }
    c.globalAlpha = 1;
  } },

  mezcla: { n: 'Color líquido', pinta({ c, W, H, col, fz, a }) {
    c.fillStyle = mezcla(col.fondo, col.acento, .3 + .7 * fz); c.fillRect(0, 0, W, H);
    const M = Math.max(W, H), q = .5 + .5 * fz, claro = k => mezcla(col.acento, '#ffffff', k);
    [[claro(.45), .9, .2, .7, 1.7], [mezcla(col.acento, '#000000', .22), .15, .6, .62, 3.1], [claro(.3), .75, .95, .6, 4.4], [col.extra, .1, .06, .5, 0], [col.extra, .95, .72, .36, 5.3]]
      .forEach(([k, x, y, r, f], i) => mancha(c, W * (x + .22 * Math.sin(a + f)), H * (y + .14 * Math.cos(a * (i % 2 ? 1 : -1) + f)), M * r, k, q));
  } },

  ondas: { n: 'Ondas', pinta({ c, W, H, col, fz, a }) {
    c.fillStyle = col.fondo; c.fillRect(0, 0, W, H);
    const n = 5;
    for (let i = 0; i < n; i++) {
      const q = i / (n - 1), base = H * lerp(.58 - .16 * fz, .92, q), amp = H * (.05 - .018 * q);
      const tono = i === 2 ? col.extra : mezcla(col.fondo, col.acento, [.2, .42, 0, .74, 1][i]);
      c.beginPath(); c.moveTo(0, H);
      for (let x = 0; x <= W + 12; x += 12) {
        const v = x / W * TAU;
        c.lineTo(x, base + amp * Math.sin(v * 1 + a * (i % 2 ? 1 : -1) + i * 1.3) + amp * .5 * Math.sin(v * 2 + a * 2 + i));
      }
      c.lineTo(W, H); c.closePath(); c.fillStyle = tono; c.fill();
    }
  } },

  rayos: { n: 'Rayos', pinta({ c, W, H, col, fz, a, giro }) {
    const n = 14, R = Math.hypot(W, H), claro = mezcla(col.fondo, col.acento, .08 + .7 * fz), gira = giro * TAU / n * 2;
    c.fillStyle = col.fondo; c.fillRect(0, 0, W, H);
    c.save(); c.translate(W / 2, H / 2); c.rotate(gira); c.fillStyle = claro;
    for (let i = 0; i < n; i++) { const g = i * TAU / n; c.beginPath(); c.moveTo(0, 0); c.lineTo(Math.cos(g) * R, Math.sin(g) * R); c.lineTo(Math.cos(g + TAU / n / 2) * R, Math.sin(g + TAU / n / 2) * R); c.fill(); }
    c.restore();
    mancha(c, W / 2, H / 2, Math.max(W, H) * (.42 + .03 * Math.sin(a)), col.fondo, .75);
  } },

  puntos: { n: 'Puntos en ola', pinta({ c, W, H, col, fz, a }) {
    c.fillStyle = col.fondo; c.fillRect(0, 0, W, H);
    const p = 60, ox = (W % p) / 2, oy = (H % p) / 2;
    for (let y = oy; y <= H; y += p) for (let x = ox; x <= W; x += p) {
      const d = Math.hypot(x - W * .5, (y - H * .5) * .8), o = .5 + .5 * Math.sin(d / 170 - a * 2);
      /* De arriba a abajo cambia de color punto por punto, sin mezclar tonos (así no se ensucian). */
      c.fillStyle = Math.abs(Math.sin(x * 12.9898 + y * 78.233) * 43758.5453) % 1 < clamp((y / H - .2) / .6) ? col.extra : col.acento; c.globalAlpha = .18 + .75 * fz * (.3 + .7 * o);
      c.beginPath(); c.arc(x, y, 3 + 21 * o * (.45 + .55 * fz), 0, TAU); c.fill();
    }
    c.globalAlpha = 1;
  } },

  formas: { n: 'Formas flotando', pinta({ c, W, H, col, fz, a }) {
    c.fillStyle = col.fondo; c.fillRect(0, 0, W, H);
    const r = azar(21), nx = W > H ? 6 : 4, ny = W > H ? 4 : 6, tonos = [col.acento, col.extra, col.tinta, mezcla(col.acento, col.extra, .5)];
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
      const x = (i + .2 + r() * .6) / nx * W, y = (j + .2 + r() * .6) / ny * H, f = r() * TAU, s = 34 + r() * 46, tipo = (r() * 5) | 0, k = tonos[(r() * 4) | 0], v = r() < .5 ? 1 : -1;
      const pul = 1 + .16 * Math.sin(a * 2 + f);
      c.save(); c.translate(x + 26 * Math.sin(a + f), y + 58 * Math.sin(a * v + f * 2)); c.rotate(v * (f + .7 * Math.sin(a + f))); c.scale(pul, 2 - pul);
      c.globalAlpha = .22 + .78 * fz; c.fillStyle = c.strokeStyle = k; c.lineWidth = s * .26; c.lineCap = c.lineJoin = 'round'; c.beginPath();
      if (tipo === 0) { c.arc(0, 0, s * .62, 0, TAU); c.fill(); }
      else if (tipo === 1) { c.arc(0, 0, s * .6, 0, TAU); c.stroke(); }
      else if (tipo === 2) { c.moveTo(-s * .6, 0); c.lineTo(s * .6, 0); c.moveTo(0, -s * .6); c.lineTo(0, s * .6); c.stroke(); }
      else if (tipo === 3) { for (let q = -10; q <= 10; q++) c.lineTo(q / 10 * s * 1.1, Math.sin(q / 10 * TAU) * s * .32); c.stroke(); }
      else { caja(c, -s * .55, -s * .55, s * 1.1, s * 1.1, s * .26); c.fill(); }
      c.restore();
    }
  } },

  codigo: { n: 'Pantalla de código', oscuro: true, pinta({ c, W, H, col, fz, a }) {
    c.fillStyle = '#07080d'; c.fillRect(0, 0, W, H);
    c.save(); c.translate(W * .54, H * .42); c.rotate(-.085 + .012 * Math.sin(a)); c.scale(1.5 + .035 * Math.cos(a), 1.5 + .035 * Math.cos(a));
    c.translate(-W * .36 + 14 * Math.sin(a), -H * .34 + 22 * Math.cos(a));
    letra(c, { f: 'JetBrains Mono', w: 500, tr: 0 }, 25); c.textBaseline = 'alphabetic'; c.textAlign = 'left';
    const tono = { k: '#c678dd', f: '#61afef', s: '#98c379', n: '#d19a66', t: '#abb2bf', c: '#5c6370' };
    const filas = Math.ceil(H * .82 / 42), luz = (filas * .5 + filas * .36 * Math.sin(a));
    for (let j = 0; j < filas; j++) {
      const l = CODIGO[j % CODIGO.length], cerca = Math.exp(-Math.pow((j - luz) / 7, 2));
      let x = 64;
      c.globalAlpha = .16 + .14 * fz; c.fillStyle = tono.c; c.fillText(String(j + 1).padStart(3), 0, j * 42);
      for (const [q, s] of l) { c.globalAlpha = Math.min(1, .4 + .24 * fz + .4 * cerca); c.fillStyle = tono[q]; c.fillText(s, x, j * 42); x += s.length * 15.05; }
    }
    c.restore(); c.globalAlpha = 1;
    mancha(c, W * (.78 + .1 * Math.sin(a)), H * .2, Math.max(W, H) * .45, col.acento, .1 + .16 * fz);
    const g = c.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, 'rgba(7,8,13,.4)'); g.addColorStop(.22, 'rgba(7,8,13,.05)'); g.addColorStop(.44, `rgba(7,8,13,${.82 - .5 * fz})`); g.addColorStop(1, 'rgba(7,8,13,.96)');
    c.fillStyle = g; c.fillRect(0, 0, W, H);
  } },

  liso: { n: 'Color liso', pinta({ c, W, H, col }) { c.fillStyle = col.fondo; c.fillRect(0, 0, W, H); } },
};

const CODIGO = [
  [['k', 'function '], ['f', 'abrirTienda'], ['t', '(productos) {']],
  [['t', '  '], ['k', 'const '], ['t', 'pedido = '], ['k', 'new '], ['f', 'Map'], ['t', '();']],
  [['t', '  '], ['k', 'let '], ['t', 'total = '], ['n', '0'], ['t', ';']],
  [],
  [['c', '  // cada toque suma al pedido']],
  [['t', '  productos.'], ['f', 'forEach'], ['t', '(p => {']],
  [['t', '    '], ['k', 'const '], ['t', 'boton = '], ['f', 'crear'], ['t', '('], ['s', "'button'"], ['t', ', p.nombre);']],
  [['t', '    boton.'], ['f', 'addEventListener'], ['t', '('], ['s', "'click'"], ['t', ', () => {']],
  [['t', '      pedido.'], ['f', 'set'], ['t', '(p.id, (pedido.'], ['f', 'get'], ['t', '(p.id) ?? '], ['n', '0'], ['t', ') + '], ['n', '1'], ['t', ');']],
  [['t', '      total += p.precio;']],
  [['t', '      '], ['f', 'pintar'], ['t', '(pedido, total);']],
  [['t', '    });']],
  [['t', '    lista.'], ['f', 'append'], ['t', '(boton);']],
  [['t', '  });']],
  [],
  [['t', '  '], ['k', 'return '], ['t', '{ pedido, total };']],
  [['t', '}']],
  [],
  [['k', 'async function '], ['f', 'enviar'], ['t', '(pedido) {']],
  [['t', '  '], ['k', 'const '], ['t', 'r = '], ['k', 'await '], ['f', 'fetch'], ['t', '('], ['s', "'/pedidos'"], ['t', ', {']],
  [['t', '    method: '], ['s', "'POST'"], ['t', ',']],
  [['t', '    body: JSON.'], ['f', 'stringify'], ['t', '([...pedido]),']],
  [['t', '  });']],
  [['t', '  '], ['k', 'if '], ['t', '(!r.ok) '], ['k', 'throw new '], ['f', 'Error'], ['t', '('], ['s', "'sin conexión'"], ['t', ');']],
  [['t', '  '], ['f', 'confeti'], ['t', '({ n: '], ['n', '90'], ['t', ', rebote: '], ['n', '0.6'], ['t', ' });']],
  [['t', '}']],
  [],
];

window.Fondos = F;
})();
