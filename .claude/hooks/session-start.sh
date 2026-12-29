#!/bin/bash
# Instala las librerías de Python del repositorio al abrir una sesión de Claude Code en la nube.
set -euo pipefail

# En tu propia computadora no hace nada
if [ "${CLAUDE_CODE_REMOTE:-}" != "true" ]; then
  exit 0
fi

cd "${CLAUDE_PROJECT_DIR:-.}"

# skia-python (letras de cinetic-studio) necesita estas librerías del sistema
faltan=()
for p in libegl1 libgl1; do
  dpkg -s "$p" >/dev/null 2>&1 || faltan+=("$p")
done
if [ ${#faltan[@]} -gt 0 ]; then
  apt-get update -qq >/dev/null
  DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends "${faltan[@]}" >/dev/null
fi

# La huella vive junto a los paquetes: si la máquina es nueva, desaparece con ellos y se instala otra vez
hashes="$(python3 -I -c 'import sysconfig; print(sysconfig.get_path("purelib"))')/.session-start-claude-1.0.sha256"
if ! sha256sum --check --status "$hashes" 2>/dev/null; then
  # Se borra primero, para que una instalación fallida se repita la próxima vez
  rm -f "$hashes"
  python3 -m pip install --quiet --disable-pip-version-check --root-user-action=ignore -r requirements.txt
  sha256sum .claude/hooks/session-start.sh requirements.txt > "$hashes" || rm -f "$hashes"
fi
