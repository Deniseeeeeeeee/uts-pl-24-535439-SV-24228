<?php

namespace App\Http\Controllers;

use App\Models\User;
use App\Models\WatchlistItem;
use App\Support\LogContext;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;
use Illuminate\Http\Response;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Log;

/**
 * Watchlist "Tonton nanti" milik pengguna yang sedang login.
 * Kontrak: openapi.yaml. Aturan: PRD.md (AC1–AC11).
 */
class WatchlistController extends Controller
{
    /** Aturan bisnis AC3: maksimal 5 film per pengguna. */
    public const BATAS = 5;

    // GET /api/watchlist
    public function index(Request $request): JsonResponse
    {
        $items = $request->user()->watchlistItems()
            ->with('movie')
            ->orderByDesc('id')          // yang terakhir ditambahkan paling atas (AC1)
            ->get();

        return response()->json([
            'message' => 'Watchlist berhasil diambil.',
            'data' => $items->map(fn (WatchlistItem $item) => $this->format($item))->values(),
            'meta' => ['count' => $items->count(), 'limit' => self::BATAS],
        ], 200);
    }

    // POST /api/watchlist
    public function store(Request $request): JsonResponse
    {
        // AC6: movie_id wajib dan harus ada di tabel movies -> 422
        $data = $request->validate([
            'movie_id' => ['required', 'integer', 'exists:movies,id'],
        ]);
        $user = $request->user();

        return DB::transaction(function () use ($request, $user, $data) {
            // Kunci baris user ini sampai transaksi selesai. Dua request bersamaan dari
            // user yang sama jadi antre, sehingga hitungan di bawah tidak bisa basi dan
            // batas 5 tidak bisa terlewati. User lain tidak ikut menunggu.
            User::whereKey($user->id)->lockForUpdate()->first();

            // AC2 & AC4: duplikat dicek LEBIH DULU daripada batas -> 409
            if ($user->watchlistItems()->where('movie_id', $data['movie_id'])->exists()) {
                return response()->json(['message' => 'Film sudah ada di watchlist.'], 409);
            }

            // AC3: watchlist sudah berisi 5 film -> 422
            if ($user->watchlistItems()->count() >= self::BATAS) {
                $pesan = 'Watchlist penuh: maksimal '.self::BATAS.' film. Hapus satu film dulu.';

                Log::warning('Watchlist penuh, film ditolak', [
                    ...LogContext::actor($request),
                    'action' => 'watchlist.store',
                    'movie_id' => $data['movie_id'],
                    'reason' => 'watchlist sudah berisi '.self::BATAS.' film',
                ]);

                return response()->json([
                    'message' => $pesan,
                    'errors' => ['movie_id' => [$pesan]],
                ], 422);
            }

            $item = $user->watchlistItems()->create(['movie_id' => $data['movie_id']]);

            Log::info('Film ditambahkan ke watchlist', [
                ...LogContext::actor($request),
                'action' => 'watchlist.store',
                'movie_id' => $item->movie_id,
                'reason' => 'user menekan "Tonton nanti"',
            ]);

            return response()->json([
                'message' => 'Film ditambahkan ke watchlist.',
                'data' => $this->format($item->load('movie')),
            ], 201);
        });
    }

    // DELETE /api/watchlist/{movie}
    public function destroy(Request $request, int $movie): Response|JsonResponse
    {
        // Hanya baris milik user yang login yang bisa terhapus (AC8)
        $terhapus = $request->user()->watchlistItems()->where('movie_id', $movie)->delete();

        if ($terhapus === 0) {
            return response()->json(['message' => 'Film tidak ada di watchlist kamu.'], 404);
        }

        Log::info('Film dihapus dari watchlist', [
            ...LogContext::actor($request),
            'action' => 'watchlist.destroy',
            'movie_id' => $movie,
            'reason' => 'user menghapus film dari watchlist',
        ]);

        return response()->noContent();   // 204 (AC7)
    }

    /** Bentuk satu item sesuai schema WatchlistItem di openapi.yaml. */
    private function format(WatchlistItem $item): array
    {
        return [
            'movie_id' => $item->movie_id,
            'added_at' => $item->created_at?->toIso8601String(),
            'movie' => $item->movie,
        ];
    }
}
