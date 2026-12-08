<?php
// Cek sederhana openapi.yaml: YAML valid, semua $ref bisa ditemukan,
// dan setiap operasi punya response sukses (2xx) serta response error (4xx).
// Jalankan dari root repo: php tools/cek-openapi.php
require __DIR__.'/../backend/vendor/autoload.php';

use Symfony\Component\Yaml\Yaml;

$spec = Yaml::parseFile(__DIR__.'/../openapi.yaml');
$gagal = 0;

array_walk_recursive($spec, function ($nilai, $kunci) use ($spec, &$gagal) {
    if ($kunci !== '$ref') return;
    $node = $spec;
    foreach (explode('/', substr($nilai, 2)) as $bagian) {
        if (!isset($node[$bagian])) { echo "REF TIDAK ADA: $nilai\n"; $gagal++; return; }
        $node = $node[$bagian];
    }
});

foreach ($spec['paths'] as $path => $ops) {
    foreach ($ops as $method => $op) {
        $kode = array_map('strval', array_keys($op['responses']));
        $sukses = preg_grep('/^2/', $kode);
        $error = preg_grep('/^4/', $kode);
        printf("%-7s %-26s %s\n", strtoupper($method), $path, implode(' ', $kode));
        if (!$sukses || !$error) { echo "  -> kurang response sukses/error\n"; $gagal++; }
    }
}

echo $gagal ? "GAGAL: $gagal masalah\n" : "OK: openapi {$spec['openapi']} valid\n";
exit($gagal ? 1 : 0);
