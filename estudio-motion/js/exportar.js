/* Exporta a MP4 (H.264) dentro del navegador, cuadro por cuadro: no graba la pantalla, así que no se salta cuadros. */
(() => {
'use strict';
const pausa = () => new Promise(r => { const m = new MessageChannel(); m.port1.onmessage = r; m.port2.postMessage(0); });

async function elegirCodec(W, H, fps, bitrate) {
  if (!('VideoEncoder' in window)) return null;
  const nivel = W * H * fps > 1920 * 1088 * 31 ? '2a' : '28';
  for (const codec of [`avc1.6400${nivel}`, `avc1.4d00${nivel}`, `avc1.4200${nivel}`, 'avc1.640033', 'avc1.42e033']) {
    const cfg = { codec, width: W, height: H, framerate: fps, bitrate, bitrateMode: 'variable', latencyMode: 'quality', avc: { format: 'avc' } };
    try { if ((await VideoEncoder.isConfigSupported(cfg)).supported) return cfg; } catch { /* siguiente perfil */ }
  }
  return null;
}

/* RGB a YUV 4:2:0 en BT.709 de rango limitado, que es lo que esperan los editores.
   Si se deja al navegador, algunos equipos guardan rango completo y el clip se ve lavado o muy contrastado. */
function aI420(px, bgr, W, H, out) {
  const r = bgr ? 2 : 0, b = bgr ? 0 : 2, fila = W * 4, cw = W >> 1; let y = 0, u = W * H, v = u + (u >> 2);
  for (let i = 0; i < fila * H; i += 4) out[y++] = (1048576 + 11966 * px[i + r] + 40254 * px[i + 1] + 4064 * px[i + b] + 32768) >> 16;
  for (let j = 0; j < H; j += 2) for (let i = 0, p = j * fila; i < cw; i++, p += 8) {
    const q = p + fila, R = px[p + r] + px[p + 4 + r] + px[q + r] + px[q + 4 + r], G = px[p + 1] + px[p + 5] + px[q + 1] + px[q + 5], B = px[p + b] + px[p + 4 + b] + px[q + b] + px[q + 4 + b];
    out[u++] = (33554432 - 6596 * R - 22189 * G + 28785 * B + 131072) >> 18;
    out[v++] = (33554432 + 28784 * R - 26145 * G - 2639 * B + 131072) >> 18;
  }
}
const BT709 = { matrix: 'bt709', primaries: 'bt709', transfer: 'bt709', fullRange: false };

async function aMP4(cfg, { imgs, avance = () => {}, senal } = {}) {
  const { W, H } = Estudio.FORMATOS[cfg.formato], { fps } = cfg, n = Estudio.cuadros(cfg);
  const conf = await elegirCodec(W, H, fps, Math.round(W * H * fps * (cfg.fondo === 'croma' ? .24 : .18)));
  if (!conf) throw Object.assign(new Error('sin H.264'), { codigo: 'sin-codec' });
  const cv = document.createElement('canvas'); cv.width = W; cv.height = H;
  const target = new Mp4Muxer.ArrayBufferTarget();
  const mux = new Mp4Muxer.Muxer({ target, video: { codec: 'avc', width: W, height: H, frameRate: fps }, fastStart: 'in-memory' });
  let falla = null, px = null, yuv = null, directo = false;
  /* Cuadro ya convertido; si el equipo no deja leer los pixeles, se manda el lienzo tal cual. */
  const cuadro = async i => {
    const tiempo = { timestamp: Math.round(i * 1e6 / fps), duration: Math.round(1e6 / fps) }, f = new VideoFrame(cv, tiempo);
    if (directo || !/^(RGB|BGR)[AX]$/.test(f.format)) return f;
    try {
      px ??= new Uint8Array(f.allocationSize()); yuv ??= new Uint8Array(W * H * 1.5);
      const [plano] = await f.copyTo(px); if (plano.stride !== W * 4 || plano.offset) throw 0;
      aI420(px, f.format[0] === 'B', W, H, yuv); f.close();
      return new VideoFrame(yuv, { ...tiempo, format: 'I420', codedWidth: W, codedHeight: H, colorSpace: BT709 });
    } catch { directo = true; return f; }
  };
  const enc = new VideoEncoder({ output: (ch, meta) => mux.addVideoChunk(ch, meta), error: x => { falla = x; } });
  enc.configure(conf);
  try {
    for (let i = 0; i < n; i++) {
      if (senal?.aborted) throw Object.assign(new Error('cancelado'), { codigo: 'cancelado' });
      if (falla) throw falla;
      Estudio.pintar(cv, cfg, i / fps, { imgs });
      const f = await cuadro(i);
      enc.encode(f, { keyFrame: i % fps === 0 }); f.close();
      avance((i + 1) / n);
      do await pausa(); while (enc.encodeQueueSize > 4 && !falla);
    }
    await enc.flush(); if (falla) throw falla;
  } finally { if (enc.state !== 'closed') enc.close(); }
  mux.finalize();
  return new Blob([target.buffer], { type: 'video/mp4' });
}

/* PNG del cuadro actual. Con fondo de croma sale transparente de verdad. */
function aPNG(cfg, t, imgs) {
  const { W, H } = Estudio.FORMATOS[cfg.formato], cv = document.createElement('canvas'); cv.width = W; cv.height = H;
  Estudio.pintar(cv, cfg, t, { imgs, transparente: true });
  return new Promise(r => cv.toBlob(r, 'image/png'));
}
window.Exportar = { aMP4, aPNG, elegirCodec };
})();
