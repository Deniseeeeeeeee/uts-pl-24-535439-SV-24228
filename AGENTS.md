# AGENTS.md — aturan untuk AI/agent yang ikut mengerjakan repo ini

- Baca `PRD.md`, `erd.md`, `openapi.yaml`, dan `plan.md` sebelum menulis kode.
- Kerjakan **satu langkah plan.md per commit**, pesan commit diawali `P11b langkah N:`.
- Tes ditulis dan di-commit **sebelum** kodenya. **Jangan pernah** mengubah atau
  melonggarkan tes supaya hijau; yang diubah adalah kode.
- Aturan yang bisa ditegakkan database (unique, foreign key, NOT NULL) wajib ada di migrasi.
- Jangan menulis password, token, email, atau nama pengguna ke log. Pakai
  `App\Support\LogContext::actor()` (hanya user id dan IP).
- Jangan commit `.env`. Rahasia baru masuk `.env.example` sebagai placeholder.
- Tes backend: `cd backend && php artisan test` (SQLite in-memory). Aplikasi utuh:
  `docker compose up -d --build`, frontend di http://localhost:8080, API lewat http://localhost:8080/api
  (P12: port 8000 ditutup; app hanya bisa dicapai lewat Nginx frontend).
- Password admin seed ada di `.env` (`SEED_ADMIN_PASSWORD`), jangan pernah ditulis di kode, README, atau skrip.
