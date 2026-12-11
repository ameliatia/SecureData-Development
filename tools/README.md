# Python Automation Tools
Jalankan dari root project dengan venv aktif. Inisialisasi database dengan menjalankan app.py terlebih dahulu. Gunakan data dummy dan akun demo Andi (ID 2).
| Perintah | Fungsi |
|---|---|
| `python tools/security_test.py` | Pemeriksaan koneksi dan autentikasi HTTP; server lokal harus aktif |
| `python tools/actual_test.py` | Pengujian status HTTP aktual melalui Flask Test Client |
| `python tools/response_time_test.py` | Pengukuran waktu respons melalui Flask Test Client |
| `python tools/integration_test.py` | Simulasi integrasi tools, bukan eksperimen aktual |

`test_cases.py` mendefinisikan skenario; `report_generator.py` menghasilkan CSV. Hasil disimpan di `tools/results/`. Masukkan password demo ketika diminta. Untuk Flask Test Client, server terpisah tidak diperlukan setelah database diinisialisasi.

## Tools tambahan Development
```powershell
python tools/performance_test.py
python tools/comparison_report.py
python tools/performance_comparison.py
```
Salin CSV aktual Baseline (security_test_baseline_flask_test_*.csv dan response_time_vulnerable_*.csv) ke results Development sebelum perbandingan. Skrip memilih laporan terbaru berdasarkan mode; pastikan file terpilih berasal dari eksperimen yang ingin dibandingkan. Jangan gunakan CSV simulasi sebagai hasil aktual. Arsipkan hasil lama sebelum pengukuran baru.