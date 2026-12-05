# Katalog Skill OpenCode

Kumpulan skill lokal untuk membantu AI Agent memilih alur kerja, menggunakan referensi, dan menjalankan tugas khusus. Setiap skill disimpan dalam folder sendiri dengan `SKILL.md` sebagai titik masuk.

## Menggunakan skill

- **Otomatis:** jelaskan tugas dengan konteks yang cukup; agent akan memilih skill yang deskripsinya cocok.
- **Manual:** sebut nama skill, misalnya `Gunakan @systematic-debugging untuk mencari akar masalah ini.`
- Untuk tugas yang tidak cocok dengan satu skill, agent dapat menggunakan beberapa skill berurutan.

Pastikan file `SKILL.md` tiap skill memiliki metadata `name` dan `description` yang jelas. Deskripsi adalah petunjuk utama bagi agent untuk mengenali kapan skill perlu dipakai. Instruksi rinci, referensi, skrip, dan aset sebaiknya tetap berada di folder skill terkait.

## Katalog

### Rekayasa perangkat lunak

| Skill | Kegunaan |
|---|---|
| `ast-grep` | Pencarian dan perubahan kode berbasis struktur AST. |
| `code-wiki` | Membuat dokumentasi codebase beserta diagram Mermaid. |
| `codebase-inspection` | Mengukur bahasa, LOC, dan komposisi codebase. |
| `requesting-code-review` | Review kualitas dan keamanan sebelum perubahan diajukan. |
| `simplify-code` | Menyederhanakan perubahan kode yang sudah dibuat. |
| `spike` | Eksperimen singkat untuk memvalidasi ide teknis. |
| `subagent-driven-development` | Memecah pekerjaan besar ke sub-agent dengan tahap review. |
| `systematic-debugging` | Menelusuri bug secara bertahap hingga akar masalah. |
| `test-driven-development` | Mengembangkan fitur dengan siklus Red-Green-Refactor. |

### Web, frontend, dan desain

| Skill | Kegunaan |
|---|---|
| `frontend-design` | Membangun antarmuka web yang khas dan siap produksi. Definisi skill tersedia di `SKILL.md` root; belum ditempatkan di folder `frontend-design/`. |
| `frontend-slides` | Membuat presentasi web yang kaya animasi. |
| `kill-ai-slop` | Mengidentifikasi dan memperbaiki pola visual/copy yang generik. |
| `playwright-cli` | Otomasi browser, pengujian, dan inspeksi halaman web. |
| `blocked-page-recovery` | Menangani halaman yang gagal diambil karena 403/429, paywall, WAF, atau bot wall. |

### DevOps dan siklus rilis

| Skill | Kegunaan |
|---|---|
| `cloudflare-temporary-deploy` | Menerbitkan Worker sementara untuk pengujian. |
| `docker-management` | Mengelola container, image, volume, dan Compose. |
| `github` | Mengelola issue, pull request, review, dan repo dengan GitHub CLI. |
| `sdlc-review` | Meninjau handoff Kanban dan kesiapan tahapan rilis. |

### Diagram, video, dan visual

| Skill | Kegunaan |
|---|---|
| `architecture-diagram` | Membuat diagram arsitektur cloud/infra dalam HTML/SVG. |
| `excalidraw` | Membuat diagram bergaya sketsa dalam format Excalidraw. |
| `motion-graphic-video` | Membuat video promo motion-graphic dari screenshot, mockup, atau aset merek. |

### Riset dan produktivitas

| Skill | Kegunaan |
|---|---|
| `arxiv` | Mencari paper akademis di arXiv. |
| `competitor-news-monitor` | Merangkum kabar penting perusahaan kompetitor. |
| `document-to-action-items` | Mengekstrak tugas, tenggat, dan penanggung jawab dari dokumen. |
| `grounded-citations` | Menyusun jawaban berbasis sumber dan sitasi yang dapat diperiksa. |
| `obsidian` | Membaca, mencari, dan mengelola catatan Obsidian. |
| `pdf` | Membaca, mengekstrak, membuat, dan mengolah dokumen PDF. |

### Keamanan

| Skill | Kegunaan |
|---|---|
| `api-security-testing` | Menguji keamanan API REST, GraphQL, atau gRPC. |
| `application-security-testing` | Menentukan dan menjalankan pengujian keamanan lintas aset aplikasi. |
| `ci-security-scanning-with-strix` | Menambahkan pemindaian keamanan ke pipeline CI/CD. |
| `find-security-vulnerabilities-in-code` | Meninjau kode dan membuktikan kerentanan yang dapat dieksploitasi. |
| `fix-security-vulnerabilities-with-strix` | Memperbaiki temuan keamanan Strix dan memverifikasi perbaikannya. |
| `managed-pentesting-with-strix` | Menjalankan pentest terkelola melalui app.strix.ai. |
| `owasp-top-10-testing` | Menguji aplikasi berdasarkan kategori OWASP Top 10. |
| `penetration-testing-with-strix` | Pentest aplikasi, API, situs, atau codebase dengan Strix. |
| `web-app-penetration-testing` | Pengujian black-box menyeluruh untuk aplikasi web. |

> Skill keamanan dapat mengirim permintaan aktif atau menguji target. Pastikan target berada dalam cakupan dan Anda memiliki izin sebelum menjalankannya.

## Contoh permintaan

- `Gunakan @systematic-debugging untuk mencari akar bug kalkulasi diskon ini.`
- `Buat diagram sistem ini dengan @architecture-diagram.`
- `Ekstrak tugas dan tenggat dari SOP ini menggunakan @document-to-action-items.`
- `Tinjau perubahan terakhir dengan @requesting-code-review.`
- `Buat video preview produk dari screenshot ini dengan @motion-graphic-video.`

## Struktur folder

```text
<skill-name>/
├── SKILL.md          # metadata pemicu dan instruksi utama
├── references/       # panduan tambahan (opsional)
├── scripts/          # utilitas yang dipakai skill (opsional)
├── templates/        # template/aset teks (opsional)
└── tests/            # pengujian skrip (opsional)
```

Simpan setiap skill baru di `<skill-name>/SKILL.md`, jangan menaruh arsip atau aset lepas di root. Setelah menambahkan skill, perbarui tabel katalog ini dan pastikan nama folder, metadata `name`, serta deskripsi pemicu konsisten.

## Catatan perapihan

- Paket `motion-graphic-video.skill` sudah diekstrak ke folder `motion-graphic-video/` agar instruksi, skrip, referensi, dan aset berada dalam struktur yang mudah dinavigasi.
- `ui_style_guide.html` masih berupa file lepas di root; tinjau apakah ini aset untuk skill tertentu sebelum memindahkannya.
- `SKILL.md` root berisi definisi `frontend-design`, bukan skill bernama sesuai folder. Jangan ubah atau hapus tanpa memastikan asal-usul dan lisensinya; pindahkan beserta aset lisensi yang dibutuhkan jika ingin menjadikannya skill lokal.
