<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;

/**
 * Satu film di watchlist seorang pengguna.
 * created_at dipakai sebagai waktu "ditambahkan ke watchlist".
 */
class WatchlistItem extends Model
{
    protected $fillable = ['user_id', 'movie_id'];

    public function user(): BelongsTo
    {
        return $this->belongsTo(User::class);
    }

    public function movie(): BelongsTo
    {
        return $this->belongsTo(Movie::class);
    }
}
