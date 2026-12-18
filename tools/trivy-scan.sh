#!/usr/bin/env bash
# P12: pemindaian keamanan dengan Trivy.
# Skrip yang SAMA dipanggil oleh .github/workflows/trivy.yml dan di laptop:
#   bash tools/trivy-scan.sh                 (setelah: docker compose build app frontend)
# Hanya CRITICAL dan HIGH. --ignore-unfixed: lubang yang belum punya tambalan tidak dilaporkan,
# karena memang belum bisa diperbaiki hari ini. Risiko yang sengaja diterima ada di .trivyignore
# (beserta alasan dan tanggal kedaluwarsa).
# Keluar dengan kode 1 kalau ada temuan -> job Actions gagal (merah).
set -uo pipefail

# Trivy dijalankan dari image resmi yang dikunci versi + digest (bukan action pihak ketiga
# yang tag-nya bisa dipindah), supaya hasil di Actions dan di laptop sama.
TRIVY_IMAGE="aquasec/trivy:0.77.0@sha256:6c905f47039ccead7e05e9c452b9a880e02d5a410d7eb6b70fa71fd9f7f54a36"
APP_IMAGE="${APP_IMAGE:-uts-pl-24-535439-sv-24228-app:latest}"
FRONTEND_IMAGE="${FRONTEND_IMAGE:-uts-pl-24-535439-sv-24228-frontend:latest}"
FORMAT="${TRIVY_FORMAT:-table}"
OUT="${TRIVY_OUT:-}"

export MSYS_NO_PATHCONV=1   # Git Bash di Windows: jangan ubah path /src menjadi C:/...
cd "$(dirname "$0")/.."
# Git Bash di Windows butuh path gaya C:/... untuk docker -v; di Linux (Actions) cukup pwd biasa
REPO="$(pwd -W 2>/dev/null || pwd)"

trivy() {
  docker run --rm \
    -v /var/run/docker.sock:/var/run/docker.sock \
    -v trivy-cache:/root/.cache \
    -v "$REPO:/src:ro" \
    "$TRIVY_IMAGE" "$@"
}

COMMON=(--severity CRITICAL,HIGH --ignore-unfixed --exit-code 1 --ignorefile /src/.trivyignore --format "$FORMAT")
gagal=0

run() {  # run <nama> <argumen trivy...>
  local name="$1"; shift
  echo "===== Trivy: $name"
  if [ -n "$OUT" ]; then
    trivy "$@" "${COMMON[@]}" > "$OUT/trivy-$name.${FORMAT/table/txt}" || gagal=1
  else
    trivy "$@" "${COMMON[@]}" || gagal=1
  fi
}

# 1) Kode repo: rahasia yang ter-commit, salah konfigurasi Dockerfile, dan dependensi
#    dari composer.lock & package-lock.json
run repo fs --scanners secret,misconfig,vuln \
  --skip-dirs /src/backend/vendor --skip-dirs /src/frontend/node_modules --skip-dirs /src/frontend/dist \
  /src
# 2) Image yang benar-benar dijalankan compose (paket OS + vendor PHP)
run image-app image --scanners vuln "$APP_IMAGE"
run image-frontend image --scanners vuln "$FRONTEND_IMAGE"

if [ "$gagal" -ne 0 ]; then
  echo "Trivy menemukan masalah CRITICAL/HIGH yang sudah ada tambalannya."
fi
exit "$gagal"
