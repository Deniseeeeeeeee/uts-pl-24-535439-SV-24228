"""
P12: mengubah keluaran perintah ASLI (file di bukti/p12/ dan git) menjadi gambar
bergaya terminal untuk laporan. Tidak ada angka yang diketik ulang dengan tangan.

    PYTHONPATH=<folder playwright> python laporan/p12/buat_gambar.py
"""
import html
import re
import subprocess
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
BUKTI = ROOT / "bukti" / "p12"
OUT = ROOT / "screenshots" / "p12"
OUT.mkdir(parents=True, exist_ok=True)


def git(*args: str) -> str:
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True,
                          encoding="utf-8", check=True).stdout


def baca(nama: str) -> str:
    return (BUKTI / nama).read_text(encoding="utf-8")


def ports_per_service(yaml_text: str) -> str:
    """Daftar service dan baris ports:-nya (cara baca sama dengan grep, tanpa komentar)."""
    out, svc, in_services, in_ports = [], None, False, False
    for line in yaml_text.splitlines():
        if re.match(r"^services:", line):
            in_services = True
            continue
        if in_services and re.match(r"^\S", line):
            break
        m = re.match(r"^  ([a-z][\w-]*):\s*$", line)
        if m and in_services:
            svc = m.group(1)
            out.append(f"{svc}:")
            in_ports = False
            continue
        if re.match(r"^    ports:", line):
            in_ports = True
            continue
        if in_ports:
            m = re.match(r'^      - "(.+)"', line)
            if m:
                out.append(f"    ports: {m.group(1)}")
                continue
            if line.strip().startswith("#"):
                continue
            in_ports = False
    res = []
    for i, l in enumerate(out):
        res.append(l)
        if l.endswith(":") and (i + 1 == len(out) or out[i + 1].endswith(":")):
            res.append("    (tidak ada ports)")
    return "\n".join(res)


def warnai(teks: str) -> str:
    rows = []
    for line in teks.splitlines():
        e = html.escape(line)
        if line.startswith("$"):
            e = f'<span class="cmd">{e}</span>'
        elif line.startswith("#") or line.startswith("====="):
            e = f'<span class="cmt">{e}</span>'
        elif line.startswith("+") and not line.startswith("+++"):
            e = f'<span class="add">{e}</span>'
        elif line.startswith("-") and not line.startswith("---"):
            e = f'<span class="del">{e}</span>'
        e = re.sub(r"\b(root)\b", r'<span class="bad">\1</span>', e) if "whoami" not in line else e
        e = re.sub(r"(Permission denied|Access denied[^<]*|HTTP 401|tertutup|DIHAPUS)", r'<span class="ok">\1</span>', e)
        e = re.sub(r"(CRITICAL=\d+|HIGH=\d+)", r'<b>\1</b>', e)
        rows.append(e)
    return "\n".join(rows)


CSS = """
body{margin:0;background:#fff;font-family:Consolas,'Cascadia Mono',monospace}
.wrap{display:inline-flex;gap:14px;padding:12px;background:#fff}
.term{background:#0c0c0c;color:#d4d4d4;border-radius:6px;overflow:hidden;min-width:420px}
.bar{background:#2d2d2d;color:#bbb;font:12px 'Segoe UI',sans-serif;padding:6px 12px}
pre{margin:0;padding:10px 14px;font-size:13px;line-height:1.35;white-space:pre}
.rapat pre{line-height:1.05}
.cmd{color:#e5c07b}.cmt{color:#7f8c98}.add{color:#98c379}.del{color:#e06c75}
.bad{color:#ff6b6b;font-weight:bold}.ok{color:#98c379;font-weight:bold}b{color:#fff}
"""


def render(page, nama: str, panel: list[tuple[str, str]], rapat: bool = False):
    kelas = "term rapat" if rapat else "term"
    terms = "".join(f'<div class="{kelas}"><div class="bar">{html.escape(j)}</div><pre>{warnai(t)}</pre></div>'
                    for j, t in panel)
    page.set_content(f"<html><head><meta charset='utf-8'><style>{CSS}</style></head>"
                     f"<body><div class='wrap'>{terms}</div></body></html>")
    page.locator(".wrap").screenshot(path=str(OUT / f"{nama}.png"))
    print("dibuat", nama)


def potong(teks: str, mulai: str, sampai: str | None = None) -> str:
    i = teks.index(mulai)
    j = teks.index(sampai, i) if sampai else len(teks)
    return teks[i:j].rstrip()


def ringkas_trivy(teks: str) -> str:
    """Ambil judul scan + tabel Report Summary saja (rincian CVE ada di bukti/p12/)."""
    out, ambil = [], False
    for line in teks.splitlines():
        if line.startswith("====="):
            out.append(line); continue
        if "Report Summary" in line:
            ambil = True; continue
        if ambil and line.startswith("Legend"):
            ambil = False; out.append(""); continue
        if ambil and line.strip():
            out.append(line)
        if line.startswith("Total:"):
            out.append("  " + line)
    return "\n".join(out).rstrip()


sebelum = baca("01-sebelum.txt")
sesudah = baca("04-sesudah.txt")
trivy_sebelum = baca("02-trivy-sebelum.txt")
trivy_sesudah = baca("03-trivy-sesudah.txt")

with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge")
    page = b.new_page(device_scale_factor=2)

    render(page, "p12-01-whoami", [
        ("SEBELUM P12 (image lama)", potong(sebelum, "$ docker compose exec app whoami", "$ docker image ls").strip()),
        ("SESUDAH P12", potong(sesudah, "$ docker compose exec app whoami", "$ docker image ls")),
    ])
    render(page, "p12-02-ukuran-image", [
        ("docker image ls", potong(sesudah, "$ docker image ls")),
    ])
    render(page, "p12-03-trivy-sebelum", [("Trivy 0.77.0 — image SEBELUM P12 (CRITICAL,HIGH, ignore-unfixed)", ringkas_trivy(trivy_sebelum))], rapat=True)
    render(page, "p12-04-trivy-sesudah", [("bash tools/trivy-scan.sh — SESUDAH P12 (exit code 0)", ringkas_trivy(trivy_sesudah))], rapat=True)

    before_yaml = git("show", "origin/main:compose.yaml")
    after_yaml = (ROOT / "compose.yaml").read_text(encoding="utf-8")
    render(page, "p12-05-compose-ports", [
        ("compose.yaml SEBELUM (origin/main)", ports_per_service(before_yaml)),
        ("compose.yaml SESUDAH", ports_per_service(after_yaml)),
    ])
    render(page, "p12-06-compose-ps", [
        ("SEBELUM: docker compose ps", potong(sebelum, "$ docker compose ps", "$ docker compose exec").strip()),
        ("SESUDAH: docker compose ps", potong(sesudah, "$ docker compose ps", "$ docker compose exec").strip()),
    ])
    render(page, "p12-07-rahasia", [("Pemeriksaan rahasia di seluruh riwayat git", baca("00-cek-rahasia.txt").rstrip())])
    render(page, "p12-09-uji-pemindai", [("Uji kendali pemindai rahasia Trivy", baca("06-uji-pemindai-rahasia.txt").rstrip())], rapat=True)
    render(page, "p12-08-rotasi", [("Bukti rotasi (nilai baru tidak ditampilkan)", baca("05-rotasi.txt").rstrip())])
    b.close()
