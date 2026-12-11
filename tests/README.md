# Pengujian kriptografi dan keamanan
Dari root Development, dengan venv aktif dan .env yang valid:
```powershell
python test_crypto.py
python test_blind_index.py
python test_integrity.py
```
Ketiga skrip berada di root, bukan folder tests. Pengujian akses dan performa tersedia di tools; lihat ../tools/README.md. Hasil manual perlu evidence terpisah.
Folder ini disiapkan untuk skrip pengujian otomatis IDOR dan enkripsi pada tahap berikutnya.
