# NGINX Load Balancing, Docker Scaling, dan Grafana k6

Praktikum mata kuliah Cloud Computing, Telkom University. Satu API Flask dengan beban CPU dijalankan
pada 1, 2, dan 6 replika di belakang NGINX, lalu diuji dengan k6.

```text
k6 -> 127.0.0.1:8152 -> NGINX (round robin) -> backend 1..N (Flask + Gunicorn, port 5000)
```

Kode aplikasi, `compose.yaml`, konfigurasi NGINX, dan skrip k6 berasal dari starter kit praktikum dan
tidak diubah. Yang ditambahkan di sini adalah skrip di `scripts/`, `.env.example`, dan hasil pengujian.

## Parameter

Nilai dihitung dari tiga digit terakhir NIM: X = 152, Y = 52, Z = 2.

| Parameter | Rumus | Nilai |
| --- | --- | --- |
| Host port | 8000 + X | 8152 |
| Iterasi CPU | 150000 + 100 × X | 165200 |
| Replika awal | 2 + (Z mod 2) | 2 |
| Replika scaled | 4 + (Z mod 3) | 6 |
| Peak VU | 30 + Y | 82 |

## Menjalankan

Butuh Docker dengan Compose, k6, `curl`, dan Python 3. Jika akun Anda tidak berada di grup `docker`,
jalankan perintah Docker dan `run_benchmark.sh` dengan `sudo`.

```bash
cp .env.example .env
```

Isi `.env` dengan nilai di atas:

```text
LAB_ID=DEMO
HOST_PORT=8152
WORK_ITERATIONS=165200
PEAK_VUS=82
COMPOSE_PROJECT_NAME=cloud-lab
```

Jalankan stack dan cek pembagian request:

```bash
docker compose up -d --build --scale backend=2
HOST_PORT=8152 scripts/check_distribution.sh 12
```

Benchmark, dengan argumen nama skenario, jumlah replika, dan nomor run:

```bash
scripts/run_benchmark.sh single 1 1
scripts/run_benchmark.sh initial 2 1
scripts/run_benchmark.sh scaled 6 1
python3 scripts/summarize.py
```

Skrip itu mengatur jumlah replika, me-restart NGINX, memastikan semua replika menjawab, melakukan
pemanasan 5 request, menunggu 15 detik, lalu menjalankan k6. Ringkasan tiap run disimpan di `results/`.

## Hasil

Median tiga run per skenario pada VM dengan 5 vCPU dan RAM 11 GB (Ubuntu 22.04, Docker 29.9.1,
k6 2.4.0):

| Replika | Request/s | Rata-rata (ms) | p95 (ms) | Request gagal |
| --- | --- | --- | --- | --- |
| 1 | 28,62 | 1817 | 3074 | 0% |
| 2 | 42,46 | 1155 | 2495 | 0% |
| 6 | 48,25 | 987 | 2517 | 0% |

Semua check lolos, tetapi kesembilan run tidak memenuhi ambang p95 < 300 ms. Dari 1 ke 2 replika
throughput naik 48%. Dari 2 ke 6 replika tambahannya kecil dan p95 tidak membaik. Dugaan saya, 6 replika
dan k6 berebut 5 vCPU di mesin yang sama, tetapi saya tidak mengukur pemakaian CPU selama run.

## Challenge: satu replika dimatikan

Dengan 6 replika, satu container dihentikan. Sebanyak 18 request yang dikirim setelahnya tetap berstatus
200, tetapi satu di antaranya memakan 60 detik: NGINX menunggu replika yang mati sampai timeout, baru
meneruskan request ke replika lain. Setelah container dijalankan lagi dan NGINX di-restart, request
kembali terbagi rata. Log lengkapnya ada di `results/challenge.txt`.

## Keterbatasan

- Semua replika, NGINX, dan k6 berjalan di satu host, yang juga menjalankan container lain.
- Jeda 15 detik antar-run belum cukup untuk menurunkan load average pada run-run terakhir.
- Upstream NGINX statis, sehingga NGINX harus di-restart setiap jumlah replika berubah.
- Ini latihan, bukan setup high availability. NGINX dan host tetap menjadi single point of failure.

## Referensi

- [docker compose up](https://docs.docker.com/reference/cli/docker/compose/up/)
- [NGINX upstream module](https://nginx.org/en/docs/http/ngx_http_upstream_module.html)
- [k6 ramping VUs](https://grafana.com/docs/k6/latest/using-k6/scenarios/executors/ramping-vus/)
- [k6 thresholds](https://grafana.com/docs/k6/latest/using-k6/thresholds/)
