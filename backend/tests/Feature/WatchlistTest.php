<?php

namespace Tests\Feature;

use App\Models\Movie;
use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Laravel\Sanctum\Sanctum;
use Tests\TestCase;

/**
 * Acceptance criteria watchlist dari PRD.md (AC1–AC11), diuji lewat API.
 * Ditulis SEBELUM route dan controller ada (plan.md langkah 3).
 *
 * @group watchlist-api
 */
class WatchlistTest extends TestCase
{
    use RefreshDatabase;

    private const PESAN_PENUH = 'Watchlist penuh: maksimal 5 film. Hapus satu film dulu.';

    private function film(string $judul = 'Inception'): Movie
    {
        return Movie::create([
            'title' => $judul,
            'director' => 'Sutradara',
            'genre' => 'Drama',
            'release_year' => 2010,
            'rating' => 8.0,
        ]);
    }

    /** Isi watchlist pengguna yang sedang login dengan $jumlah film baru. */
    private function isiWatchlist(int $jumlah): void
    {
        for ($i = 1; $i <= $jumlah; $i++) {
            $this->postJson('/api/watchlist', ['movie_id' => $this->film("Film $i")->id])
                ->assertCreated();
        }
    }

    // AC1
    public function test_menambah_film_mengembalikan_201_dan_film_terbaru_paling_atas(): void
    {
        Sanctum::actingAs(User::factory()->create());
        $lama = $this->film('Parasite');
        $baru = $this->film('Spirited Away');

        $this->postJson('/api/watchlist', ['movie_id' => $lama->id])->assertCreated();
        $this->postJson('/api/watchlist', ['movie_id' => $baru->id])
            ->assertCreated()
            ->assertJsonPath('data.movie_id', $baru->id)
            ->assertJsonPath('data.movie.title', 'Spirited Away');

        $this->getJson('/api/watchlist')
            ->assertOk()
            ->assertJsonCount(2, 'data')
            ->assertJsonPath('data.0.movie_id', $baru->id)
            ->assertJsonPath('data.1.movie_id', $lama->id)
            ->assertJsonPath('meta.count', 2)
            ->assertJsonPath('meta.limit', 5);
    }

    // AC2
    public function test_film_yang_sama_kedua_kalinya_ditolak_409(): void
    {
        Sanctum::actingAs(User::factory()->create());
        $film = $this->film();

        $this->postJson('/api/watchlist', ['movie_id' => $film->id])->assertCreated();
        $this->postJson('/api/watchlist', ['movie_id' => $film->id])
            ->assertStatus(409)
            ->assertJsonPath('message', 'Film sudah ada di watchlist.');

        $this->assertDatabaseCount('watchlist_items', 1);
    }

    // AC3 — aturan bisnis: maksimal 5 film per pengguna
    public function test_film_keenam_ditolak_422_dan_bisa_ditambah_setelah_satu_dihapus(): void
    {
        Sanctum::actingAs(User::factory()->create());
        $this->isiWatchlist(5);
        $keenam = $this->film('Film 6');

        $this->postJson('/api/watchlist', ['movie_id' => $keenam->id])
            ->assertStatus(422)
            ->assertJsonPath('errors.movie_id.0', self::PESAN_PENUH);
        $this->assertDatabaseCount('watchlist_items', 5);

        $pertama = Movie::where('title', 'Film 1')->first();
        $this->deleteJson("/api/watchlist/{$pertama->id}")->assertNoContent();

        $this->postJson('/api/watchlist', ['movie_id' => $keenam->id])->assertCreated();
        $this->assertDatabaseCount('watchlist_items', 5);
    }

    // AC4
    public function test_watchlist_penuh_dan_film_duplikat_mengembalikan_409_bukan_422(): void
    {
        Sanctum::actingAs(User::factory()->create());
        $this->isiWatchlist(5);
        $sudahAda = Movie::where('title', 'Film 3')->first();

        $this->postJson('/api/watchlist', ['movie_id' => $sudahAda->id])->assertStatus(409);
    }

    // AC5
    public function test_batas_dihitung_per_pengguna(): void
    {
        Sanctum::actingAs(User::factory()->create());   // pengguna B
        $this->isiWatchlist(5);

        Sanctum::actingAs(User::factory()->create());   // pengguna A
        $this->postJson('/api/watchlist', ['movie_id' => $this->film('Punya A')->id])
            ->assertCreated();
    }

    // AC6
    public function test_movie_id_kosong_atau_tidak_ada_ditolak_422(): void
    {
        Sanctum::actingAs(User::factory()->create());

        $this->postJson('/api/watchlist', [])
            ->assertStatus(422)->assertJsonValidationErrors('movie_id');
        $this->postJson('/api/watchlist', ['movie_id' => 999])
            ->assertStatus(422)->assertJsonValidationErrors('movie_id');

        $this->assertDatabaseCount('watchlist_items', 0);
    }

    // AC7
    public function test_menghapus_film_dari_watchlist_sendiri_204(): void
    {
        Sanctum::actingAs(User::factory()->create());
        $film = $this->film();
        $this->postJson('/api/watchlist', ['movie_id' => $film->id])->assertCreated();

        $this->deleteJson("/api/watchlist/{$film->id}")->assertNoContent();

        $this->getJson('/api/watchlist')
            ->assertOk()
            ->assertJsonCount(0, 'data');
    }

    // AC8
    public function test_menghapus_film_yang_tidak_ada_di_watchlist_sendiri_404(): void
    {
        $film = $this->film();
        $pemilik = User::factory()->create();
        Sanctum::actingAs($pemilik);
        $this->postJson('/api/watchlist', ['movie_id' => $film->id])->assertCreated();

        Sanctum::actingAs(User::factory()->create());   // pengguna lain
        $this->deleteJson("/api/watchlist/{$film->id}")->assertNotFound();

        $this->assertDatabaseHas('watchlist_items', [
            'user_id' => $pemilik->id,
            'movie_id' => $film->id,
        ]);
    }

    // AC9
    public function test_pengguna_hanya_melihat_watchlist_sendiri(): void
    {
        Sanctum::actingAs(User::factory()->create());   // pengguna A
        $this->isiWatchlist(2);

        Sanctum::actingAs(User::factory()->create());   // pengguna B
        $this->getJson('/api/watchlist')
            ->assertOk()
            ->assertJsonCount(0, 'data')
            ->assertJsonPath('meta.count', 0);
    }

    // AC10
    public function test_film_dihapus_dari_katalog_hilang_dari_watchlist(): void
    {
        Sanctum::actingAs(User::factory()->create());
        $film = $this->film();
        $this->postJson('/api/watchlist', ['movie_id' => $film->id])->assertCreated();

        $this->deleteJson("/api/movies/{$film->id}")->assertOk();

        $this->getJson('/api/watchlist')
            ->assertOk()
            ->assertJsonCount(0, 'data');
    }

    // AC11
    public function test_tanpa_token_semua_endpoint_watchlist_401(): void
    {
        $film = $this->film();

        $this->getJson('/api/watchlist')->assertUnauthorized();
        $this->postJson('/api/watchlist', ['movie_id' => $film->id])->assertUnauthorized();
        $this->deleteJson("/api/watchlist/{$film->id}")->assertUnauthorized();
    }
}
