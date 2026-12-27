/* Junta fondo + plantilla y pinta un cuadro. Lo usan la vista previa, el exportador y render.mjs. */
(() => {
'use strict';
const { TAU, prog, curva, brillo, elegirCroma, lienzo, hayFiltro, fuentes, cargarFuentes } = Motor;

const FORMATOS = {
  vertical: { n: 'Reel, TikTok, Short', r: '9:16', W: 1080, H: 1920 },
  post: { n: 'Publicación', r: '4:5', W: 1080, H: 1350 },
  cuadrado: { n: 'Cuadrado', r: '1:1', W: 1080, H: 1080 },
  horizontal: { n: 'YouTube', r: '16:9', W: 1920, H: 1080 },
};
const PALETAS = {
  naranja: { n: 'Naranja', fondo: '#f5f0e9', tinta: '#1d1a19', acento: '#f0531c', extra: '#f2a53a' },
  noche: { n: 'Noche', fondo: '#0d0f16', tinta: '#f6f3ee', acento: '#ff5a1f', extra: '#8b6cff' },
  fiesta: { n: 'Fiesta', fondo: '#ffe14d', tinta: '#2a0f45', acento: '#f0147a', extra: '#17b8c4' },
  mercado: { n: 'Mercado', fondo: '#f2f6e4', tinta: '#17331f', acento: '#e2392e', extra: '#5fae3b' },
  cielo: { n: 'Cielo', fondo: '#e2f2fb', tinta: '#0b2540', acento: '#1577e6', extra: '#ff8a3c' },
  uva: { n: 'Uva', fondo: '#f4ecff', tinta: '#24123f', acento: '#7a2ff2', extra: '#ff6bb0' },
};

const PLANTILLAS = { ...Titulos, ...Graficos };
for (const k in Fondos) if (k !== 'liso') PLANTILLAS['fondo-' + k] = { n: Fondos[k].n, grupo: 'fondos', esFondo: true, dur: 6, pose: 1.2, fondo: k, campos: [], pal: { mezcla: 'uva', ondas: 'cielo', rayos: 'fiesta', puntos: 'uva', formas: 'mercado', codigo: 'noche' }[k] };

const colores = id => { const { n, ...c } = PALETAS[id]; return c; };
function nuevo(tpl) {
  const P = PLANTILLAS[tpl];
  if (!P) throw new Error(`No existe la plantilla "${tpl}". Hay: ${Object.keys(PLANTILLAS).join(', ')}`);
  return {
    tpl, formato: 'vertical', dur: P.dur, fps: 30, fondo: P.fondo, fuerza: P.esFondo ? .75 : .3, croma: 'auto',
    fuente: P.fuente || 'moderna', tam: 1, y: P.y || 0, salida: !P.esFondo && tpl !== 'confeti',
    pal: colores(P.pal || 'naranja'), p: Object.fromEntries(P.campos.filter(c => c.tipo !== 'imagen').map(c => [c.k, c.def])),
  };
}

function colorCroma(cfg) {
  if (cfg.croma !== 'auto') return { verde: { nombre: 'verde', hex: '#00ff00' }, azul: { nombre: 'azul', hex: '#0000ff' }, magenta: { nombre: 'magenta', hex: '#ff00ff' } }[cfg.croma];
  const P = PLANTILLAS[cfg.tpl], { tinta, acento, extra } = cfg.pal;
  return elegirCroma([tinta, acento, extra, ...(P.usa ? P.usa(cfg.pal) : [])]);
}

/* transparente: sin fondo y con alfa real (para PNG y MOV); si no, 'croma' pinta el color a recortar. */
function pintar(cv, cfg, t, { imgs = {}, transparente = false } = {}) {
  const P = PLANTILLAS[cfg.tpl], { W, H } = FORMATOS[cfg.formato], k = cv.width / W, T = cfg.dur, c = cv.getContext('2d');
  const croma = cfg.fondo === 'croma' && !P.esFondo, col = { ...cfg.pal };
  c.setTransform(k, 0, 0, k, 0, 0); c.globalAlpha = 1; c.shadowColor = 'transparent'; c.shadowBlur = 0; c.clearRect(0, 0, W, H);
  if (hayFiltro) c.filter = 'none';
  if (croma) { if (!transparente) { c.fillStyle = colorCroma(cfg).hex; c.fillRect(0, 0, W, H); } }
  else {
    const F = Fondos[cfg.fondo], giro = t / T * Math.max(1, Math.round(T / 7));
    c.save(); F.pinta({ c, W, H, col, fz: cfg.fuerza, a: giro * TAU, giro }); c.restore();
    if (F.oscuro && brillo(col.tinta) < .5) col.tinta = '#f6f3ee';
  }
  if (P.esFondo) return;

  const u = Math.min(W / 1080, H / (P.alto || 1500)) * cfg.tam, dy = cfg.y * H;
  const e = { ...col, c, W, H, k, u, croma: croma && !transparente, clave: croma && !transparente ? colorCroma(cfg).hex : null, f: fuentes[cfg.fuente] || fuentes.moderna, anchoUtil: W / u * .87, dy: dy / u, oscuro: !croma && Fondos[cfg.fondo].oscuro, img: n => imgs[n] || null };
  const dibuja = x => { x.save(); x.translate(W / 2, H / 2 + dy); x.scale(u, u); e.c = x; P.pinta(e, x, cfg.p, Math.max(0, t), T); x.restore(); };
  const sale = cfg.salida ? prog(t, T - .42, .36) : 0;
  if (!sale) dibuja(c);
  else if (sale >= 1) return;
  else if (e.croma) {
    const z = Math.max(0, 1 - curva.entraAtras(sale));
    c.save(); c.translate(W / 2, H / 2 + dy); c.scale(z, z); c.translate(-W / 2, -H / 2 - dy); dibuja(c); c.restore();
  } else {
    const l = lienzo('salida', cv.width, cv.height), x = l.getContext('2d'), z = 1 + .05 * sale;
    x.setTransform(k, 0, 0, k, 0, 0); dibuja(x);
    c.save(); c.globalAlpha = 1 - curva.ambos(sale); if (hayFiltro) c.filter = `blur(${(22 * sale * k).toFixed(1)}px)`;
    c.translate(W / 2, H / 2); c.scale(z, z); c.drawImage(l, -W / 2, -H / 2, W, H); c.restore();
  }
}

const cuadros = cfg => Math.max(1, Math.round(cfg.dur * cfg.fps));
const limpio = s => s.normalize('NFD').replace(/[^\w\s-]/g, '').trim().toLowerCase().replace(/[\s_]+/g, '-').slice(0, 32).replace(/-+$/, '');
function nombreArchivo(cfg) {
  const p = cfg.p, texto = p.texto || p.titulo || p.nombre || p.listo || p.mensajes || '', cr = cfg.fondo === 'croma' ? '-croma-' + colorCroma(cfg).nombre : '';
  return [limpio(PLANTILLAS[cfg.tpl].n), limpio(texto)].filter(Boolean).join('-') + '-' + FORMATOS[cfg.formato].r.replace(':', 'x') + cr;
}

window.Estudio = { FORMATOS, PALETAS, PLANTILLAS, colores, nuevo, pintar, colorCroma, cuadros, nombreArchivo, preparar: cargarFuentes };
})();
