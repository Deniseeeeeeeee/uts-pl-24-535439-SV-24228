<?php

namespace Tests\Feature;

use App\Models\Movie;
use App\Models\User;
use App\Models\WatchlistItem;
use Illuminate\Database\QueryException;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Facades\DB;
use Tests\TestCase;

/**
 * Aturan watchlist yang ditegakkan DATABASE (erd.md), diuji langsung lewat insert,
 * tanpa melewati controller. Kalau aturan ini hanya ada di PHP, tes ini gagal.
 */
class WatchlistSchemaTest extends TestCase
{
    use RefreshDatabase;

    private function film(string $judul = 'Inception'): Movie
    {
        return Movie::create([
            'title' => $judul,
            'director' => 'Sutradara',
            'genre' => 'Drama',
            'release_year' => 2010,
        ]);
    }

    public function test_film_yang_sama_tidak_bisa_masuk_dua_kali_ke_watchlist_satu_pengguna(): void
    {
        $user = User::factory()->create();
        $film = $this->film();
        WatchlistItem::create(['user_id' => $user->id, 'movie_id' => $film->id]);

        $this->expectException(QueryException::class);
        WatchlistItem::create(['user_id' => $user->id, 'movie_id' => $film->id]);
    }

    public function test_film_yang_sama_boleh_ada_di_watchlist_pengguna_berbeda(): void
    {
        $film = $this->film();
        WatchlistItem::create(['user_id' => User::factory()->create()->id, 'movie_id' => $film->id]);
        WatchlistItem::create(['user_id' => User::factory()->create()->id, 'movie_id' => $film->id]);

        $this->assertDatabaseCount('watchlist_items', 2);
    }

    public function test_movie_id_wajib_diisi(): void
    {
        $user = User::factory()->create();

        $this->expectException(QueryException::class);
        DB::table('watchlist_items')->insert(['user_id' => $user->id, 'movie_id' => null]);
    }

    public function test_movie_id_harus_menunjuk_film_yang_ada(): void
    {
        $user = User::factory()->create();

        $this->expectException(QueryException::class);
        DB::table('watchlist_items')->insert(['user_id' => $user->id, 'movie_id' => 999]);
    }

    public function test_film_dihapus_ikut_hilang_dari_watchlist(): void
    {
        $user = User::factory()->create();
        $film = $this->film();
        WatchlistItem::create(['user_id' => $user->id, 'movie_id' => $film->id]);

        $film->delete();

        $this->assertDatabaseCount('watchlist_items', 0);
    }

    public function test_pengguna_dihapus_watchlistnya_ikut_hilang(): void
    {
        $user = User::factory()->create();
        WatchlistItem::create(['user_id' => $user->id, 'movie_id' => $this->film()->id]);

        $user->delete();

        $this->assertDatabaseCount('watchlist_items', 0);
    }

    public function test_relasi_user_ke_watchlist_items(): void
    {
        $user = User::factory()->create();
        WatchlistItem::create(['user_id' => $user->id, 'movie_id' => $this->film('A')->id]);
        WatchlistItem::create(['user_id' => $user->id, 'movie_id' => $this->film('B')->id]);

        $this->assertSame(2, $user->watchlistItems()->count());
        $this->assertSame('A', $user->watchlistItems()->first()->movie->title);
    }
}
