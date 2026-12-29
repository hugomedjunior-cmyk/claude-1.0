#!/bin/bash
# armar.sh SALIDA.mp4 : tramos en paralelo + sonido a -14.5 LUFS. Pide PROD, P3D, HIELO y MINIAM (ver LEEME.md).
# Con TRAMOS=carpeta guarda los tramos y la siguiente vez solo rehace los que falten (tardan unos 6 minutos en total).
set -euo pipefail
aqui="$(cd "$(dirname "$0")" && pwd)"; tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT; export PYTHONDONTWRITEBYTECODE=1
T="${TRAMOS:-$tmp}"; mkdir -p "$T"; T="$(cd "$T" && pwd)"
python3 "$aqui/sonido.py" "$tmp/a.wav" > "$tmp/sonido.log" & s=$!
seq 0 64 1087 | xargs -P "${NUCLEOS:-4}" -I{} sh -c 'f="$1/$(printf %04d {})"; [ -s "$f.mp4" ] || { python3 "$0/reata.py" tramo "$f.tmp.mp4" {} $(({}+64)) 2>>"$2/avisos.log" && mv "$f.tmp.mp4" "$f.mp4"; }' "$aqui" "$T" "$tmp"
wait $s; for f in "$T"/[0-9][0-9][0-9][0-9].mp4; do echo "file '$f'"; done > "$tmp/lista.txt"
m=$(ffmpeg -hide_banner -nostats -i "$tmp/a.wav" -af loudnorm=I=-14.5:TP=-1.6:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p' | python3 -c 'import json,sys; d=json.load(sys.stdin); print(":".join(f"{a}={d[b]}" for a,b in (("measured_I","input_i"),("measured_TP","input_tp"),("measured_LRA","input_lra"),("measured_thresh","input_thresh"),("offset","target_offset"))))')
ffmpeg -v error -y -f concat -safe 0 -i "$tmp/lista.txt" -i "$tmp/a.wav" -map 0:v -map 1:a -c:v copy -af "loudnorm=I=-14.5:TP=-1.6:LRA=11:$m:linear=true,aresample=48000" -c:a aac -b:a 224k -movflags +faststart "$1"
