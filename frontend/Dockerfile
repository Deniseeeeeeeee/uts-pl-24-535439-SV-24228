# P12: image frontend dikeraskan.
# - Semua base image dikunci ke versi persis + digest.
# - Image akhir: Alpine kecil + Nginx yang berjalan sebagai user "nginx" (bukan root)
#   dan mendengar di port 8080.

# Tahap 1: build aplikasi Vue dengan Node.js (tahap ini dibuang, tidak ikut ke image akhir)
FROM node:22.24.0-alpine3.24@sha256:c61d3350ca158f233d0089b94230c2225bbad04cf25d7c7b9f7dd1a113ff8a75 AS build

WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci

COPY . .

# Alamat API dimasukkan saat build (variabel VITE_ ikut tertanam di hasil build,
# jadi JANGAN pernah memasukkan rahasia lewat VITE_*)
ARG VITE_API_URL=http://localhost:8080/api
ENV VITE_API_URL=$VITE_API_URL

RUN npm run build

# Tahap 2: sajikan hasil build dengan Nginx non-root.
# Hanya folder dist yang disalin, jadi node_modules dan kode sumber tidak ikut.
# Memakai Alpine + paket nginx dari Alpine (bukan nginx-unprivileged): Trivy menemukan 4 CVE CRITICAL
# di nginx 1.30.6 milik image nginx-unprivileged yang belum punya rilis baru, sedangkan Alpine
# sudah menyediakan nginx versi tambalan.
FROM alpine:3.24.4@sha256:f59abe656b692d901e184be3445e084786602108599d2a51d229c0f5a48c71bf

# "apk upgrade" memasang tambalan keamanan paket OS yang terbit setelah base image dibuat.
# Paket nginx membuat user sistem "nginx" (tanpa shell login).
RUN apk upgrade --no-cache     && apk add --no-cache nginx     && rm -f /etc/nginx/http.d/default.conf

# File disalin milik root dan hanya bisa DIBACA oleh nginx -> konten tidak bisa diubah dari dalam container
COPY nginx-main.conf /etc/nginx/nginx.conf
COPY nginx.conf /etc/nginx/http.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html

USER nginx

# Port > 1024 karena proses bukan root
EXPOSE 8080

# -e: log error awal langsung ke stderr (sebelum nginx.conf terbaca)
CMD ["nginx", "-e", "/dev/stderr", "-g", "daemon off;"]
