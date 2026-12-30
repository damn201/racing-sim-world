# Teknik grafis — implementasi & batas jujur

Pemilik project meminta daftar panjang teknik grafis kelas AAA. Dokumen ini
memetakan tiap teknik ke yang **benar-benar terpasang** di build web ini, dan
menyebut terus terang mana yang berupa pendekatan (approximation) karena
browser/WebGL dan ukuran tim (1 AI) tidak sama dengan studio AAA. Tidak ada
klaim "fotorealistik setara Forza/NFS" — itu butuh ratusan artis dan aset
pindaian; yang dibuat di sini adalah dunia prosedural utuh yang bisa dimainkan,
dengan fondasi yang bisa ditingkatkan.

| Teknik diminta | Status di build ini |
|---|---|
| Procedural instancing / instancing | ✅ `InstancedMesh`: ±2.600 pinus hutan, 420 kelapa, 500 batu tebing, lampu jalan, cabang+daun pohon/semak space-colonization, 3.600 rumpun rumput, reflektor jalan, kerucut lalu lintas (v1.3) |
| PBR textures / layered materials | ✅ v1.2: albedo + **normal map + roughness map prosedural** (aspal, fasad, kayu, genteng, tanah; juga PNG mentah di `assets/textures/*-normal.png`), IBL `RoomEnvironment`, cat mobil flake+clearcoat berlapis |
| Planar reflection | ✅ Danau memakai `Reflector` Three.js (render target cermin asli). Laut memakai material fisik specular, bukan reflektor penuh (performa) |
| Emissive bloom | ✅ `UnrealBloomPass`; papan nama, lampu, lampu mobil, jendela menyala saat malam |
| Shape grammar | ✅ Gedung kota: podium→tower→atap→unit AC→papan nama→kanopi, parameter acak ter-seed |
| Procedural texture | ✅ Semua tekstur dibuat kode (canvas di game, PIL di generator): aspal+marka, tanah, fasad+jendela, kayu, genteng, sawah |
| Soft shadows + Ambient Occlusion | ✅ Shadow PCFSoft 2048 mengikuti mobil + **SSAO pass asli** (`SSAOPass`, kernel 9) di composer |
| Refraction / translucency / caustics | ✅/⚠️ v1.2: `transmission`+IOR di kaca mobil & air (refraction), daun `transmission` (translucency), **caustics animasi** dua lapis prosedural di danau & pantai dangkal. Bukan caustics hasil ray-tracing fisik |
| Atmospheric scattering | ⚠️ v1.2: shader langit dengan sun disc, forward-scattering glow, horizon haze + `FogExp2`; bukan model Bruneton penuh |
| Volumetric clouds / volumetric light | ⚠️ 60 billboard awan berlapis melayang + **light shafts** kerucut aditif searah matahari di hutan/pegunungan (v1.2); belum ray-marching volumetrik sejati |
| Photorealistic texture / high-poly modeling | ⚠️ Tekstur 512px + normal/roughness, detail mobil ditambah (grille, intercooler, rivet, DRL, antena, wiper), gedung bertingkat+balcon. Tetap prosedural, bukan fotorealistik hasil scan; OBJ mentah tersedia untuk Blender |
| Motion blur | ✅/⚠️ v1.2: **AfterimagePass temporal** dengan damp mengikuti kecepatan + FOV/vignette; bukan per-object velocity blur |
| Procedural geometry | ✅ Terrain heightfield, ribbon jalan Catmull-Rom dari trace map, sungai, sawah, semua bangunan & mobil |
| GPU particles / particle system | ✅ Satu pool `THREE.Points` 2.600 partikel: debu tanah, asap drift, cipratan air, percikan tabrakan, nitro; puing 3D beterbangan terpisah |
| Space colonization | ✅ v1.2: algoritma space-colonization asli (attraction points → cabang tumbuh) untuk 104 pohon hero + 130 semak (v1.3), cabang instanced silinder tirus, daun di ujung cabang |
| Frustum culling | ✅ v1.3: manager bounding-sphere vs frustum kamera tiap 0,22 dtk untuk grup statis (culled >950 m/off-frustum), di atas frustum test per-mesh bawaan Three.js; matriks statis dibekukan. |
| LOD | ✅ v1.3: detail bangunan (papan nama, awning, AC, jendela) hanya <300 m, roda traffic/polisi <200–220 m, traffic hilang >720 m. |
| Mobil polisi | ✅ v1.3: wanted level 1–5, pursuit steering ke posisi prediksi pemain, sirene lampu+suara, busted/denda, kabur menghilangkan bintang. |
| Procedural animation | ✅ Roll/pitch body mengikuti lereng & belokan, roda berputar + belok, perahu bergoyang, laut naik-turun, awan melayang |

## Arah peningkatan berikutnya (kalau mau lanjut)

1. ~~Normal/roughness + SSAO~~ selesai di v1.2. Berikutnya: N8AO untuk AO lebih halus.
2. Model mobil & bangunan high-poly di Blender dari OBJ mentah yang sudah ada,
   ekspor GLB + tekstur PBR penuh.
3. Godot/Unity/UE5 port memakai `assets/data/road-network.json` + heightmap
   yang sama, untuk volumetrik & caustics asli.
4. AI traffic, balapan checkpoint, dan siklus siang-malam otomatis.
