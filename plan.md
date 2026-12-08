# Plan — Watchlist "Tonton Nanti"

Spesifikasi: [PRD.md](PRD.md), [erd.md](erd.md), [openapi.yaml](openapi.yaml).
Setiap langkah = **satu commit** dengan awalan `P11b langkah N:`. Cek riwayat dengan
`git log --oneline --grep "P11b langkah"`.

Perintah tes dijalankan dari folder `backend/`.

## Langkah 1 — Dokumen spesifikasi
- **Isi:** `PRD.md`, `erd.md`, `openapi.yaml`, `plan.md`, `AGENTS.md`, dan skrip pemeriksa
  `tools/cek-openapi.php`. Belum ada kode aplikasi.
- **Selesai jika:** kelima dokumen ada di root repo, `php tools/cek-openapi.php` mencetak
  `OK` (YAML valid, semua `$ref` ditemukan, tiap operasi punya response 2xx dan 4xx), dan
  PRD punya ≥3 acceptance criteria dengan kode HTTP yang pasti.
- **Gagal jika:** ada file di `backend/` atau `frontend/` yang ikut ter-commit di langkah ini.

## Langkah 2 — Bentuk data: migrasi + model
- **Isi:** migrasi `create_watchlist_items_table` (FK cascade, `NOT NULL`,
  `UNIQUE(user_id, movie_id)`), model `WatchlistItem`, relasi `User::watchlistItems()`,
  dan `tests/Feature/WatchlistSchemaTest.php` yang menguji aturan di level database.
- **Selesai jika:** `php artisan test --filter=WatchlistSchemaTest` hijau (insert ganda
  ditolak database, `movie_id` NULL ditolak, hapus film/pengguna ikut menghapus item), dan
  `docker compose exec app php artisan migrate` berhasil di MySQL.
- **Gagal jika:** salah satu aturan di atas hanya dicek di PHP, bukan di database.

## Langkah 3 — Tes API ditulis lebih dulu (merah)
- **Isi:** hanya `tests/Feature/WatchlistTest.php` untuk AC1–AC11. Belum ada route atau
  controller.
- **Selesai jika:** `php artisan test --filter=WatchlistTest` **gagal** (endpoint belum ada,
  404), sementara `php artisan test --exclude-group=watchlist-api` tetap hijau.
- **Gagal jika:** tes sudah hijau di langkah ini (berarti tes tidak menguji apa-apa).

## Langkah 4 — Endpoint API (hijau)
- **Isi:** route `GET/POST /api/watchlist` dan `DELETE /api/watchlist/{movie_id}`, serta
  `WatchlistController` (cek duplikat → 409, cek batas 5 di dalam transaksi + kunci baris
  user → 422, log terstruktur tanpa data pribadi).
- **Selesai jika:** `php artisan test` hijau seluruhnya **dan**
  `git diff "HEAD~1" HEAD -- backend/tests` kosong (tes langkah 3 tidak diubah sama sekali).
- **Gagal jika:** ada perubahan pada file tes, atau ada tes yang di-skip.

## Langkah 5 — Frontend
- **Isi:** tombol "Tonton nanti" / "Di watchlist" di setiap kartu film dan panel
  "Watchlist saya (n/5)" di `MoviesView.vue`; error 409/422 ditampilkan dari pesan server.
- **Selesai jika:** `npm run build` sukses, dan setelah `docker compose up -d --build`
  di http://localhost:8080: menambah film membuat panel bertambah, menghapus dari panel
  membuat tombol kembali "Tonton nanti", dan film ke-6 memunculkan notifikasi
  "Watchlist penuh…".
- **Gagal jika:** frontend memblokir film ke-6 sendiri tanpa memanggil API (aturan harus
  datang dari server).

## Langkah 6 — Bukti dan laporan
- **Isi:** screenshot tes merah/hijau, `git log`, fitur berjalan, dan laporan
  `laporan/p11b/P11b_535439_DeniseAditya.pdf`.
- **Selesai jika:** PDF memuat semua bagian yang diminta, termasuk satu usulan AI yang
  ditolak beserta penggantinya, dan `git log` cocok dengan langkah 1–6.
