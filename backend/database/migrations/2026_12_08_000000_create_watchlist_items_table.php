<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

/**
 * Tabel watchlist "Tonton nanti" (lihat erd.md).
 *
 * Aturan yang ditegakkan database:
 * - user_id dan movie_id wajib diisi dan harus menunjuk baris yang ada (FK, NOT NULL)
 * - satu film hanya sekali per pengguna (UNIQUE user_id + movie_id)
 * - pengguna/film dihapus -> item watchlist-nya ikut terhapus (ON DELETE CASCADE)
 *
 * Batas 5 film per pengguna TIDAK bisa dinyatakan di sini, jadi ditegakkan di
 * WatchlistController::store.
 */
return new class extends Migration
{
    public function up(): void
    {
        Schema::create('watchlist_items', function (Blueprint $table) {
            $table->id();
            $table->foreignId('user_id')->constrained()->cascadeOnDelete();
            $table->foreignId('movie_id')->constrained()->cascadeOnDelete();
            $table->timestamps();

            $table->unique(['user_id', 'movie_id']);
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('watchlist_items');
    }
};
