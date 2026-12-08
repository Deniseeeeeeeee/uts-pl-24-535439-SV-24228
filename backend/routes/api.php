<?php

use App\Http\Controllers\AuthController;
use App\Http\Controllers\MovieController;
use App\Http\Controllers\WatchlistController;
use Illuminate\Support\Facades\Route;

// Satu-satunya endpoint publik
Route::post('/login', [AuthController::class, 'login']);

// Semua endpoint lain wajib pakai token Sanctum
Route::middleware('auth:sanctum')->group(function () {
    Route::post('/logout', [AuthController::class, 'logout']);
    Route::apiResource('movies', MovieController::class);

    // Watchlist "Tonton nanti" (PRD.md, openapi.yaml)
    Route::get('/watchlist', [WatchlistController::class, 'index']);
    Route::post('/watchlist', [WatchlistController::class, 'store']);
    Route::delete('/watchlist/{movie}', [WatchlistController::class, 'destroy'])->whereNumber('movie');
});
