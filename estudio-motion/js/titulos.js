/* Títulos. Coordenadas: 0,0 es el centro del cuadro y el ancho base es de 1080. */
(() => {
'use strict';
const { TAU, clamp, lerp, prog, curva, resorte, mezcla, conAlfa, brillo, sobre, caja, sombra, sinSombra, letra, fuentes, componer, tituloPalabras } = Motor;

const T = {
  palabras: { n: 'Palabra por palabra', dur: 3, pose: 1.05, fondo: 'luz', campos: [
    { k: 'texto', tipo: 'texto', n: 'Título', def: 'Tu negocio\nen *movimiento*', ayuda: 'Pon *asteriscos* para pintar una palabra con el acento.' },
    { k: 'ritmo', tipo: 'rango', n: 'Ritmo entre palabras', def: .16, min: .06, max: .45, paso: .01, u: 's' },
  ], pinta(e, c, p, t) {
    tituloPalabras(e, c, p.texto, 0, 0, 158, t - .1, { paso: p.ritmo });
  } },

  rebote: { n: 'Título con rebote', dur: 3, pose: 1.25, fondo: 'rayos', pal: 'fiesta', fuente: 'redonda', campos: [
    { k: 'texto', tipo: 'texto', n: 'Título', def: '¡Hoy es\ndía de\n*ofertas*!', ayuda: 'Pon *asteriscos* para pintar una palabra con el acento.' },
    { k: 'elastico', tipo: 'rango', n: 'Elasticidad', def: .65, min: 0, max: 1, paso: .05 },
    { k: 'ritmo', tipo: 'rango', n: 'Ritmo entre palabras', def: .15, min: .05, max: .45, paso: .01, u: 's' },
  ], pinta(e, c, p, t) {
    const m = componer(c, p.texto, e.f, 236, e.anchoUtil);
    letra(c, e.f, m.size); c.textAlign = 'center'; c.textBaseline = 'alphabetic';
    for (const o of m.palabras) {
      const q = t - .08 - o.i * p.ritmo;
      if (q <= 0) continue;
      const s = resorte(q, p.elastico), lado = o.i % 2 ? 1 : -1, vive = Math.sin(t * 2.4 + o.i) * .008;
      c.save(); c.translate(o.x + o.w / 2, o.y - m.size * .34);
      c.rotate(lado * .22 * (1 - s) + vive); c.scale(Math.max(0, s), Math.max(0, s + (1 - s) * .35));
      if (o.ac) {
        const h = m.size * 1.06, w = o.w + m.size * .34;
        c.rotate(-.035); sombra(e, c, 'rgba(0,0,0,.25)', 26, 14); caja(c, -w / 2, -h / 2, w, h, m.size * .24); c.fillStyle = e.acento; c.fill(); sinSombra(c);
        c.fillStyle = sobre(e.acento);
      } else c.fillStyle = e.tinta;
      c.fillText(o.txt, 0, m.size * .34);
      c.restore();
    }
  } },

  letras: { n: 'Letras que caen', dur: 3.2, pose: 1.4, fondo: 'puntos', pal: 'cielo', fuente: 'impacto', campos: [
    { k: 'texto', tipo: 'texto', n: 'Título', def: 'Rebota\n*fuerte*', ayuda: 'Pon *asteriscos* para pintar una palabra con el acento.' },
    { k: 'ritmo', tipo: 'rango', n: 'Ritmo entre letras', def: .055, min: .02, max: .15, paso: .005, u: 's' },
  ], pinta(e, c, p, t) {
    const m = componer(c, p.texto, e.f, 340, e.anchoUtil), cae = e.H / e.u / 2 + m.total;
    letra(c, e.f, m.size); c.textBaseline = 'alphabetic'; c.textAlign = 'left';
    let n = 0;
    for (const o of m.palabras) {
      const l = [...o.txt];
      l.forEach((ch, i) => {
        const q = prog(t, .08 + n++ * p.ritmo, .85);
        if (q <= 0) return;
        const b = curva.pelota(q), x = o.x + c.measureText(l.slice(0, i).join('')).width, w = c.measureText(ch).width;
        /* Aplasta la letra justo en cada bote: 1/2.75, 2/2.75 y 2.5/2.75 de la caída. */
        let ap = 0;
        for (const [g, f] of [[.3636, .32], [.7272, .15], [.909, .07]]) ap = Math.max(ap, f * Math.exp(-Math.pow((q - g) / .035, 2)));
        c.save(); c.translate(x + w / 2, o.y - (1 - b) * cae); c.scale(1 + ap * .7, 1 - ap);
        c.fillStyle = o.ac ? e.acento : e.tinta; c.fillText(ch, -w / 2, 0);
        c.restore();
      });
    }
  } },

  serie: { n: 'Portada de serie', dur: 5, pose: 3.4, y: .1, fondo: 'codigo', pal: 'noche', campos: [
    { k: 'arriba', tipo: 'linea', n: 'Nombre de la serie', def: 'Serie · Creando mi tienda' },
    { k: 'titulo', tipo: 'linea', n: 'Título', def: 'Día' },
    { k: 'numero', tipo: 'linea', n: 'Número', def: '01' },
    { k: 'linea', tipo: 'linea', n: 'Línea que se escribe', def: 'armando la página de pedidos' },
  ], fuente: 'editorial', pinta(e, c, p, t, T) {
    const x = -Math.min(450, e.anchoUtil / 2), an = -x * 2, mono = fuentes.codigo;
    if (e.oscuro) {
      const g = c.createRadialGradient(0, 0, 60, 0, 0, 760), v = prog(t, .3, .6) * .82; g.addColorStop(0, `rgba(7,8,13,${v})`); g.addColorStop(.55, `rgba(7,8,13,${v * .8})`); g.addColorStop(1, 'rgba(7,8,13,0)');
      c.save(); c.translate(-60, -70); c.scale(1, .62); c.fillStyle = g; c.fillRect(-800, -800, 1600, 1600); c.restore();
    }
    c.textAlign = 'left'; c.textBaseline = 'alphabetic';
    const sube = (d, y, pinta) => {
      const q = curva.sale(prog(t, d, .55)); if (q <= 0) return;
      c.save(); if (!e.croma) c.globalAlpha *= q; c.translate(0, y + (1 - q) * 60); pinta(); c.restore();
    };
    let s = 330;
    letra(c, e.f, s);
    const ancho = () => c.measureText(p.titulo + ' ').width + c.measureText(p.numero).width;
    const w0 = ancho(); if (w0 > an) { s *= an / w0; letra(c, e.f, s); }
    const wT = c.measureText(p.titulo + ' ').width;
    sube(.75, -s * .86 - 40, () => { letra(c, { ...mono, tr: .12 }, 29); c.fillStyle = conAlfa(e.tinta, e.croma ? 1 : .68); c.fillText(p.arriba.toUpperCase(), x, 0, an); });
    sube(.6, 0, () => { letra(c, e.f, s); c.fillStyle = e.tinta; c.fillText(p.titulo, x, 0); });
    sube(.72, 0, () => {
      letra(c, e.f, s); c.fillStyle = e.acento;
      if (!e.croma) { const z = 60 + 22 * Math.sin(t * 3); sombra(e, c, conAlfa(e.acento, .65), z); }
      c.fillText(p.numero, x + wT, 0); sinSombra(c);
    });
    const raya = curva.ambos(prog(t, .9, .7));
    c.fillStyle = conAlfa(e.tinta, e.croma ? 1 : .35); c.fillRect(x, 58, an * raya, 2.5);
    /* Terminal: se escribe letra por letra, con pausas naturales, y el cursor parpadea al terminar. */
    const total = p.linea.length, ini = 1.05, dura = Math.min(total * .055, Math.max(.6, T - ini - 1.1)), ya = Math.floor(total * prog(t, ini, dura)), sz = 43;
    letra(c, mono, sz);
    const cw = c.measureText('m').width, caben = Math.max(6, Math.floor(an / cw)), lista = [];
    let r = '> ';
    for (const palabra of p.linea.split(' ')) { if ((r + palabra).length > caben) { lista.push(r); r = ''; } r += palabra + ' '; }
    lista.push(r);
    let quedan = ya + 2, cx = x, cy = 132;
    if (e.croma ? t > .1 : true) {
      c.globalAlpha *= e.croma ? 1 : prog(t, .1, .25);
      lista.forEach((l, i) => {
        if (quedan <= 0 && i) return;
        const v = l.slice(0, Math.max(0, quedan)), y = 132 + i * 62;
        c.fillStyle = e.tinta; c.fillText(v, x, y);
        if (!i) { c.fillStyle = e.acento; c.fillText('>', x, y); }
        cx = x + c.measureText(v).width; cy = y; quedan -= l.length;
      });
      if (ya < total || (t * 1.9) % 1 < .55) { c.fillStyle = e.tinta; c.fillRect(cx + 3, cy - sz * .84, cw * .92, sz * 1.08); }
    }
  } },

  pastilla: { n: 'Etiqueta', dur: 2.4, pose: 1.1, fondo: 'formas', campos: [
    { k: 'texto', tipo: 'linea', n: 'Texto', def: '¡Oferta!' },
    { k: 'sub', tipo: 'linea', n: 'Renglón chico (opcional)', def: 'Solo este fin de semana' },
    { k: 'giro', tipo: 'rango', n: 'Inclinación', def: -4, min: -15, max: 15, paso: 1, u: '°' },
  ], pinta(e, c, p, t) {
    const s = resorte(t - .06, .6), s2 = resorte(t - .42, .4), osc = brillo(e.tinta) > .6 ? mezcla(e.fondo, '#000000', .25) : e.tinta;
    if (t < .06) return;
    let z = 190; const f = e.f; letra(c, f, z);
    const txt = f.may ? p.texto.toUpperCase() : p.texto, w0 = c.measureText(txt).width, lim = e.anchoUtil - 130;
    if (w0 > lim) { z *= lim / w0; letra(c, f, z); }
    const w = c.measureText(txt).width + z * .72, h = z * 1.42, y = p.sub ? -50 : 0;
    c.save(); c.translate(0, y); c.rotate((p.giro + (1 - s) * -14) * Math.PI / 180); c.scale(Math.max(0, s), Math.max(0, s));
    sombra(e, c, 'rgba(20,12,8,.38)', 50, 26); caja(c, -w / 2, -h / 2, w, h, h / 2); c.fillStyle = osc; c.fill(); sinSombra(c);
    c.save(); caja(c, -w / 2, -h / 2, w, h, h / 2); c.clip();
    const b = lerp(-w, w, prog(t, .7, .7)); c.fillStyle = 'rgba(255,255,255,.13)';
    c.beginPath(); c.moveTo(b - 60, h); c.lineTo(b + 60, -h); c.lineTo(b + 170, -h); c.lineTo(b + 50, h); c.fill(); c.restore();
    c.textAlign = 'center'; c.textBaseline = 'alphabetic'; c.fillStyle = Math.abs(brillo(e.acento) - brillo(osc)) < .16 ? sobre(osc) : e.acento; letra(c, f, z); c.fillText(txt, 0, z * .35);
    c.restore();
    if (p.sub && t > .42) {
      letra(c, fuentes.moderna, 48, 700); let zs = 48; const ws0 = c.measureText(p.sub).width; if (ws0 > lim) { zs *= lim / ws0; letra(c, fuentes.moderna, zs, 700); }
      const ws = c.measureText(p.sub).width + 74;
      c.save(); c.translate(0, y + h / 2 + 52); c.rotate(p.giro * Math.PI / 180); c.scale(Math.max(0, s2), Math.max(0, s2));
      sombra(e, c, 'rgba(20,12,8,.25)', 24, 12); caja(c, -ws / 2, -46, ws, 92, 46); c.fillStyle = e.acento; c.fill(); sinSombra(c);
      c.fillStyle = sobre(e.acento); c.textAlign = 'center'; c.fillText(p.sub, 0, zs * .35); c.restore();
    }
  } },

  rotulo: { n: 'Rótulo con nombre', dur: 3.5, pose: 1.4, y: .24, fondo: 'ondas', pal: 'mercado', campos: [
    { k: 'nombre', tipo: 'linea', n: 'Nombre', def: 'Frutería La Esquina' },
    { k: 'sub', tipo: 'linea', n: 'Descripción', def: 'Fruta fresca todos los días' },
    { k: 'logo', tipo: 'imagen', n: 'Logo (opcional)' },
  ], pinta(e, c, p, t) {
    const s = resorte(t - .08, -.4, .7), s2 = resorte(t - .3, .55), lim = Math.min(940, e.anchoUtil); if (t < .08) return;
    const osc = brillo(e.tinta) > .6 ? mezcla(e.fondo, '#000000', .3) : e.tinta;
    let a = 76, b = 44; letra(c, e.f, a); const w1 = c.measureText(p.nombre).width; if (w1 > lim - 250) { a *= (lim - 250) / w1; }
    letra(c, fuentes.moderna, b, 500); const w2 = c.measureText(p.sub).width; if (w2 > lim - 250) b *= (lim - 250) / w2;
    letra(c, e.f, a); const n1 = c.measureText(p.nombre).width; letra(c, fuentes.moderna, b, 500); const n2 = c.measureText(p.sub).width;
    const w = Math.max(n1, n2) + 250, h = 200, fuera = e.W / e.u / 2 + w;
    c.save(); c.translate(-(1 - s) * fuera, 0); c.rotate(-.045 + (1 - s) * -.1);
    sombra(e, c, 'rgba(15,10,6,.36)', 56, 28); caja(c, -w / 2, -h / 2, w, h, 44); c.fillStyle = osc; c.fill(); sinSombra(c);
    c.save(); c.translate(-w / 2 + 102, 0); c.scale(Math.max(0, s2), Math.max(0, s2)); c.rotate((1 - s2) * -1.4);
    caja(c, -62, -62, 124, 124, 34); c.fillStyle = e.acento; c.fill();
    const im = e.img('logo');
    if (im) { c.clip(); const q = Math.max(124 / im.naturalWidth, 124 / im.naturalHeight); c.drawImage(im, -im.naturalWidth * q / 2, -im.naturalHeight * q / 2, im.naturalWidth * q, im.naturalHeight * q); }
    else { c.fillStyle = sobre(e.acento); c.textAlign = 'center'; c.textBaseline = 'alphabetic'; letra(c, e.f, 80); c.fillText((p.nombre.trim()[0] || '★').toUpperCase(), 0, 29); }
    c.restore();
    c.textAlign = 'left'; c.textBaseline = 'alphabetic'; c.beginPath(); c.rect(-w / 2, -h / 2, w, h); c.clip();
    const q1 = resorte(t - .34, .2), q2 = resorte(t - .46, .2);
    c.fillStyle = sobre(osc); letra(c, e.f, a); c.fillText(p.nombre, -w / 2 + 196, 2 + (1 - q1) * 140);
    c.fillStyle = conAlfa(sobre(osc), .72); if (e.croma) c.fillStyle = mezcla(osc, sobre(osc), .72); letra(c, fuentes.moderna, b, 500); c.fillText(p.sub, -w / 2 + 196, 62 + (1 - q2) * 140);
    c.restore();
  } },
};
for (const k in T) T[k].grupo = 'titulos';
window.Titulos = T;
})();
