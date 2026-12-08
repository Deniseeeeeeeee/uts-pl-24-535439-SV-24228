# PRD — Watchlist "Tonton Nanti"

## Masalah

Pengguna yang sudah login bisa melihat katalog film, tetapi tidak bisa menandai film yang
ingin ditonton nanti. Akibatnya mereka harus mengingat sendiri atau mencari ulang judulnya
setiap kali membuka aplikasi.

## Penggunanya siapa

Pengguna terdaftar aplikasi Movie, yaitu siapa pun yang login lewat `POST /api/login`.
Setiap pengguna punya **watchlist pribadi**: hanya pemiliknya yang bisa melihat, menambah,
dan menghapus isinya. Pengunjung tanpa token tidak bisa memakai fitur ini.

## Out of scope

- Membagikan watchlist atau melihat watchlist pengguna lain.
- Mengurutkan manual, memberi prioritas, atau catatan per film.
- Menandai film "sudah ditonton", pengingat, atau notifikasi.
- Mengubah batas 5 film lewat UI (batas adalah konstanta di kode).
- Paginasi daftar watchlist (isinya paling banyak 5).

## Acceptance criteria

Batas watchlist **5 film per pengguna**. Semua endpoint di bawah memakai token Sanctum.

| ID  | Kondisi | Hasil yang diharapkan |
|-----|---------|------------------------|
| AC1 | `POST /api/watchlist` dengan `movie_id` film yang ada, belum di watchlist, watchlist < 5 | **201**, `data.movie_id` = film itu, `data.movie.title` terisi. `GET /api/watchlist` menaruh film yang terakhir ditambah di urutan **pertama**, `meta.limit` = 5 |
| AC2 | Film yang sama ditambahkan untuk kedua kalinya | **409** dengan `message` = `Film sudah ada di watchlist.`; jumlah baris tetap 1 |
| AC3 | **Aturan bisnis:** watchlist sudah berisi 5 film lalu menambah film ke-6 | **422**, `errors.movie_id.0` = `Watchlist penuh: maksimal 5 film. Hapus satu film dulu.`; isi tetap 5. Setelah satu film dihapus, film ke-6 berhasil ditambah (**201**) |
| AC4 | Watchlist penuh **dan** film yang dikirim sudah ada di dalamnya | **409** (cek duplikat didahulukan sebelum cek batas) |
| AC5 | Batas dihitung **per pengguna**: pengguna B punya 5 film | Pengguna A tetap bisa menambah film (**201**) |
| AC6 | `movie_id` kosong atau tidak ada di tabel `movies` | **422** dengan `errors.movie_id` |
| AC7 | `DELETE /api/watchlist/{movie_id}` untuk film di watchlist sendiri | **204**; film hilang dari `GET` |
| AC8 | `DELETE` film yang tidak ada di watchlist sendiri (termasuk film yang hanya ada di watchlist pengguna lain) | **404**; watchlist pengguna lain tidak berubah |
| AC9 | Pengguna B memanggil `GET /api/watchlist` saat hanya A yang punya isi | **200** dengan `data` kosong, `meta.count` = 0 |
| AC10 | Film dihapus dari katalog (`DELETE /api/movies/{id}`) | Film otomatis hilang dari semua watchlist (dijamin foreign key `ON DELETE CASCADE`) |
| AC11 | Request tanpa token ke salah satu endpoint watchlist | **401** |
| AC12 | Frontend: klik "Tonton nanti" di kartu film | Tombol berubah jadi "Di watchlist", panel watchlist bertambah. Saat penuh, pesan 422 dari server tampil sebagai notifikasi merah |
