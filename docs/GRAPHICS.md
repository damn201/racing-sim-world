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
| Procedural instancing / instancing | ✅ `InstancedMesh`: ±2.600 pinus hutan, 420 kelapa, 500 batu tebing, lampu jalan |
| PBR textures / layered materials | ✅ `MeshStandardMaterial` + `MeshPhysicalMaterial` clearcoat (cat mobil, air); tekstur albedo prosedural canvas/PNG. Belum ada normal/roughness map terpisah |
| Planar reflection | ✅ Danau memakai `Reflector` Three.js (render target cermin asli). Laut memakai material fisik specular, bukan reflektor penuh (performa) |
| Emissive bloom | ✅ `UnrealBloomPass`; papan nama, lampu, lampu mobil, jendela menyala saat malam |
| Shape grammar | ✅ Gedung kota: podium→tower→atap→unit AC→papan nama→kanopi, parameter acak ter-seed |
| Procedural texture | ✅ Semua tekstur dibuat kode (canvas di game, PIL di generator): aspal+marka, tanah, fasad+jendela, kayu, genteng, sawah |
| Soft shadows + Ambient Occlusion | ✅ Shadow PCFSoft 2048 mengikuti mobil. AO: pendekatan hemisphere light + vertex-color terrain; belum SSAO pass |
| Refraction / translucency / caustics | ⚠️ Pendekatan: air transparan + clearcoat + opacity; belum refraksi/caustics fisik |
| Atmospheric scattering | ⚠️ Pendekatan: kubah langit shader gradien + `FogExp2` + warna matahari; bukan model Bruneton |
| Volumetric clouds / volumetric light | ⚠️ Pendekatan: 60 billboard awan berlapis tekstur prosedural yang melayang; belum ray-marching volumetrik / god-ray pass |
| Photorealistic texture / high-poly modeling | ⚠️ Prosedural low–mid poly dengan detail bentuk (widebody, splitter, wing, livery). Bukan fotorealistik; model mentah OBJ tersedia untuk ditingkatkan di Blender |
| Motion blur | ⚠️ Pendekatan rasa kecepatan: FOV melebar + vignette saat kencang/nitro; bukan per-object motion blur |
| Procedural geometry | ✅ Terrain heightfield, ribbon jalan Catmull-Rom dari trace map, sungai, sawah, semua bangunan & mobil |
| GPU particles / particle system | ✅ Satu pool `THREE.Points` 2.600 partikel: debu tanah, asap drift, cipratan air, percikan tabrakan, nitro; puing 3D beterbangan terpisah |
| Space colonization | ⚠️ Pendekatan: penyebaran pohon memakai scatter ter-seed dengan aturan zona/ketinggian/jarak jalan, bukan algoritma space-colonization untuk cabang |
| Procedural animation | ✅ Roll/pitch body mengikuti lereng & belokan, roda berputar + belok, perahu bergoyang, laut naik-turun, awan melayang |

## Arah peningkatan berikutnya (kalau mau lanjut)

1. Normal/roughness map prosedural + SSAO pass (N8AO) untuk AO asli.
2. Model mobil & bangunan high-poly di Blender dari OBJ mentah yang sudah ada,
   ekspor GLB + tekstur PBR penuh.
3. Godot/Unity/UE5 port memakai `assets/data/road-network.json` + heightmap
   yang sama, untuk volumetrik & caustics asli.
4. AI traffic, balapan checkpoint, dan siklus siang-malam otomatis.
