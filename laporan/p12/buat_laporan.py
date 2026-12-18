"""
Generator laporan praktikum P12 (PDF): audit keamanan repo UTS.

Halaman 2 adalah audit satu halaman. Lampiran berisi bukti (gambar dari
laporan/p12/buat_gambar.py) dan isi berkas yang diminta (.gitignore, .env.example,
.dockerignore, workflow Trivy), dibaca langsung dari repo.

    python laporan/p12/buat_laporan.py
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
PERTEMUAN = "PERTEMUAN 12"
TOPIK = "AUDIT KEAMANAN: RAHASIA, CONTAINER NON-ROOT, SCANNING, DAN PERMUKAAN TERBUKA"
TAHUN = "2026"

ROOT = Path(__file__).resolve().parents[2]
SHOTS = ROOT / "screenshots" / "p12"
OUT_DIR = Path(__file__).resolve().parent
LOGO = ROOT / "laporan" / "logo-ugm.png"
PDF_NAME = "P12_535439_DeniseAditya.pdf"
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
           else f'<p class="missing">[{stem}.png belum ada di screenshots/p12/]</p>')
    return f'<section class="item"><div class="fig">{img}</div>{p(caption)}</section>'


def berkas(rel: str) -> str:
    isi = (ROOT / rel).read_text(encoding="utf-8").rstrip()
    return (f'<section class="kode"><div class="nama">{html.escape(rel)}</div>'
            f'<pre>{html.escape(isi)}</pre></section>')


commits = subprocess.run(
    ["git", "-C", str(ROOT), "log", "--reverse", "--format=%h  %s", "--grep=^P12 langkah"],
    capture_output=True, text=True, encoding="utf-8", check=True,
).stdout.strip()

# ---------------------------------------------------------------- audit satu halaman
TEMUAN = [
    ("Password admin seed <i>password123</i> tertulis di seeder, README, Postman, dan 2 skrip bukti; "
     "ada di 25 commit riwayat.",
     "Nilai <b>diganti lebih dulu</b>: password acak di <i>.env</i> (<i>SEED_ADMIN_PASSWORD</i>), seeder "
     "membacanya dan berhenti bila kosong; 7 token Sanctum lama dicabut. Login dengan password lama kini 401.",
     "A"),
    ("Password DB di <i>.env</i> laptop <b>sama persis</b> dengan placeholder publik di <i>.env.example</i>.",
     "Diganti dengan <i>ALTER USER</i> di MySQL yang berjalan (data film &amp; watchlist utuh), lalu "
     "<i>.env</i> diperbarui. <i>.env.example</i> diberi peringatan, <i>.gitignore</i> menutup semua "
     "varian <i>.env</i>, kunci, dan dump SQL.",
     "A"),
    ("Container <i>app</i> dan <i>frontend</i> berjalan sebagai <b>root</b>.",
     "<i>USER app</i> (uid 10001) dan <i>USER nginx</i>; port 8080. Hanya <i>storage/</i> dan "
     "<i>bootstrap/cache/</i> yang <i>COPY --chown</i> ke app; kode lain milik root sehingga tidak bisa "
     "diubah dari dalam. Compose: <i>no-new-privileges</i>, <i>cap_drop: ALL</i>.",
     "B"),
    ("Image tidak terkunci (<i>php:8.2-apache</i>, <i>node:20-alpine</i>, <i>nginx:1.27-alpine</i>, "
     "<i>mysql:8.0</i>) dan besar (backend 865 MB).",
     "Semua base image memakai versi persis + digest <i>sha256</i>; varian Alpine. Backend 865 → 118 MB, "
     "frontend 74 → 27 MB. Composer hanya di tahap build.",
     "B"),
    ("Trivy (CRITICAL/HIGH, ignore-unfixed): <b>86 temuan</b> yang sudah ada tambalannya, 4 di antaranya "
     "CRITICAL.",
     "<i>apk upgrade</i> saat build, Laravel 10.50.3 → 10.50.5, follow-redirects 1.16.3, nginx Alpine "
     "1.30.9. Hasil akhir: <b>0</b>.",
     "C"),
    ("Belum ada pemindaian otomatis; <i>.dockerignore</i> belum menutup kunci dan file tes frontend.",
     "<i>.github/workflows/trivy.yml</i> (push + Senin mingguan) memanggil <i>tools/trivy-scan.sh</i>, "
     "skrip yang sama dengan di laptop. <i>.dockerignore</i> dilengkapi.",
     "C, E"),
    ("Port berlebihan: <i>8000</i> (app, membuka <i>/metrics</i> &amp; <i>/health</i> ke jaringan), "
     "<i>9090</i> Prometheus, <i>8081</i> cAdvisor.",
     "Ketiganya dihapus. Tersisa <i>8080</i> (pintu masuk aplikasi) dan <i>127.0.0.1:3000</i> (Grafana). "
     "Body <i>/api</i> &gt; 64 KB ditolak Nginx.",
     "D"),
]
baris_temuan = "".join(
    f"<tr><td>{i}</td><td>{t}</td><td>{a}</td><td class='c'>{l}</td></tr>"
    for i, (t, a, l) in enumerate(TEMUAN, 1)
)

DIBIARKAN = [
    ("Riwayat git tidak ditulis ulang.",
     "Kedua nilai bocor sudah mati setelah diganti, jadi menghapusnya dari riwayat tidak menambah aman. "
     "Menulis ulang riwayat mengubah semua hash commit (dirujuk laporan P11b) dan butuh force-push, "
     "sementara salinan lama di clone lain tetap ada."),
    ("3 CVE HIGH Laravel (DoS JSON, validasi numeric, CRLF di aturan email).",
     "Tambalannya hanya di Laravel 12/13, upgrade mayor dua versi. Dicatat di <i>.trivyignore</i> dengan "
     "kedaluwarsa 31-03-2027. Mitigasi: batas body 64 KB, endpoint numeric butuh login, aplikasi tidak "
     "mengirim email."),
    ("cAdvisor <i>privileged</i>, node-exporter <i>pid: host</i> dan mount <i>/</i> read-only.",
     "Keduanya memang harus membaca kernel/host untuk metrik P11. Risiko ditekan: tanpa port, mount "
     "read-only, hanya dicapai Prometheus."),
    ("MySQL tetap seri 8.0 (dikunci 8.0.46).",
     "Masa dukungan 8.0 sudah berakhir; pindah ke 8.4 LTS mengubah format data dan perlu uji migrasi "
     "serta cadangan. Port DB tidak pernah dibuka."),
    ("Port 8080 terbuka ke semua antarmuka, tanpa HTTPS.",
     "Ini pintu masuk pengguna. Di lingkungan lokal TLS tidak dipakai; untuk produksi perlu reverse "
     "proxy ber-TLS di depannya."),
    ("<i>APP_KEY</i> dan password Grafana tidak dirotasi.",
     "Bukti: nilainya ditemukan di 0 file riwayat git. Mengganti <i>APP_KEY</i> hanya membatalkan data "
     "terenkripsi tanpa manfaat keamanan."),
    ("Image monitoring pihak ketiga tidak ikut dipindai.",
     "Bukan image yang kami build; versinya sudah dikunci ke tag persis. Pemindaiannya adalah langkah "
     "berikutnya."),
]
baris_dibiarkan = "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in DIBIARKAN)

AUDIT = f"""
<div class="audit">
<h2>Audit Keamanan Repo UTS</h2>
<p class="kecil"><b>Cara memeriksa.</b> (1) <i>git grep</i> pola kunci, token, dan password di
<b>seluruh 25 commit</b>, ditambah membandingkan setiap nilai <i>.env</i> laptop dengan isi riwayat;
(2) Trivy 0.77.0 pada repo (rahasia, salah konfigurasi Dockerfile, lockfile) dan kedua image;
(3) <i>whoami</i> dan <i>docker compose ps</i> di container yang berjalan; (4) membaca Dockerfile dan
compose. Aturan yang dipegang: bila menemukan rahasia, <b>nilainya diganti lebih dulu</b>, bukan
riwayatnya dibersihkan.</p>
<table class="audit-t">
<thead><tr><th>No</th><th>Temuan</th><th>Yang diperbaiki</th><th>Lamp.</th></tr></thead>
<tbody>{baris_temuan}</tbody></table>
<p class="kecil sub"><b>Sengaja dibiarkan, beserta alasannya</b></p>
<table class="audit-t">
<thead><tr><th style="width:32%">Yang dibiarkan</th><th>Alasan</th></tr></thead>
<tbody>{baris_dibiarkan}</tbody></table>
</div>
"""

PORTS = [
    ("frontend", "8080:80", "8080:8080", "<b>Dipertahankan.</b> Satu-satunya pintu masuk pengguna: halaman "
     "Vue + <i>/api</i> yang diteruskan Nginx ke app. Port dalam 8080 karena Nginx bukan root."),
    ("grafana", "127.0.0.1:3000", "127.0.0.1:3000", "<b>Dipertahankan</b>, hanya di 127.0.0.1 (tidak "
     "terlihat dari Wi-Fi/LAN). Satu-satunya cara melihat dashboard &amp; alarm; dilindungi password."),
    ("app", "8000:80", "—", "Dihapus. Browser sudah lewat frontend; port ini membuka <i>/metrics</i> dan "
     "<i>/health</i> ke jaringan. Healthcheck jalan di dalam container."),
    ("prometheus", "127.0.0.1:9090", "—", "Dihapus. Grafana membacanya lewat jaringan internal "
     "<i>prometheus:9090</i>."),
    ("cadvisor", "127.0.0.1:8081", "—", "Dihapus. UI tidak dipakai; Prometheus mengambil metrik lewat "
     "<i>cadvisor:8080</i>."),
    ("db, node-exporter", "—", "—", "Sejak awal tanpa port; hanya dicapai lewat jaringan internal."),
]
baris_port = "".join(f"<tr><td>{a}</td><td class='mono'>{b}</td><td class='mono'>{c}</td><td>{d}</td></tr>"
                     for a, b, c, d in PORTS)

LAMPIRAN = f"""
<h2 class="baru">Lampiran A. Rahasia</h2>
{shot("p12-07-rahasia", '''Pemeriksaan rahasia di seluruh riwayat git. Satu-satunya rahasia yang
ter-commit adalah password admin seed. Tidak ada file <i>.env</i> asli yang pernah ter-commit, dan setelah
rotasi tidak ada satu pun nilai <i>.env</i> laptop yang muncul di riwayat.''')}
{shot("p12-08-rotasi", '''Bukti rotasi. Password admin lama ditolak (401), password baru dari
<i>.env</i> diterima (200). Password DB lama ditolak MySQL. Jumlah film dan watchlist tetap utuh karena
password diganti dengan <i>ALTER USER</i>, bukan dengan menghapus volume. Token yang aktif tinggal satu,
yaitu token dari login uji nomor 2.''')}

<h2>Lampiran B. Dockerfile Non-Root dan Terkunci</h2>
{shot("p12-01-whoami", '''<i>whoami</i> sebelum dan sesudah. Sebelumnya kedua container berjalan
sebagai root. Sesudahnya app berjalan sebagai <i>app</i> (uid 10001) dan frontend sebagai <i>nginx</i>,
termasuk proses induk Apache (PID 1). Kode aplikasi tidak bisa diubah (<i>Permission denied</i>),
sedangkan <i>storage/</i> tetap bisa ditulis karena kepemilikannya diatur dengan <i>COPY --chown</i>,
bukan dengan menghapus baris USER.''')}
{shot("p12-02-ukuran-image", '''Ukuran image. Backend turun dari 865 MB (Debian, <i>php:8.2-apache</i>)
menjadi 118 MB (Alpine 3.24.4), dan frontend dari 74 MB menjadi 27 MB. Semakin sedikit paket, semakin
sedikit yang bisa punya celah.''')}

<h2>Lampiran C. Scanning Otomatis (Trivy)</h2>
{p('''Workflow <i>.github/workflows/trivy.yml</i> berjalan saat <b>push</b> dan <b>terjadwal setiap Senin
01:00 UTC</b>, karena CVE baru terus terbit walaupun kode tidak berubah. Workflow memanggil
<i>tools/trivy-scan.sh</i>, skrip yang sama yang dijalankan di laptop. Trivy dipakai dari image resmi yang
dikunci versi dan digest, bukan dari action pihak ketiga yang tag-nya bisa dipindahkan. Batasnya
<i>--severity CRITICAL,HIGH --ignore-unfixed</i>, dan job gagal (exit code 1) bila ada temuan.
Karena runner Actions organisasi sedang tidak jalan, skrip dijalankan di laptop.''')}
{shot("p12-03-trivy-sebelum", '''Trivy pada image sebelum P12, dibangun ulang dari <i>origin/main</i>:
86 temuan CRITICAL/HIGH yang sudah ada tambalannya (rinciannya di <i>bukti/p12/02-trivy-sebelum.txt</i>).''')}
{shot("p12-04-trivy-sesudah", '''Trivy sesudah perbaikan: 0 temuan pada repo, image app, dan image
frontend; exit code 0. Tiga CVE Laravel yang sengaja diterima tercatat di <i>.trivyignore</i> beserta
alasan dan tanggal kedaluwarsa.''')}
{shot("p12-09-uji-pemindai", '''Uji kendali. Kolom <i>Secrets</i> pada scan repo bernilai “-”, karena
Trivy hanya mencantumkan file yang memang memuat rahasia. Untuk membuktikan pemindainya bekerja, sebuah
token GitHub palsu diletakkan di folder sementara dan langsung terdeteksi sebagai CRITICAL. Jadi hasil
bersih pada repo adalah hasil pemeriksaan, bukan karena pemindai mati.''')}

<h2>Lampiran D. Compose Sebelum dan Sesudah</h2>
{shot("p12-05-compose-ports", '''Bagian <i>ports:</i> setiap service di <i>compose.yaml</i>, sebelum
(origin/main) dan sesudah.''')}
{shot("p12-06-compose-ps", '''<i>docker compose ps</i> sebelum dan sesudah. Hanya dua port yang tersisa
di host.''')}
<table class="audit-t port"><thead><tr><th>Service</th><th>Sebelum</th><th>Sesudah</th><th>Alasan</th></tr></thead>
<tbody>{baris_port}</tbody></table>

<h2 class="baru">Lampiran E. Berkas yang Diminta</h2>
{p(f'''Repository: <i>{REPO_URL}</i>. Commit P12:''')}
<pre class="log">{html.escape(commits)}</pre>
<div class="dua">{berkas(".gitignore")}{berkas(".env.example")}</div>
<div class="dua">{berkas("backend/.dockerignore")}{berkas("frontend/.dockerignore")}</div>
{berkas(".github/workflows/trivy.yml")}
{berkas(".trivyignore")}
"""

HTML = f"""<!doctype html>
<html lang="id"><head><meta charset="utf-8"><title>{html.escape(PDF_NAME)}</title>
<style>
  @page {{ size: Letter; margin: 1in; }}
  body {{ font-family: 'Times New Roman', Times, serif; font-size: 12pt; color: #000; margin: 0; }}
  p {{ line-height: 1.5; text-align: justify; margin: 0 0 12pt; }}
  h2 {{ font-size: 12pt; font-weight: bold; margin: 18pt 0 8pt; break-after: avoid; }}
  h2.baru {{ break-before: page; }}
  .cover {{ height: 9in; display: flex; flex-direction: column; align-items: center; text-align: center;
           page-break-after: always; }}
  .cover .judul {{ font-weight: bold; font-size: 14pt; line-height: 1.6; margin-top: 0.1in; }}
  .cover .topik {{ font-weight: bold; font-size: 12pt; margin-top: 4pt; padding: 0 0.3in; }}
  .cover img {{ width: 1.95in; margin: 0.35in 0 0.3in; }}
  .cover .oleh {{ margin-bottom: 8pt; }}
  .cover table {{ border-collapse: collapse; text-align: left; margin: 0 auto; }}
  .cover td {{ padding: 5pt 0; vertical-align: top; }}
  .cover td:first-child {{ width: 1.7in; }}
  .cover .instansi {{ font-weight: bold; font-size: 14pt; line-height: 1.5; margin-top: auto; }}
  .cover .instansi div {{ margin-bottom: 10pt; }}
  .audit {{ page-break-after: always; }}
  .audit h2 {{ text-align: center; margin: 0 0 6pt; }}
  .kecil {{ font-size: 9.5pt; line-height: 1.3; margin: 0 0 5pt; }}
  .sub {{ margin-top: 7pt; }}
  table.audit-t {{ border-collapse: collapse; width: 100%; font-size: 8.6pt; line-height: 1.22; margin: 0 0 4pt; }}
  table.audit-t th, table.audit-t td {{ border: 1px solid #000; padding: 2.2pt 4pt; vertical-align: top; text-align: left; }}
  table.audit-t th {{ background: #e6e6e6; }}
  table.audit-t td.c {{ text-align: center; }}
  table.port {{ font-size: 10pt; margin-top: 6pt; }}
  .item {{ break-inside: avoid; margin-bottom: 14pt; }}
  .fig {{ text-align: center; margin: 6pt 0 10pt; }}
  .fig img {{ max-width: 100%; max-height: 4.4in; display: block; margin: 0 auto 6pt; border: 1px solid #ccc; }}
  .missing {{ color: #b00; text-align: center; }}
  .mono {{ font-family: Consolas, monospace; white-space: nowrap; font-size: 9pt; }}
  pre {{ font-family: Consolas, monospace; font-size: 8.5pt; line-height: 1.3; white-space: pre-wrap;
        margin: 0; }}
  pre.log {{ margin: -6pt 0 12pt; }}
  .kode {{ border: 1px solid #999; margin: 0 0 10pt; break-inside: avoid; }}
  .dua {{ display: flex; gap: 8pt; align-items: flex-start; }}
  .dua .kode {{ flex: 1; min-width: 0; }}
  .dua pre {{ font-size: 7.6pt; }}
  .kode .nama {{ background: #e6e6e6; font: bold 9pt Consolas, monospace; padding: 3pt 6pt; }}
  .kode pre {{ padding: 5pt 6pt; }}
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
{AUDIT}
{LAMPIRAN}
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
