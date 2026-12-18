<?php

namespace Database\Seeders;

use App\Models\Movie;
use App\Models\User;
use Illuminate\Database\Seeder;
use Illuminate\Support\Facades\Hash;
use RuntimeException;

class DatabaseSeeder extends Seeder
{
    public function run(): void
    {
        // P12: password admin TIDAK lagi ditulis di kode (dulu tertulis langsung di sini dan tersimpan di riwayat git,
        // sehingga dianggap bocor). Nilainya dibaca dari .env; kalau kosong, seeder berhenti
        // daripada diam-diam membuat akun dengan password lemah.
        $password = env('SEED_ADMIN_PASSWORD');
        if (! is_string($password) || strlen($password) < 12) {
            throw new RuntimeException('SEED_ADMIN_PASSWORD wajib diisi di .env (minimal 12 karakter).');
        }

        // updateOrCreate juga MENGGANTI password akun yang sudah ada, jadi rotasi cukup
        // dengan mengubah .env lalu menjalankan ulang container app.
        User::updateOrCreate(
            ['email' => 'admin@example.com'],
            ['name' => 'Admin Movie', 'password' => Hash::make($password)]
        );

        $movies = [
            ['title' => 'Inception', 'director' => 'Christopher Nolan', 'genre' => 'Sci-Fi', 'release_year' => 2010, 'rating' => 8.8, 'synopsis' => 'Pencuri yang menanamkan ide lewat mimpi.'],
            ['title' => 'Parasite', 'director' => 'Bong Joon-ho', 'genre' => 'Thriller', 'release_year' => 2019, 'rating' => 8.5, 'synopsis' => 'Keluarga miskin menyusup ke keluarga kaya.'],
            ['title' => 'Spirited Away', 'director' => 'Hayao Miyazaki', 'genre' => 'Animation', 'release_year' => 2001, 'rating' => 8.6, 'synopsis' => 'Gadis kecil terjebak di dunia roh.'],
            ['title' => 'The Raid', 'director' => 'Gareth Evans', 'genre' => 'Action', 'release_year' => 2011, 'rating' => 7.6, 'synopsis' => 'Tim SWAT terjebak di gedung penuh penjahat.'],
        ];

        foreach ($movies as $movie) {
            Movie::updateOrCreate(['title' => $movie['title']], $movie);
        }
    }
}
