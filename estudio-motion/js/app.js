/* Interfaz: galería, controles, vista previa y clips listos. */
{
'use strict';
const { FORMATOS, PALETAS, PLANTILLAS, colores, nuevo, pintar, colorCroma, nombreArchivo } = Estudio;
const $ = id => document.getElementById(id), CLAVE = 'estudio-motion-1';
const hazlo = (tag, at = {}, ...hijos) => {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(at)) {
    if (k.startsWith('on')) el.addEventListener(k.slice(2), v);
    else if (k === 'style') el.style.cssText = v;
    else if (k in el && k !== 'list') el[k] = v;
    else el.setAttribute(k, v);
  }
  el.append(...hijos.filter(h => h != null)); return el;
};
const pulsado = (b, si) => b.setAttribute('aria-pressed', String(!!si));
const GRUPOS = { titulos: 'Títulos', graficos: 'Gráficos', fondos: 'Fondos' };

const enClaude = !!window.claude?.use;
let S = { tpl: 'ruleta', cfgs: {}, tab: 'graficos' };
const imagenes = {}, urls = [], minis = {};
let t = 0, corre = !matchMedia('(prefers-reduced-motion:reduce)').matches, antes = 0, calidad = 1, lento = 0, trabajo = null;

const cfg = () => (S.cfgs[S.tpl] ??= nuevo(S.tpl));
const imgs = tpl => imagenes[tpl] || {};
const plantilla = () => PLANTILLAS[S.tpl];

/* ---------- guardar lo que se va editando ---------- */
let reloj;
const guarda = () => { clearTimeout(reloj); reloj = setTimeout(() => { try { localStorage.setItem(CLAVE, JSON.stringify(S)); } catch { /* sin almacenamiento */ } }, 300); };
function recupera(d) {
  if (!d || typeof d !== 'object') return;
  const cfgs = {};
  for (const [id, c] of Object.entries(d.cfgs || {})) {
    if (!PLANTILLAS[id]) continue;
    const b = nuevo(id); cfgs[id] = { ...b, ...c, tpl: id, pal: { ...b.pal, ...c.pal }, p: { ...b.p, ...c.p } };
    if (!FORMATOS[cfgs[id].formato]) cfgs[id].formato = 'vertical';
    if (cfgs[id].fondo !== 'croma' && !Fondos[cfgs[id].fondo]) cfgs[id].fondo = b.fondo;
  }
  S = { tpl: PLANTILLAS[d.tpl] ? d.tpl : 'ruleta', tab: GRUPOS[d.tab] ? d.tab : 'graficos', cfgs };
}

/* ---------- vista previa ---------- */
const vista = $('vista'), marco = $('marco'), hoja = $('hoja');
function acomoda() {
  const { W, H } = FORMATOS[cfg().formato], w = marco.clientWidth, h = marco.clientHeight, s = Math.min(w / W, h / H);
  if (!(s > 0)) return;
  hoja.style.width = W * s + 'px'; hoja.style.height = H * s + 'px';
  const px = Math.min(W, Math.round(W * s * Math.min(2, devicePixelRatio || 1) * calidad)), py = Math.round(px * H / W);
  if (vista.width !== px || vista.height !== py) { vista.width = px; vista.height = py; }
  cuadro();
}
function cuadro() {
  const c = cfg(); if (!vista.width) return;
  pintar(vista, c, Math.min(t, c.dur - .001), { imgs: imgs(S.tpl) });
  const b = $('tiempo'); b.max = c.dur; b.value = t; b.style.setProperty('--v', t / c.dur * 100 + '%');
  $('reloj').textContent = `${t.toFixed(1)} / ${c.dur.toFixed(1)} s`;
}
function anima(ahora) {
  requestAnimationFrame(anima);
  const dt = Math.min(.1, (ahora - antes) / 1000); antes = ahora;
  if (!corre || trabajo || document.hidden) return;
  t += dt; if (t >= cfg().dur) t = 0;
  const a = performance.now(); cuadro(); lento = lento * .92 + (performance.now() - a) * .08;
  if (lento > 22 && calidad > .5) { calidad *= .8; lento = 0; acomoda(); }
}
function marcha(si) { corre = si; $('icono').setAttribute('d', si ? 'M4 2h4v14H4zM10 2h4v14h-4z' : 'M4 2l12 7-12 7z'); $('play').ariaLabel = si ? 'Pausar' : 'Reproducir'; }
const cambio = () => { guarda(); if (!corre) cuadro(); pronto(); };
let pendiente; const pronto = () => { clearTimeout(pendiente); pendiente = setTimeout(() => mini(S.tpl), 250); };

/* ---------- galería ---------- */
function mini(id) {
  const cv = minis[id]; if (!cv) return;
  const c = { ...(S.cfgs[id] || nuevo(id)), formato: 'vertical' };
  pintar(cv, c, Math.min(PLANTILLAS[id].pose * Math.max(1, c.dur / PLANTILLAS[id].dur), c.dur - .5), { imgs: imgs(id) });
}
function galeria() {
  $('tabs').replaceChildren(...Object.entries(GRUPOS).map(([g, n]) => { const b = hazlo('button', { type: 'button', textContent: n, onclick: () => { S.tab = g; guarda(); galeria(); } }); pulsado(b, g === S.tab); return b; }));
  for (const k in minis) delete minis[k];
  $('minis').replaceChildren(...Object.entries(PLANTILLAS).filter(([, p]) => p.grupo === S.tab).map(([id, p]) => {
    const cv = hazlo('canvas', { width: 216, height: 384 }); minis[id] = cv;
    const b = hazlo('button', { type: 'button', className: 'mini', onclick: () => elige(id) }, cv, p.n); pulsado(b, id === S.tpl); b.dataset.id = id; return b;
  }));
  Object.keys(minis).forEach((id, i) => setTimeout(() => mini(id), i * 12));
}
function elige(id) {
  S.tpl = id; t = 0; guarda(); marcha(corre); if (!corre) t = Math.min(plantilla().pose, cfg().dur);
  document.querySelectorAll('.mini').forEach(b => pulsado(b, b.dataset.id === id));
  controles(); acomoda();
}

/* ---------- controles ---------- */
const cabeza = (texto, ...extra) => hazlo('div', {}, hazlo('h2', { textContent: texto }), ...extra);
const fmt = (v, d) => (d.pct ? Math.round(v * 100) + ' %' : (d.paso < 1 ? Number(v).toFixed(d.paso < .1 ? 2 : 1) : v) + (d.u ? (d.u === '°' ? '°' : ' ' + d.u) : ''));
function rango(d, v, pon) {
  const o = hazlo('output', { textContent: fmt(v, d) }), id = 'c-' + d.k, pinta = i => i.style.setProperty('--v', (i.value - d.min) / (d.max - d.min) * 100 + '%');
  const i = hazlo('input', { type: 'range', id, min: d.min, max: d.max, step: d.paso, oninput: () => { o.textContent = fmt(+i.value, d); pinta(i); pon(+i.value); } }); i.value = v; pinta(i);
  return hazlo('div', { className: 'campo' }, hazlo('label', { htmlFor: id }, d.n, o), i);
}
function lista(d, v, ops, pon) {
  const id = 'c-' + d.k, s = hazlo('select', { id, onchange: () => pon(s.value) }, ...ops.map(([a, b]) => hazlo('option', { value: a, textContent: b }))); s.value = v;
  return hazlo('div', { className: 'campo' }, hazlo('label', { htmlFor: id, textContent: d.n }), s, d.ayuda ? hazlo('small', { textContent: d.ayuda }) : null);
}
function si(d, v, pon) { const i = hazlo('input', { type: 'checkbox', id: 'c-' + d.k, checked: v, onchange: () => pon(i.checked) }); return hazlo('label', { className: 'si' }, i, d.n); }
function botones(ops, v, pon) { const g = hazlo('div', { className: 'ops' }, ...ops.map(([id, ...h]) => { const b = hazlo('button', { type: 'button', onclick: () => { [...g.children].forEach(x => pulsado(x, x === b)); pon(id); } }, ...h); pulsado(b, id === v); return b; })); return g; }

function campo(d) {
  const p = cfg().p, pon = v => { p[d.k] = v; cambio(); };
  if (d.tipo === 'rango') return rango(d, p[d.k], pon);
  if (d.tipo === 'si') return si(d, p[d.k], pon);
  if (d.tipo === 'lista') return lista(d, p[d.k], d.ops, pon);
  if (d.tipo === 'gana') return lista(d, String(p.gana), p.opciones.split('\n').map(s => s.trim()).filter(Boolean).slice(0, 12).map((s, i) => [String(i), s]), v => pon(+v));
  if (d.tipo === 'imagen') return campoImagen(d);
  const id = 'c-' + d.k, el = hazlo(d.tipo === 'texto' ? 'textarea' : 'input', { id, oninput: () => {
    pon(el.value);
    if (d.k === 'opciones') { const s = $('c-gana'), v = s.value; s.replaceChildren(...p.opciones.split('\n').map(x => x.trim()).filter(Boolean).slice(0, 12).map((x, i) => hazlo('option', { value: String(i), textContent: x }))); s.value = v; if (s.selectedIndex < 0) { s.selectedIndex = 0; p.gana = 0; } }
  } });
  if (d.tipo === 'texto') el.rows = Math.min(6, Math.max(2, String(p[d.k]).split('\n').length)); else el.type = 'text';
  el.value = p[d.k];
  return hazlo('div', { className: 'campo' }, hazlo('label', { htmlFor: id, textContent: d.n }), el, d.ayuda ? hazlo('small', { textContent: d.ayuda }) : null);
}
function campoImagen(d) {
  const tpl = S.tpl, ya = imgs(tpl)[d.k], nombre = hazlo('span', { textContent: ya ? ya.nombre : 'Elegir imagen' });
  const i = hazlo('input', { type: 'file', id: 'c-' + d.k, accept: 'image/*', onchange: async () => {
    const f = i.files[0]; if (!f) return;
    const im = new Image(); im.src = URL.createObjectURL(f);
    try { await im.decode(); } catch { avisa('Esa imagen no se pudo abrir. Prueba con JPG, PNG o WebP.'); return; }
    im.nombre = f.name; (imagenes[tpl] ??= {})[d.k] = im; cambio(); controles();
  } });
  return hazlo('div', { className: 'campo' }, hazlo('span', { textContent: d.n }), hazlo('div', { className: 'img' }, hazlo('label', {}, i, nombre), ya ? hazlo('button', { type: 'button', className: 'borde', textContent: 'Quitar', onclick: () => { delete imagenes[tpl][d.k]; cambio(); controles(); } }) : null), d.ayuda ? hazlo('small', { textContent: d.ayuda }) : null);
}

function controles() {
  const c = cfg(), P = plantilla();
  const usaFuente = ['texto', 'nombre', 'numero'].some(k => k in c.p);
  $('contenido').replaceChildren(
    cabeza(P.n, hazlo('button', { type: 'button', className: 'liga', textContent: 'Restablecer', onclick: () => { S.cfgs[S.tpl] = nuevo(S.tpl); delete imagenes[S.tpl]; controles(); acomoda(); cambio(); } })),
    ...P.campos.map(campo),
    ...(usaFuente ? [lista({ k: 'fuente', n: 'Tipo de letra' }, c.fuente, Object.entries(Motor.fuentes).map(([k, f]) => [k, f.n]), v => { c.fuente = v; cambio(); })] : []),
    ...(P.esFondo ? [rango({ k: 'fuerza', n: 'Intensidad', min: 0, max: 1, paso: .05, pct: true }, c.fuerza, v => { c.fuerza = v; cambio(); })] : [
      rango({ k: 'tam', n: 'Tamaño', min: .4, max: 1.8, paso: .05, pct: true }, c.tam, v => { c.tam = v; cambio(); }),
      rango({ k: 'y', n: 'Altura en el cuadro', min: -40, max: 40, paso: 1, u: '%' }, Math.round(-c.y * 100), v => { c.y = -v / 100; cambio(); }),
      si({ k: 'salida', n: 'Animar la salida al final' }, c.salida, v => { c.salida = v; cambio(); }),
    ]));

  $('ggfondo').hidden = !!P.esFondo;
  if (!P.esFondo) {
    const nota = hazlo('small', { style: 'font-size:14px;color:var(--suave)' }), det = hazlo('div', { style: 'display:grid;gap:14px' });
    const pinta = () => {
      if (c.fondo === 'croma') {
        const k = colorCroma(c); nota.textContent = `Sale sobre ${k.nombre} liso, sin sombras ni desenfoques, para que CapCut lo recorte limpio con “Croma” y quede encima de tu video.`;
        det.replaceChildren(lista({ k: 'croma', n: 'Color a recortar' }, c.croma, [['auto', `Automático (${colorCroma({ ...c, croma: 'auto' }).nombre})`], ['verde', 'Verde'], ['azul', 'Azul'], ['magenta', 'Magenta']], v => { c.croma = v; cambio(); pinta(); }));
      } else { nota.textContent = ''; det.replaceChildren(...(c.fondo === 'liso' ? [] : [rango({ k: 'fuerza', n: 'Intensidad del fondo', min: 0, max: 1, paso: .05, pct: true }, c.fuerza, v => { c.fuerza = v; cambio(); })])); }
      nota.hidden = !nota.textContent; pasos();
    };
    $('ggfondo').replaceChildren(cabeza('Fondo'), botones([['croma', 'Sin fondo (croma)'], ...Object.entries(Fondos).map(([k, f]) => [k, f.n])], c.fondo, v => { c.fondo = v; pinta(); cambio(); }), nota, det); pinta();
  }

  const tintas = () => ['fondo', 'tinta', 'acento', 'extra'].map(k => hazlo('label', {}, hazlo('input', { type: 'color', id: 'c-pal-' + k, value: c.pal[k], oninput: ev => { c.pal[k] = ev.target.value; cambio(); } }), { fondo: 'Fondo', tinta: 'Texto', acento: 'Acento', extra: 'Apoyo' }[k]));
  const caj = hazlo('div', { className: 'tintas' }, ...tintas());
  const act = Object.keys(PALETAS).find(k => ['fondo', 'tinta', 'acento', 'extra'].every(q => PALETAS[k][q] === c.pal[q]));
  $('ggcolor').replaceChildren(
    cabeza('Colores', hazlo('button', { type: 'button', className: 'liga', textContent: 'Usar en todas', onclick: () => { for (const id in PLANTILLAS) (S.cfgs[id] ??= nuevo(id)).pal = { ...c.pal }; guarda(); galeria(); avisa('Listo: todas las plantillas usan estos colores.'); } })),
    botones(Object.entries(PALETAS).map(([k, p]) => [k, hazlo('i', {}, ...['fondo', 'tinta', 'acento', 'extra'].map(q => hazlo('b', { style: 'background:' + p[q] }))), p.n]), act, v => { c.pal = colores(v); caj.replaceChildren(...tintas()); cambio(); }), caj);

  $('ggformato').replaceChildren(cabeza('Formato'),
    botones(Object.entries(FORMATOS).map(([k, f]) => [k, `${f.r} ${f.n}`]), c.formato, v => { c.formato = v; $('zonas').hidden = v !== 'vertical' || $('verzonas').ariaPressed !== 'true'; guarda(); acomoda(); }),
    rango({ k: 'dur', n: 'Duración', min: P.dur > 4.5 ? 3 : 1.5, max: 15, paso: .5, u: 's' }, c.dur, v => { c.dur = v; if (t > v) t = 0; cambio(); }),
    lista({ k: 'fps', n: 'Cuadros por segundo' }, String(c.fps), [['30', '30, lo normal en CapCut'], ['60', '60, más suave y más pesado']], v => { c.fps = +v; guarda(); }));
  pasos();
}
function pasos() {
  const c = cfg(), P = plantilla(), l = [!enClaude && matchMedia('(pointer:fine)').matches ? 'Exporta aquí. Luego toca Guardar, o arrastra la tarjeta del clip a una carpeta.' : 'Exporta aquí y guarda el clip en tu dispositivo.'];
  if (P.esFondo) l.push('En CapCut agrégalo como video principal, debajo de lo demás.', 'Para que dure más, duplícalo: el final empata con el inicio y no se nota el corte.');
  else if (c.fondo === 'croma') l.push('En CapCut abre tu video y toca Superposición, luego Agregar superposición, y elige el clip.', `Con el clip seleccionado busca Croma (dentro de Quitar fondo o Recorte, según tu versión), toca el ${colorCroma(c).nombre} con el selector y sube la intensidad hasta que desaparezca.`, 'Acomódalo y ajusta la duración en la línea de tiempo.');
  else l.push('En CapCut agrégalo a la línea de tiempo como cualquier video.', '¿Lo quieres encima de otro video? Cambia el fondo a “Sin fondo (croma)” antes de exportar.');
  $('pasos').replaceChildren(...l.map(x => hazlo('li', { textContent: x })));
}

/* ---------- exportar y guardar ---------- */
const descargas = enClaude ? window.claude.use('downloads').catch(() => null) : null;
const avisa = s => { $('aviso').textContent = s; };
const peso = n => (n / 1048576 >= 1 ? (n / 1048576).toFixed(1) + ' MB' : Math.max(1, Math.round(n / 1024)) + ' KB');
const FALLAS = {
  declined: 'No se guardó. Cuando quieras, vuelve a tocar Guardar.', rate_limited: 'Hay otra descarga pendiente. Espera unos segundos y vuelve a intentar.',
  too_large: 'El clip pesa demasiado para guardarlo desde aquí. Baja la duración o usa 30 cuadros.', host_unavailable: 'Esta versión de la app no puede guardar archivos. Abre el estudio en Chrome y expórtalo ahí.',
};
async function guardar(k) {
  if (!enClaude) { hazlo('a', { href: k.url, download: k.nombre }).click(); avisa('Guardado en Descargas.'); return; }
  const d = await descargas;
  if (!d) { avisa('Aquí no se pueden guardar archivos. Abre el estudio en Chrome y expórtalo ahí.'); return; }
  try { await d.save({ filename: k.nombre, data: k.blob }); avisa('Clip guardado. Ya lo puedes agregar en CapCut.'); } catch (x) { avisa(FALLAS[x?.code] || 'No se pudo guardar. Intenta otra vez.'); }
}
function agrega(blob, nombre, detalle) {
  const k = { blob, nombre, url: URL.createObjectURL(blob) }, video = blob.type.startsWith('video'); urls.push(k.url);
  const archivo = new File([blob], nombre, { type: blob.type }); let comparte = false; try { comparte = !enClaude && navigator.canShare?.({ files: [archivo] }); } catch { /* sin compartir */ }
  const el = hazlo('article', { className: 'clip' },
    video ? hazlo('video', { src: k.url, muted: true, loop: true, autoplay: true, playsInline: true, controls: false }) : hazlo('img', { src: k.url, alt: '' }),
    hazlo('p', {}, hazlo('b', { textContent: nombre }), `${detalle}, ${peso(blob.size)}`),
    hazlo('div', {}, hazlo('button', { type: 'button', className: 'g', textContent: 'Guardar', onclick: () => guardar(k) }),
      comparte ? hazlo('button', { type: 'button', className: 'borde', textContent: 'Compartir', onclick: () => navigator.share({ files: [archivo] }).catch(() => {}) }) : null,
      hazlo('button', { type: 'button', textContent: 'Quitar', onclick: () => { URL.revokeObjectURL(k.url); el.remove(); $('vacio').hidden = !!$('clips').children.length; } })));
  /* En la compu, Chrome deja arrastrar la tarjeta hacia una carpeta o hacia CapCut. */
  if (!enClaude) { el.draggable = true; el.addEventListener('dragstart', ev => { ev.dataTransfer.effectAllowed = 'copy'; ev.dataTransfer.setData('DownloadURL', `${blob.type}:${nombre}:${k.url}`); }); }
  $('clips').prepend(el); $('vacio').hidden = true; return el;
}
async function exporta() {
  const c = structuredClone(cfg()), im = { ...imgs(S.tpl) }, b = $('exportar'), et = b.firstChild; trabajo = new AbortController();
  b.disabled = $('png').disabled = true; $('cancelar').hidden = false; avisa('');
  try {
    const f = FORMATOS[c.formato], blob = await Exportar.aMP4(c, { imgs: im, senal: trabajo.signal, avance: p => { b.style.setProperty('--p', p); et.textContent = `Exportando ${Math.round(p * 100)} %`; } });
    const el = agrega(blob, nombreArchivo(c) + '.mp4', `${f.W} × ${f.H}, ${c.dur} s, ${c.fps} cuadros`); avisa('Clip listo. Tócalo en “Guardar”.');
    el.scrollIntoView({ block: 'center', behavior: 'smooth' });
  } catch (x) {
    avisa(x.codigo === 'cancelado' ? 'Exportación cancelada.' : x.codigo === 'sin-codec' ? 'Este navegador no puede crear MP4. Ábrelo en Chrome, Edge o Safari actualizados.' : 'La exportación falló: ' + x.message + '. Prueba con 30 cuadros o menos duración.');
  } finally { trabajo = null; b.disabled = $('png').disabled = false; $('cancelar').hidden = true; b.style.setProperty('--p', 0); et.textContent = 'Exportar MP4'; }
}

/* ---------- arranque ---------- */
$('play').onclick = () => { marcha(!corre); };
$('tiempo').oninput = ev => { marcha(false); t = Math.min(+ev.target.value, cfg().dur - .001); cuadro(); };
$('verzonas').onclick = ev => { const v = ev.target.ariaPressed !== 'true'; pulsado(ev.target, v); $('zonas').hidden = !v || cfg().formato !== 'vertical'; if (v) avisa(cfg().formato === 'vertical' ? 'En rosa: donde Instagram y TikTok ponen sus botones. No sale en el video.' : 'Las zonas solo aplican al formato 9:16.'); else avisa(''); };
$('exportar').onclick = exporta; $('cancelar').onclick = () => trabajo?.abort();
$('png').onclick = async () => { const c = cfg(), f = FORMATOS[c.formato], b = await Exportar.aPNG(c, t, imgs(S.tpl)); agrega(b, nombreArchivo(c).replace(/-croma-\w+$/, '-transparente') + '.png', `${f.W} × ${f.H}, imagen`).scrollIntoView({ block: 'center', behavior: 'smooth' }); avisa('Imagen lista con el cuadro que se ve ahora.'); };
addEventListener('keydown', ev => { if (ev.code === 'Space' && !/INPUT|TEXTAREA|SELECT|BUTTON/.test(ev.target.tagName)) { ev.preventDefault(); marcha(!corre); } });

const arranca = async d => {
  let l = null; try { l = JSON.parse(localStorage.getItem(CLAVE)); } catch { /* sin almacenamiento */ }
  recupera(d?.S || l);
  controles(); marcha(corre); if (!corre) t = plantilla().pose;
  new ResizeObserver(acomoda).observe(marco); acomoda();
  try { await Estudio.preparar(); } catch { /* se queda la letra del sistema */ }
  galeria(); acomoda(); requestAnimationFrame(x => { antes = x; anima(x); });
};
window.claude?.hot?.snapshot?.(() => ({ S }));
if (window.claude?.hot?.ready) window.claude.hot.ready(arranca); else arranca(window.claude?.hot?.data ?? {});
}
