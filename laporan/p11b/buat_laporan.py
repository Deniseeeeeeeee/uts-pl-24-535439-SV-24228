"""
Generator laporan praktikum P11b (PDF): fitur Watchlist dengan urutan kerja
PRD -> data -> kontrak -> plan -> tes merah -> kode hijau -> frontend.

Format sama dengan laporan P10/P11 (cover, lalu screenshot + keterangan).
Daftar commit dibaca langsung dari git, jadi selalu cocok dengan riwayat.

Jalankan dari root repo setelah screenshot ada di screenshots/p11b/:
    python laporan/p11b/buat_laporan.py
"""

import html
import subprocess
import sys
import tempfile
from pathlib import Path

NAMA = "Denise Aditya"
NIM = "24/535439/SV/24228"
KELAS = "PL5A1"
DOSEN = "Galih Malela Darmaji"
MATKUL = "KONSTRUKSI DAN EVOLUSI PERANGKAT LUNAK"
PERTEMUAN = "PERTEMUAN 11B"
TOPIK = "FITUR WATCHLIST: SPESIFIKASI, TES LEBIH DULU, LALU KODE"
TAHUN = "2026"

ROOT = Path(__file__).resolve().parents[2]
SHOTS = ROOT / "screenshots" / "p11b"
OUT_DIR = Path(__file__).resolve().parent
LOGO = ROOT / "laporan" / "logo-ugm.png"
PDF_NAME = "P11b_535439_DeniseAditya.pdf"
REPO_URL = "https://github.com/Deniseeeeeeeee/uts-pl-24-535439-SV-24228"

BROWSERS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
]


def p(text: str) -> str:
    return f"<p>{' '.join(text.split())}</p>"


def shot(stem: str, caption: str) -> str:
    path = SHOTS / f"{stem}.png"
    img = (f'<img src="{path.as_uri()}">' if path.exists()
           else f'<p class="missing">[{stem}.png belum ada di screenshots/p11b/]</p>')
    return f'<section class="item"><div class="fig">{img}</div>{p(caption)}</section>'


# ---------------------------------------------------------------- commit dari git
log = subprocess.run(
    ["git", "-C", str(ROOT), "log", "--reverse", "--format=%h|%s", "--grep=^P11b langkah"],
    capture_output=True, text=True, encoding="utf-8", check=True,
).stdout.strip().splitlines()
commits = {}
for line in log:
    h, s = line.split("|", 1)
    n = s.split(":")[0].replace("P11b langkah", "").strip()
    commits[n] = h

LANGKAH = [
    ("1", "Dokumen spesifikasi: PRD.md, erd.md, openapi.yaml, plan.md, AGENTS.md",
     "php tools/cek-openapi.php mencetak OK"),
    ("2", "Migrasi watchlist_items, model, relasi, dan tes aturan database",
     "WatchlistSchemaTest hijau; tabel di MySQL punya UNIQUE, FK CASCADE, NOT NULL"),
    ("3", "Tes API WatchlistTest (AC1–AC11), belum ada kode",
     "WatchlistTest merah (404), tes lain tetap hijau"),
    ("4", "Route dan WatchlistController",
     "Semua tes hijau; git diff langkah 3..4 pada folder tests kosong"),
    ("5", "Frontend: tombol Tonton nanti dan panel Watchlist Saya",
     "npm run build sukses; film ke-6 menampilkan pesan dari server"),
    ("6", "Screenshot bukti dan laporan PDF ini", "PDF memuat semua bagian yang diminta"),
]
rows = "".join(
    f"<tr><td>{n}</td><td>{html.escape(isi)}</td><td>{html.escape(cek)}</td>"
    f"<td class='mono'>{commits.get(n, 'commit ini')}</td></tr>"
    for n, isi, cek in LANGKAH
)

# ---------------------------------------------------------------- isi
ISI = f"""
<h2>1. Fitur dan Spesifikasi</h2>
{p('''Fitur yang ditambahkan adalah <b>Watchlist “Tonton nanti”</b>: pengguna yang login dapat menandai
film yang ingin ditonton nanti, melihat daftarnya, dan menghapusnya. Sebelum ada kode, empat dokumen
ditulis dan di-commit lebih dulu di root repo. <i>PRD.md</i> berisi masalah, pengguna, hal yang di luar
cakupan, dan 12 acceptance criteria yang masing-masing menyebut kode HTTP yang pasti. Aturan bisnis yang
tidak bisa ditebak dari nama tabel adalah <b>batas maksimal 5 film per pengguna</b>: film ke-6 ditolak
dengan HTTP 422 dan pesan “Watchlist penuh: maksimal 5 film. Hapus satu film dulu.”, sedangkan film yang
sudah ada di watchlist ditolak dengan HTTP 409, dan cek duplikat didahulukan sebelum cek batas.''')}
{p('''<i>erd.md</i> menggambarkan tabel baru <i>watchlist_items</i> (id, user_id, movie_id, timestamps)
yang menghubungkan <i>users</i> dan <i>movies</i>. Aturan yang bisa ditegakkan database ditulis di
migrasi: <i>user_id</i> dan <i>movie_id</i> NOT NULL dengan foreign key <i>ON DELETE CASCADE</i>, serta
<i>UNIQUE(user_id, movie_id)</i>. Dengan begitu, film yang dihapus dari katalog otomatis hilang dari semua
watchlist tanpa kode tambahan. <i>openapi.yaml</i> mendefinisikan tiga endpoint beserta kode sukses dan
errornya: GET /api/watchlist (200, 401), POST /api/watchlist (201, 401, 409, 422), dan
DELETE /api/watchlist/{movie_id} (204, 401, 404).''')}

<h2>2. Plan dan Riwayat Commit</h2>
{p('''<i>plan.md</i> dibagi menjadi enam langkah. Setiap langkah punya kriteria “Selesai jika” dan “Gagal
jika” yang bisa diperiksa tanpa membuka langkah lain, dan setiap langkah menjadi tepat satu commit dengan
awalan “P11b langkah N”. Tabel berikut mencocokkan plan dengan commit sebenarnya.''')}
<table class="plan"><thead><tr><th>No</th><th>Isi langkah</th><th>Selesai jika</th><th>Commit</th></tr></thead><tbody>{rows}</tbody></table>
{shot("p11b-03-git-log", '''Hasil <i>git log --oneline --reverse</i>. Urutannya sama dengan plan.md:
dokumen spesifikasi (langkah 1) masuk sebelum migrasi (langkah 2), tes (langkah 3) masuk sebelum kode
endpoint (langkah 4), lalu frontend (langkah 5). Commit langkah 6 adalah commit laporan ini sendiri,
sehingga dibuat setelah screenshot ini diambil.''')}

<h2>3. Tes Ditulis Lebih Dulu</h2>
{shot("p11b-01-tes-merah", '''Commit langkah 3 hanya berisi <i>backend/tests/Feature/WatchlistTest.php</i>
dengan 11 tes yang masing-masing diberi label AC1 sampai AC11 sesuai PRD. Saat dijalankan dengan
<i>php artisan test --filter=WatchlistTest</i> di laptop, kesebelas tes gagal karena route
/api/watchlist belum ada, sehingga server membalas 404 padahal tes mengharapkan 201. Tes lain di
aplikasi tetap hijau.''')}
{shot("p11b-02-tes-hijau", '''Setelah langkah 4 menambahkan route dan <i>WatchlistController</i>, perintah
yang sama menghasilkan 11 passed (65 assertions). Tes tidak diubah sama sekali agar menjadi hijau:
perintah <i>git diff</i> antara commit langkah 3 dan langkah 4 pada folder <i>backend/tests</i>
menghasilkan keluaran kosong. Seluruh rangkaian tes backend (35 tes) juga hijau.''')}

<h2>4. Fitur Berjalan dari Frontend (Docker Compose)</h2>
{shot("p11b-04-tonton-nanti", '''Aplikasi dijalankan dengan <i>docker compose up -d --build</i>, lalu dibuka
di http://localhost:8080. Setelah tombol “Tonton nanti” diklik pada dua film, panel “Watchlist Saya”
menampilkan film tersebut, dengan film terakhir di urutan pertama, keterangan “2 dari 5 film”, dan
indikator lima kotak di kanan.''')}
{shot("p11b-05-watchlist-penuh", '''Watchlist diisi sampai 5 film (menu menampilkan “Watchlist (5/5)”),
lalu “Tonton nanti” diklik pada film ke-6, Inception. Frontend tetap mengirim request ke API dan tidak
memblokirnya sendiri. Server menolak dengan HTTP 422, dan pesannya ditampilkan apa adanya sebagai
notifikasi merah. Dengan begitu aturan batas hanya ada di satu tempat, yaitu server.''')}
{shot("p11b-06-hapus", '''Tombol ✕ di panel memanggil DELETE /api/watchlist/{movie_id} (HTTP 204).
“Interstellar” hilang dari panel, jumlahnya turun menjadi 4/5, dan tombol pada kartu film tersebut
kembali menjadi “Tonton nanti”, sehingga film lain bisa ditambahkan lagi.''')}

<h2>5. Usulan AI yang Ditolak</h2>
{p('''<b>Usulan.</b> Saat merancang bentuk data, AI menimbang agar batas 5 film juga ditegakkan di
database, seperti aturan unique dan foreign key, dengan memasang <i>trigger</i> MySQL
<i>BEFORE INSERT</i> pada <i>watchlist_items</i> yang menghitung baris milik user dan membatalkan
insert jika jumlahnya sudah 5.''')}
{p('''<b>Kenapa ditolak.</b> Pertama, tes otomatis berjalan di SQLite in-memory, yang sintaks dan
perilaku trigger-nya berbeda dari MySQL. Akibatnya, aturan yang diuji di laptop tidak sama dengan aturan
yang berjalan di Docker, atau migrasinya harus ditulis dua versi. Kedua, kesalahan dari trigger muncul ke
Laravel sebagai <i>QueryException</i>, yang bila tidak ditangani berubah menjadi HTTP 500. Padahal PRD
menuntut HTTP 422 dengan pesan yang bisa dibaca pengguna. Ketiga, aturan bisnis yang tersembunyi di
trigger sulit ditemukan dan dijelaskan saat membaca kode aplikasi.''')}
{p('''<b>Yang dipakai sebagai gantinya.</b> Unique, foreign key, dan NOT NULL tetap ditegakkan
database karena memang bisa dinyatakan di migrasi. Batas 5 film dicek di
<i>WatchlistController::store</i> di dalam <i>DB::transaction</i>. Sebelum menghitung, baris user dikunci
dengan <i>lockForUpdate()</i>, sehingga dua request bersamaan dari user yang sama harus antre dan
tidak bisa sama-sama lolos ketika isinya 4. Konstanta <i>BATAS = 5</i> ada di satu tempat, dan perilakunya
dibuktikan oleh tes AC3, AC4, dan AC5 yang berjalan sama di SQLite maupun MySQL. Keputusan ini juga
dicatat di tabel “Aturan mana ditegakkan di mana” pada erd.md.''')}

<h2>6. Berkas di Repository</h2>
{p(f'''Repository: <i>{REPO_URL}</i>. Berkas yang dinilai: <i>PRD.md</i>, <i>erd.md</i>,
<i>openapi.yaml</i>, <i>plan.md</i>, dan <i>AGENTS.md</i> di root; migrasi
<i>backend/database/migrations/2026_12_08_000000_create_watchlist_items_table.php</i>; tes
<i>backend/tests/Feature/WatchlistSchemaTest.php</i> dan <i>WatchlistTest.php</i>; kode
<i>backend/app/Http/Controllers/WatchlistController.php</i>; serta frontend
<i>frontend/src/views/MoviesView.vue</i>.''')}
"""

HTML = f"""<!doctype html>
<html lang="id"><head><meta charset="utf-8"><title>{html.escape(PDF_NAME)}</title>
<style>
  @page {{ size: Letter; margin: 1in; }}
  body {{ font-family: 'Times New Roman', Times, serif; font-size: 12pt; color: #000; margin: 0; }}
  p {{ line-height: 1.5; text-align: justify; margin: 0 0 12pt; }}
  h2 {{ font-size: 12pt; font-weight: bold; margin: 18pt 0 8pt; break-after: avoid; }}
  .cover {{ height: 9in; display: flex; flex-direction: column; align-items: center; text-align: center;
           page-break-after: always; }}
  .cover .judul {{ font-weight: bold; font-size: 14pt; line-height: 1.6; margin-top: 0.1in; }}
  .cover .topik {{ font-weight: bold; font-size: 12pt; margin-top: 4pt; }}
  .cover img {{ width: 1.95in; margin: 0.35in 0 0.3in; }}
  .cover .oleh {{ margin-bottom: 8pt; }}
  .cover table {{ border-collapse: collapse; text-align: left; margin: 0 auto; }}
  .cover td {{ padding: 5pt 0; vertical-align: top; }}
  .cover td:first-child {{ width: 1.7in; }}
  .cover .instansi {{ font-weight: bold; font-size: 14pt; line-height: 1.5; margin-top: auto; }}
  .cover .instansi div {{ margin-bottom: 10pt; }}
  .kepala {{ text-align: center; font-weight: bold; line-height: 1.6; margin-bottom: 18pt; }}
  .item {{ break-inside: avoid; margin-bottom: 14pt; }}
  .fig {{ text-align: center; margin: 6pt 0 10pt; }}
  .fig img {{ max-width: 100%; max-height: 4.6in; display: block; margin: 0 auto 6pt; border: 1px solid #ccc; }}
  .missing {{ color: #b00; text-align: center; }}
  table.plan {{ border-collapse: collapse; width: 100%; font-size: 10.5pt; margin: 0 0 14pt; }}
  table.plan th, table.plan td {{ border: 1px solid #000; padding: 4pt 6pt; vertical-align: top; text-align: left; }}
  table.plan th {{ background: #e6e6e6; }}
  .mono {{ font-family: Consolas, monospace; white-space: nowrap; }}
</style></head><body>
<div class="cover">
  <div class="judul">LAPORAN PRAKTIKUM<br>{MATKUL}<br>{PERTEMUAN}</div>
  <div class="topik">{TOPIK}</div>
  <img src="{LOGO.as_uri()}" alt="Logo UGM">
  <div class="oleh">Disusun oleh:</div>
  <table>
    <tr><td>Nama</td><td>: {html.escape(NAMA)}</td></tr>
    <tr><td>NIM</td><td>: {html.escape(NIM)}</td></tr>
    <tr><td>Kelas</td><td>: {html.escape(KELAS)}</td></tr>
    <tr><td>Dosen Pengampu</td><td>: {html.escape(DOSEN)}</td></tr>
  </table>
  <div class="instansi">
    <div>PROGRAM STUDI D-IV TEKNOLOGI REKAYASA PERANGKAT LUNAK</div>
    <div>DEPARTEMEN TEKNIK ELEKTRO DAN INFORMATIKA</div>
    <div>SEKOLAH VOKASI</div>
    <div>UNIVERSITAS GADJAH MADA</div>
    <div>YOGYAKARTA</div>
    <div>{TAHUN}</div>
  </div>
</div>
<div class="kepala">{PERTEMUAN}<br>{TOPIK}</div>
{ISI}
</body></html>
"""

pdf_path = OUT_DIR / PDF_NAME
browser = next((b for b in BROWSERS if Path(b).exists()), None)
with tempfile.TemporaryDirectory() as tmp:
    html_path = Path(tmp) / "laporan.html"
    html_path.write_text(HTML, encoding="utf-8")
    if not browser:
        sys.exit("Edge/Chrome tidak ditemukan.")
    subprocess.run([browser, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    "--allow-file-access-from-files", f"--print-to-pdf={pdf_path}", html_path.as_uri()],
                   check=True, capture_output=True)
print(f"PDF dibuat: {pdf_path}")
print("Commit terbaca:", commits)
