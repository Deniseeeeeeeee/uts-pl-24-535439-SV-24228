# ERD — Watchlist

```mermaid
erDiagram
    users ||--o{ watchlist_items : "punya (0..5)"
    movies ||--o{ watchlist_items : "ditandai di"

    users {
        bigint id PK
        string name
        string email UK
        string password
    }
    movies {
        bigint id PK
        string title
        string director
        string genre
        smallint release_year
        decimal rating
    }
    watchlist_items {
        bigint id PK
        bigint user_id FK "NOT NULL, ON DELETE CASCADE"
        bigint movie_id FK "NOT NULL, ON DELETE CASCADE"
        timestamp created_at "waktu film ditambahkan"
        timestamp updated_at
    }
```

## Tabel baru: `watchlist_items`

| Kolom        | Tipe            | Null? | Aturan |
|--------------|-----------------|-------|--------|
| `id`         | bigint unsigned | tidak | primary key, auto increment |
| `user_id`    | bigint unsigned | tidak | FK → `users.id`, `ON DELETE CASCADE` |
| `movie_id`   | bigint unsigned | tidak | FK → `movies.id`, `ON DELETE CASCADE` |
| `created_at` | timestamp       | ya    | dipakai sebagai "ditambahkan pada" |
| `updated_at` | timestamp       | ya    | standar Laravel |

Constraint tambahan: **`UNIQUE (user_id, movie_id)`**, sehingga satu film hanya bisa
masuk sekali ke watchlist seorang pengguna.

## Relasi

- `users` 1 — N `watchlist_items`: satu pengguna punya 0 sampai 5 item.
- `movies` 1 — N `watchlist_items`: satu film bisa ada di watchlist banyak pengguna.
- Secara konsep, `watchlist_items` adalah tabel penghubung many-to-many antara
  `users` dan `movies`.

## Aturan mana ditegakkan di mana

| Aturan | Ditegakkan oleh | Alasan |
|--------|-----------------|--------|
| Film dan pengguna wajib ada | Database: FK + `NOT NULL` | Tidak mungkin ada item yatim, bahkan jika ada kode yang lupa validasi |
| Satu film sekali per pengguna (AC2) | Database: `UNIQUE (user_id, movie_id)` | Insert ganda ditolak database, termasuk saat dua request datang bersamaan |
| Film dihapus → hilang dari watchlist (AC10) | Database: `ON DELETE CASCADE` | Tidak perlu kode tambahan di `MovieController::destroy` |
| Maksimal 5 film per pengguna (AC3) | Aplikasi: `WatchlistController::store` di dalam transaksi yang mengunci baris `users` milik pengguna (`SELECT ... FOR UPDATE`) | Batas jumlah baris tidak bisa dinyatakan dengan unique/FK/nullable. Trigger sengaja tidak dipakai (lihat laporan) |
