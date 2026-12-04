# Banner Tempahan — Din Roti Arab

| Folder | Isi |
|---|---|
| `foto-asal/` | 5 gambar terpilih (asal) |
| `foto-edit/` | 5 gambar selepas edit (resolusi penuh + saiz media sosial) |
| `foto-edit/banding/` | Perbandingan sebelum / selepas |
| `banner/output/` | Banner siap (PNG & JPG) |
| `banner/*.html` | Sumber reka bentuk banner (boleh ubah teks/harga) |
| `scripts/` | Skrip edit foto & render banner |

## Saiz banner
- `post-1080x1080` — Instagram / Facebook post
- `story-1080x1920` — Story IG/FB, status WhatsApp, TikTok
- `fb-1200x628` — Pautan / iklan Facebook, banner kongsi
- `bunting-3x1` — 7200×2400 px, untuk cetakan banting 6×2 kaki

## Ubah & jana semula
```bash
python3 scripts/edit_foto.py      # edit semula foto
node scripts/render_banner.js     # jana semula semua banner
```
