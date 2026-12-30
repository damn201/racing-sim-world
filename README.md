# Racing Sim World 🏎️🇮🇩

Game racing **open world 3D ala Indonesia**, dibangun prosedural dari map referensi
(`assets/reference/map-referensi.png`) dengan mobil merah widebody seperti foto
referensi (`assets/reference/mobil-referensi.png`). Semua aset original, dibuat
dengan kode — tidak ada aset game lain yang dipakai.

Project ini **terpisah total** dari project lain: folder, data, dan repo sendiri.

## Cara main

### Windows — EXE siap main (paling gampang) 🪟

Unduh `RacingSimWorld-Windows-v1.4.0.zip` dari halaman
[Releases](https://github.com/damn201/racing-sim-world/releases), ekstrak,
lalu dobel-klik **`RacingSimWorld.exe`**. Offline, tanpa install, tanpa
internet. `F11` untuk fullscreen. Build EXE dibuat otomatis oleh GitHub
Actions (`.github/workflows/build-windows.yml`) setiap game berubah.

### Browser

Three.js sudah dibundel lokal di `vendor/`, jadi tidak butuh internet:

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

### Polisi & performa v1.3 🚔

Nabrak mobil AI/properti atau ngebut dekat polisi menaikkan **level buronan
⭐–⭐⭐⭐⭐⭐**. Mobil polisi ber-livery POLISI muncul dari jalan terdekat dan
mengejar dengan sirene lampu merah-biru + suara, titik biru di minimap.
Kabur menjauh untuk menghilangkan bintang; kalau terkepung dalam keadaan
pelan, kamu tertangkap: denda koin + respawn. Performa: **frustum culling**
manager (bounding-sphere vs kamera, culled >950 m), **LOD** (detail
bangunan hanya <300 m, roda traffic <200 m), instancing rumput/reflektor
jalan/kerucut lalu lintas, dan semak **space colonization** (pohon hero
naik jadi 104).

### Grafis v1.2 ✨

PBR lengkap (albedo + normal + roughness prosedural, IBL environment,
clearcoat cat flake), SSAO ambient occlusion, soft shadow, bloom emissive,
motion blur temporal saat kencang, refleksi planar danau, caustics animasi
di danau & pantai, refraction kaca/air, translucency daun, atmospheric
scattering dengan sun disc & haze, volumetric light shafts di hutan,
pohon hasil **space colonization** asli, shape grammar gedung bertingkat,
detail high-poly mobil (grille, intercooler, rivet fender, DRL), bendera
berkibar, daun berguguran & kunang-kunang. Pemetaan jujur tiap teknik ada
di `docs/GRAPHICS.md`.

### Lalu lintas AI 🚗

42 mobil AI — sedan, SUV, pikap, **angkot**, dan truk — berjalan mengikuti
jaringan jalan hasil trace map di lajur kiri ala Indonesia. Mereka punya
kecepatan jelajah masing-masing (tol lebih kencang, jalan tanah pelan),
mengerem kalau pemain atau mobil lain di depan, melambat sebelum tikungan
tajam, lampu rem menyala saat mengerem, dan bisa ditabrak (mobil pemain
rusak, mobil AI melambat). Mobil AI didaur ulang di sekitar pemain supaya
jalanan selalu hidup; titik kuning di minimap adalah mereka.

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
electron/main.cjs           wrapper desktop Windows (EXE)
vendor/three/               Three.js 0.160 lokal (offline)
.github/workflows/          build EXE Windows otomatis + release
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
