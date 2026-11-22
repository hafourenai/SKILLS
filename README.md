# 📚 Katalog Skills OpenCode

Koleksi instruksi keahlian (*skills*) yang terpasang di OpenCode untuk membantu berbagai tugas pemrograman, analisis, pembuatan diagram, hingga produktivitas harian.

---

## 💡 Cara Menggunakan Skill di OpenCode

Ada 2 cara praktis untuk menggunakan skill ini:
1. **Otomatis**: OpenCode akan otomatis mendeteksi dan mengaktifkan skill yang relevan saat Anda memberikan instruksi (misal: Anda minta debug bug aneh, AI otomatis membaca skill `systematic-debugging`).
2. **Manual (Direkomendasikan jika ingin spesifik)**: Cukup sebut nama skill dengan awalan tanda `@` pada chat Anda.
   > **Contoh:**  
   > *"Tolong buatkan diagram sistem backend kita pakai format @excalidraw"*  
   > *"Kode ini ada error intermittent, coba telusuri pakai @systematic-debugging"*

---

## 🛠️ Daftar Kategori & Keahlian

### 💻 1. Pemrograman & Debugging (Software Engineering)

| Skill | Fungsi Singkat | Kapan Digunakan? |
| :--- | :--- | :--- |
| **`systematic-debugging`** | Investigasi bug 4 tahap terstruktur | Saat menghadapi bug rumit. AI dipaksa mencari akar masalah (root cause) sebelum asal mengubah kode. |
| **`test-driven-development`** | Pendekatan TDD (Red-Green-Refactor) | Saat ingin membuat fitur baru dengan alur: tulis test gagal dulu -> buat implementasi -> refactor. |
| **`codebase-inspection`** | Analisis kesehatan & metrik codebase | Ingin tahu statistik total baris kode (LOC), proporsi bahasa, atau rasio komentar di repositori. |
| **`github`** | Otomasi GitHub via CLI (`gh`) | Membuat PR, membaca issue, submit code review, atau mengecek status CI tanpa buka browser. |
| **`requesting-code-review`** | Review pra-commit & quality check | Mengecek keamanan dan kualitas kode Anda sebelum di-push atau di-merge ke branch utama. |
| **`simplify-code`** | Merapikan & menyederhanakan kode | Menghapus kode berulang (redundant) atau logika yang terlalu rumit setelah fitur selesai dibuat. |
| **`spike`** | Riset & prototipe cepat (*throwaway*) | Ingin mencoba ide atau library baru untuk uji kelayakan teknis sebelum komitmen ke codebase utama. |
| **`subagent-driven-development`** | Eksekusi tugas paralel terstruktur | Memecah tugas besar menjadi sub-tugas yang dikerjakan oleh beberapa sub-agent dengan review bertahap. |
| **`ast-grep`** | Pencarian kode berbasis struktur AST | Mencari atau mengubah pola sintaksis kode yang kompleks (lebih pintar daripada pencarian Regex biasa). |
| **`code-wiki`** | Pembuatan dokumentasi otomatis | Mengubah codebase yang ada menjadi dokumentasi wiki lengkap dengan diagram alur (Mermaid). |

---

### 🚀 2. DevOps & Web Scraping

| Skill | Fungsi Singkat | Kapan Digunakan? |
| :--- | :--- | :--- |
| **`docker-management`** | Kontrol kontainer & Docker Compose | Membangun image, menyalakan/mematikan container, debugging log container, atau merapikan volume. |
| **`sdlc-review`** | Validasi siklus rilis (SDLC) | Memastikan checklist tahapan sprint, Kanban, atau tiket sudah memenuhi kriteria sebelum deploy. |
| **`cloudflare-temporary-deploy`** | Uji coba live Cloudflare Worker | Deploy aplikasi ringan atau API mock ke Cloudflare secara sementara tanpa perlu login akun rumit. |
| **`blocked-page-recovery`** | Mengatasi web scraping yang gagal | Solusi saat mengambil konten web tapi terhalang error 403, 429 (rate limit), WAF, Cloudflare, atau bot detection. |

---

### 🎨 3. Diagram & Desain Visual

| Skill | Fungsi Singkat | Kapan Digunakan? |
| :--- | :--- | :--- |
| **`architecture-diagram`** | Diagram arsitektur cloud/infra | Membuat visualisasi arsitektur modern bertema gelap (*dark-mode*) berbasis SVG/HTML interaktif. |
| **`excalidraw`** | Diagram bergaya goresan tangan | Membuat diagram sistem, flowchart, atau sequence diagram berformat JSON yang bisa langsung dibuka di [excalidraw.com](https://excalidraw.com). |
| **`frontend-design`** | Pembuatan antarmuka web (UI) | Mendesain halaman web atau komponen modern berkualitas tinggi tanpa kesan template AI generik. |
| **`kill-ai-slop`** | Merapikan gaya desain/copywriting | Menghilangkan elemen visual atau teks yang tampak murahan/khas template bot AI. |
| **`frontend-slides`** | Presentasi berbasis HTML | Membuat slide deck presentasi interaktif dan animasi cantik berbasis web. |

---

### 📑 4. Riset & Produktivitas

| Skill | Fungsi Singkat | Kapan Digunakan? |
| :--- | :--- | :--- |
| **`document-to-action-items`** | Ekstraksi tugas dari dokumen | Merangkum notulen rapat, kontrak, atau dokumen panjang menjadi to-do list, deadline, dan PIC yang jelas. |
| **`pdf`** | Olah data file PDF | Membaca PDF, OCR gambar scan, merge beberapa PDF, hingga mengekstrak teks dari laporan PDF. |
| **`obsidian`** | Sinkronisasi catatan ke Obsidian | Mengelola dan membuat catatan terhubung (Markdown links) langsung ke dalam folder vault Obsidian Anda. |
| **`arxiv`** | Pencarian riset & paper akademis | Mencari publikasi ilmiah, abstrak penelitian AI/Machine Learning, dan paper terkini dari arXiv. |
| **`grounded-citations`** | Jawaban berfakta dengan sitasi | Memastikan hasil riset atau penjelasan teknis disertai bukti link dan sumber rujukan yang valid. |
| **`competitor-news-monitor`** | Pantau pergerakan kompetitor | Membuat ringkasan berita, rilis produk, atau kabar bisnis terbaru dari perusahaan tertentu. |

---

### 🛡️ 5. Pengujian Keamanan (Security Testing)

| Skill | Fungsi Singkat | Kapan Digunakan? |
| :--- | :--- | :--- |
| **`api-security-testing`** | Pentest endpoint REST / GraphQL | Mengecek celah keamanan API seperti BOLA/IDOR, kebocoran data, dan otentikasi. |
| **`find-security-vulnerabilities-in-code`** | Audit keamanan kode sumber | Mendeteksi SQL Injection, XSS, kebocoran kredensial, atau celah logic di kode lokal. |
| **`web-app-penetration-testing`** | Pengujian website menyeluruh | Mencari kerentanan web end-to-end lengkap dengan bukti konsep (*proof of concept*). |
| **`owasp-top-10-testing`** | Pengujian standar OWASP | Mengaudit aplikasi terhadap daftar risiko keamanan 10 besar standar dunia. |
| **`playwright-cli`** | Otomasi browser & E2E test | Menjalankan pengujian fungsional web di browser sungguhan secara otomatis. |

---

## 📌 Contoh Perintah Cepat

- **Ingin perbaiki bug:**  
  > *"Tolong bantu telusuri bug ini dengan @systematic-debugging: fungsi kalkulasi diskon menghasilkan nilai minus."*
- **Ingin buat arsitektur:**  
  > *"Buatkan arsitektur microservices untuk sistem e-commerce dalam bentuk @architecture-diagram."*
- **Ingin merapikan dokumen:**  
  > *"Tolong baca dokumen SOP ini dan ekstrak tugas-tugas pentingnya memakai @document-to-action-items."*
- **Ingin audit kode sebelum commit:**  
  > *"Coba review perubahan terakhir di git branch ini dengan @requesting-code-review."*
