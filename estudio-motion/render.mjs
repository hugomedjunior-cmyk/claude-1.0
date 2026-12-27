#!/usr/bin/env node
/* Render por lote, sin abrir el navegador a mano. Pinta con el mismo motor que la página.
   Uso:  node render.mjs clips.json [carpeta]       MP4 (H.264)
         node render.mjs clips.json [carpeta] --alfa   además, MOV ProRes 4444 con transparencia para los clips en croma
   Necesita Playwright (con Chromium) y ffmpeg. */
import { readFileSync, mkdirSync, existsSync } from 'node:fs';
import { dirname, resolve, join, extname } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { spawn } from 'node:child_process';
import { createRequire } from 'node:module';
import { cpus } from 'node:os';

const aqui = dirname(fileURLToPath(import.meta.url)), args = process.argv.slice(2), alfa = args.includes('--alfa');
const [lista, carpeta = join(aqui, 'listos')] = args.filter(a => !a.startsWith('--'));
if (!lista || !existsSync(lista)) { console.error('Uso: node render.mjs clips.json [carpeta] [--alfa]'); process.exit(1); }
const { chromium } = createRequire(import.meta.url)('playwright');
const clips = JSON.parse(readFileSync(lista, 'utf8')), base = dirname(resolve(lista));
mkdirSync(carpeta, { recursive: true });

const TIPOS = { '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp' };
const enDatos = r => { const a = resolve(base, r), t = TIPOS[extname(a).toLowerCase()]; if (!t) throw new Error('Imagen no admitida: ' + r); return `data:${t};base64,${readFileSync(a).toString('base64')}`; };

const MP4 = ['-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '14', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-movflags', '+faststart'];
const MOV = ['-c:v', 'prores_ks', '-profile:v', '4444', '-pix_fmt', 'yuva444p10le', '-vendor', 'apl0', '-alpha_bits', '16', '-qscale:v', '11'];
function codifica(archivo, fps, op) {
  const f = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'png', '-framerate', String(fps), '-i', '-', ...op, archivo], { stdio: ['pipe', 'inherit', 'inherit'] });
  const fin = new Promise((ok, mal) => f.on('error', mal).on('close', c => (c ? mal(new Error('ffmpeg terminó con error ' + c)) : ok())));
  return { pon: b => new Promise(r => (f.stdin.write(b) ? r() : f.stdin.once('drain', r))), cierra: () => { f.stdin.end(); return fin; } };
}

async function hace(nav, clip) {
  const p = await nav.newPage(); p.on('pageerror', e => { throw e; });
  await p.goto(pathToFileURL(join(aqui, 'index.html')).href);
  const { paleta, imagenes = {}, nombre, ...cfg } = clip, datos = Object.fromEntries(Object.entries(imagenes).map(([k, r]) => [k, enDatos(r)]));
  const info = await p.evaluate(async ({ cfg, paleta, datos }) => {
    await Estudio.preparar();
    const b = Estudio.nuevo(cfg.tpl), c = { ...b, ...cfg, pal: { ...(paleta ? Estudio.colores(paleta) : b.pal), ...cfg.pal }, p: { ...b.p, ...cfg.p } }, imgs = {};
    for (const k in datos) { imgs[k] = new Image(); imgs[k].src = datos[k]; await imgs[k].decode(); }
    const { W, H } = Estudio.FORMATOS[c.formato], cv = document.createElement('canvas'); cv.width = W; cv.height = H;
    window.saca = (i, transparente) => { Estudio.pintar(cv, c, i / c.fps, { imgs, transparente }); return cv.toDataURL('image/png').split(',')[1]; };
    return { n: Estudio.cuadros(c), fps: c.fps, croma: c.fondo === 'croma', nombre: Estudio.nombreArchivo(c) };
  }, { cfg, paleta, datos });
  const salidas = [['.mp4', MP4, false]]; if (alfa && info.croma) salidas.push(['-transparente.mov', MOV, true]);
  for (const [ext, op, transparente] of salidas) {
    const archivo = join(carpeta, (nombre || info.nombre) + ext), v = codifica(archivo, info.fps, op);
    for (let i = 0; i < info.n; i++) await v.pon(Buffer.from(await p.evaluate(([i, x]) => saca(i, x), [i, transparente]), 'base64'));
    await v.cierra(); console.log('listo', archivo);
  }
  await p.close();
}

const nav = await chromium.launch(), cola = [...clips];
try { await Promise.all(Array.from({ length: Math.min(4, Math.max(1, cpus().length - 1), cola.length) }, async () => { while (cola.length) await hace(nav, cola.shift()); })); }
finally { await nav.close(); }
