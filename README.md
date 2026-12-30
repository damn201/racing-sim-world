# Racing Sim World 🏎️🇮🇩

Game racing **open world 3D ala Indonesia**, dibangun prosedural dari map referensi
(`assets/reference/map-referensi.png`) dengan mobil merah widebody seperti foto
referensi (`assets/reference/mobil-referensi.png`). Semua aset original, dibuat
dengan kode — tidak ada aset game lain yang dipakai.

Project ini **terpisah total** dari project lain: folder, data, dan repo sendiri.

## Cara main

Butuh internet sekali untuk memuat library Three.js dari CDN, lalu:

```bash
# cara 1: server lokal (disarankan)
python3 -m http.server 8000
# buka http://localhost:8000

# cara 2: npm
npm start
```

Atau unduh ZIP dari folder `dist/` / halaman Releases, ekstrak, lalu jalankan
server lokal di folder hasil ekstrak.

### Kontrol

| Tombol | Fungsi |
|---|---|
| `W A S D` / panah | gas, belok, rem/mundur |
| `Shift` | nitro |
| `Spasi` | rem tangan / drift |
| `C` | ganti kamera (chase / dekat / atas) |
| `R` | reset mobil |
| `L` | lampu depan |
| `N` | siang / malam |
| `B` | bengkel (shop & inventory) |
| `Esc` | menu |

Di HP/tablet muncul tombol sentuh.

## Isi dunia

- **Kota Barat & Kota Tengah** — gedung prosedural (shape grammar: podium, tower,
  atap, AC, papan nama toko Indonesia: warung kopi, minimarket, bengkel, hotel…)
- **Pegunungan Utara & Bukit Timur** — bukit, hutan pinus, tebing batu, jalan
  aspal berkelok, jalan tanah hutan, sungai di lembah timur
- **Pantai Selatan** — pasir, pohon kelapa, tol pesisir, laut
- **Desa Sawah & Sawah Timur** — rumah kayu, petak sawah kering & basah reflektif,
  pagar kayu, jalan desa tanah
- **Kampung Nelayan** — rumah panggung, dermaga, perahu bergoyang
- **Danau Biru** — permukaan danau dengan *planar reflection* asli (Reflector)
- **Pom bensin** (3 lokasi) dan **gerbang tol** (2 lokasi di tol pesisir)

### Bisa ditabrak & hancur 💥

Pohon kecil, pagar, rumah kayu, pompa bensin, dan palang gerbang tol hancur jadi
puing beterbangan + debu, memberi koin untuk bengkel. Rumah kayu & objek besar
perlu tabrakan kencang (atau dua kali). Gedung kota dan kanopi pom bensin solid.

### Bengkel (shop & inventory)

Perbaiki mobil, isi nitro, upgrade mesin, upgrade ban balap, ganti warna cat.
Koin, level, dan warna tersimpan di `localStorage`.

## Struktur file

```
index.html                  game (HUD, menu, bengkel, minimap)
src/main.js                 engine game Three.js (prosedural semua)
src/world-data.js           data jalan/zona hasil generate (jangan edit manual)
tools/generate_assets.py    generator aset mentah (sumber kebenaran data map)
assets/reference/           gambar referensi dari pemilik project
assets/models/*.obj/.mtl    model mentah: terrain, jaringan jalan, mobil,
                            kota, desa kayu (bisa dibuka di Blender)
assets/textures/*.png       tekstur prosedural: aspal, tanah, rumput, pasir,
                            kayu, genteng, fasad gedung, sawah, beton
assets/data/                road-network.json + heightmap.png
docs/GRAPHICS.md            pemetaan teknik grafis -> implementasi & batasnya
dist/                       ZIP siap download
```

## Regenerate aset mentah

```bash
python3 tools/generate_assets.py   # butuh Pillow: pip install pillow
```

Generator menulis ulang `src/world-data.js`, JSON jalan, heightmap, semua OBJ/MTL,
dan tekstur PNG secara deterministik (seed tetap).

## Teknologi

Three.js (WebGL2): PBR `MeshStandardMaterial`/`MeshPhysicalMaterial` (clearcoat
cat mobil), soft shadow PCF, instancing untuk hutan/kelapa/batu/lampu jalan,
partikel GPU (debu, asap drift, cipratan, percikan), bloom emissive
(UnrealBloomPass), fog atmosfer + kubah langit shader, awan billboard berlapis,
refleksi planar danau, ACES tone mapping. Detail & batas jujur tiap teknik ada
di [docs/GRAPHICS.md](docs/GRAPHICS.md).
