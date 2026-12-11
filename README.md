# SecureData — Capstone Project
Aplikasi web lokal untuk eksperimen IDOR dan perlindungan data sensitif.
Gunakan hanya di komputer sendiri dengan data dummy. Jangan deploy mode vulnerable ke internet.

## 1. Persiapan (Windows)
Buka terminal di folder `SecureData`, lalu jalankan:
```powershell
py -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
Buka `http://127.0.0.1:5000`.

## 2. Akun demo
| Role   | Email                 | Password  |
|---     |---                    |---        |
| Admin  | admin@securedata.test | Admin123! |
| User 1 | andi@securedata.test  | User123!  |
| User 2 | siti@securedata.test  | User123!  |
| User 3 | budi@securedata.test  | User123!  |
Semua akun menggunakan data sintetis/dummy.

## 3. Uji IDOR (mode vulnerable)
Mode default adalah `vulnerable`. Login sebagai Andi, buka menu **Direktori Pengguna**,
lalu klik detail Siti. Aplikasi akan menampilkan data Siti meskipun Andi bukan pemiliknya.
Untuk demonstrasi parameter tampering, perhatikan URL `/user/2` dan ubah angka ID.

## 4. Aktifkan kontrol akses (mode secured)
Hentikan server dengan `Ctrl+C`, lalu jalankan:
```powershell
$env:APP_MODE="secured"
python app.py
```
Login kembali sebagai Andi dan coba akses `/user/3`. Server akan mengembalikan HTTP 403.
Mode ini merupakan kontrol akses awal; tahap berikutnya akan menambahkan enkripsi data
nama/email/nomor HP di database serta pengujian otomatis.

Untuk kembali ke mode vulnerable:

```powershell
$env:APP_MODE="vulnerable"
python app.py
```

## 5. Catatan implementasi
- Password selalu disimpan menggunakan password hashing, bukan plaintext.
- Pada starter ini, nama/email/nomor HP masih plaintext sebagai baseline eksperimen.
- SQLite dibuat otomatis pada eksekusi pertama di `database/securedata.db`.
- Jangan gunakan data pribadi sungguhan.
- `debug=True` hanya untuk pengembangan lokal.

# SecureData — Development (Secured)
Capstone: Integrasi Pengujian Kerentanan IDOR dan Enkripsi Kriptografi untuk Perlindungan Data Sensitif pada Aplikasi Web.
Aplikasi Flask/SQLite lokal dengan autentikasi, kontrol akses berbasis peran dan kepemilikan, AES-256-GCM untuk nama/email/telepon, HMAC-SHA256 blind index untuk pencarian email, serta password hashing. Mode secured ditetapkan langsung pada app.py.

## Instalasi (Windows PowerShell)
Jalankan dari root project masing-masing. Gunakan virtual environment terpisah.
```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip check
```
## Konfigurasi dan database
Jika sudah memiliki database terenkripsi, pertahankan `.env` asli secara privat. Jangan mengganti AES_KEY atau HMAC_KEY tanpa prosedur migrasi kunci. Untuk instalasi baru dengan database kosong, salin `.env.example` menjadi `.env`, lalu isi SECRET_KEY dengan nilai acak dan AES_KEY serta HMAC_KEY dengan dua nilai Base64 acak yang berbeda (masing-masing 32 byte sebelum encoding).
```powershell
python -c "import secrets; print(secrets.token_hex(32))"
python -c "import secrets,base64; print(base64.b64encode(secrets.token_bytes(32)).decode())"
```
Jalankan perintah kedua dua kali. Jangan membagikan hasilnya. Untuk instalasi baru, gunakan folder kerja terpisah tanpa database lama. Jangan hapus database asli. `python app.py` membuat database terenkripsi dan akun demo jika database kosong. `migrate_db.py` hanya untuk migrasi salinan database plaintext yang sesuai, bukan untuk dijalankan ulang pada database terenkripsi.
```powershell
python app.py
```
Buka http://127.0.0.1:5000. Aplikasi berjalan lokal dengan debug=False.

## Struktur dan keamanan
- `app.py`: route, autentikasi, otorisasi dan akses SQLite.
- `crypto_utils.py`: AES-GCM dengan nonce acak 12 byte, tag 16 byte, encoding Base64; HMAC email ternormalisasi.
- `migrate_db.py`: migrasi database lama.
- `templates/`, `static/`: antarmuka.
- `test_crypto.py`, `test_blind_index.py`, `test_integrity.py`: pengujian kriptografi.
- `tools/`: pengujian otomatis dan laporan CSV.
Enkripsi tidak memperbaiki IDOR secara langsung; otorisasi dan enkripsi melindungi lapisan berbeda. Jangan distribusikan `.env` atau backup plaintext. Aplikasi ini prototipe lokal, bukan sistem produksi.

## Pengujian
Lihat [tools/README.md](tools/README.md). Jalankan aplikasi sekali untuk inisialisasi database sebelum pengujian. Gunakan akun demo Andi dengan ID 2 untuk skenario otomatis. Simpan hasil aktual terpisah dari simulasi.

## Ringkasan eksperimen terdahulu
Baseline 3/6 dan Secured 6/6 memenuhi status HTTP yang diharapkan. Tiga skenario akses tanpa kewenangan ditolak pada Secured. Pengukuran kriptografi: 7.000 iterasi; waktu respons: 1.200 iterasi kedua versi. Overhead mean GET terbesar 0,746 ms (38,62%). Hasil bersifat deskriptif; kesetaraan dataset saat pengukuran belum terverifikasi dan Flask Test Client tidak mengukur latensi jaringan.
