# P12: image backend dikeraskan.
# - Base image dikunci ke versi PERSIS + digest (bukan :latest / 8.2-apache yang bisa berubah isi).
# - Varian kecil: Alpine (± 1/5 ukuran image Debian php:8.2-apache sebelumnya).
# - Proses berjalan sebagai USER non-root "app" (uid 10001), Apache mendengar di port 8080
#   karena user biasa tidak boleh membuka port < 1024.
# - Composer hanya ada di tahap build, tidak ikut ke image akhir.

# ---------- Tahap 1: pasang dependensi PHP dengan Composer ----------
FROM composer:2.9.5@sha256:698d3801b2a622ace460c4743c781282fcbcb733a4cbf8b31c44731e846585e8 AS composer-bin

FROM alpine:3.24.4@sha256:f59abe656b692d901e184be3445e084786602108599d2a51d229c0f5a48c71bf AS base

# Ekstensi PHP 8.3 yang dibutuhkan Laravel 10, driver MySQL, APCu (penghitung /metrics P11),
# Apache + mod_php, dan curl untuk HEALTHCHECK.
# "apk upgrade" memasang tambalan keamanan paket OS yang terbit SETELAH base image dibuat
# (temuan Trivy: busybox, openssl). Versi Alpine tetap terkunci lewat digest di atas.
RUN apk upgrade --no-cache \
    && apk add --no-cache \
        apache2 curl \
        php83 php83-apache2 php83-ctype php83-curl php83-dom php83-fileinfo php83-mbstring \
        php83-openssl php83-pdo php83-pdo_mysql php83-session php83-tokenizer php83-xml \
        php83-xmlwriter php83-simplexml php83-zip php83-pecl-apcu \
    && ln -sf /usr/bin/php83 /usr/bin/php

FROM base AS vendor
RUN apk add --no-cache php83-phar php83-iconv
COPY --from=composer-bin /usr/bin/composer /usr/bin/composer
WORKDIR /build
# composer.json dan composer.lock disalin dulu supaya lapisan ini di-cache selama keduanya tidak berubah
COPY composer.json composer.lock ./
RUN composer install --no-dev --no-scripts --no-autoloader --prefer-dist --no-interaction
COPY . .
RUN composer dump-autoload --optimize --no-dev --no-interaction

# ---------- Tahap 2: image akhir ----------
FROM base

# User non-root khusus aplikasi (tidak punya shell login, tidak punya password)
RUN addgroup -S -g 10001 app && adduser -S -D -H -u 10001 -G app -s /sbin/nologin app

COPY docker/httpd.conf /etc/apache2/httpd.conf
COPY docker/php.ini /etc/php83/conf.d/99-app.ini

WORKDIR /var/www/html

# Kode dan vendor milik root -> tidak bisa diubah oleh proses aplikasi.
# Hanya storage/ dan bootstrap/cache/ yang dimiliki "app", karena Laravel perlu menulis
# cache, sesi, dan view terkompilasi di sana (COPY --chown, bukan menghapus USER).
COPY --from=vendor /build /var/www/html
COPY --from=vendor --chown=app:app /build/storage /var/www/html/storage
COPY --from=vendor --chown=app:app /build/bootstrap/cache /var/www/html/bootstrap/cache

# sed membuang CRLF (kalau file disimpan di Windows) supaya skrip jalan di Linux
RUN sed -i 's/\r$//' docker-entrypoint.sh && chmod 0755 docker-entrypoint.sh \
    && mkdir -p /run/apache2 && chown app:app /run/apache2

USER app

EXPOSE 8080

CMD ["./docker-entrypoint.sh"]
