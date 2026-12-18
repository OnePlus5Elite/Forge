# Privasi

Versi 2 · 18 Oktober 2026 · Berlaku untuk Hefesto 0.7.6 dan seterusnya.

## Intinya

Hefesto tidak mengumpulkan data Anda. Tidak ada akun, tidak ada penghitung penggunaan, tidak ada iklan atau analitik, dan tidak ada server proyek yang menerima apa yang Anda lakukan di aplikasi. Semuanya tetap di ponsel Anda, kecuali yang Anda kirim keluar sendiri, dan di sini tertulis, poin demi poin, kapan hal itu terjadi.

## Apa yang disimpan di ponsel Anda

- Proyek Anda, berkas-berkasnya, obrolannya dengan agen, memorinya (MEMORIA.md) dan tempat sampahnya, di ruang privat aplikasi.
- Pengaturan Anda: tampilan, bahasa, agen pilihan, tema tersimpan, latar dan sampul (dari gambar yang dipilih disimpan salinan berukuran kecil).
- Kunci AI Anda dan kunci sumber Perpustakaan, serta akses GitHub jika Anda menghubungkannya, terenkripsi dan dikecualikan dari cadangan Android.
- Lingkungan Linux, alat Agora, dan model yang Anda pasang.
- Log aktivitas aplikasi dan laporan penutupan tak terduga, agar Anda bisa memeriksa kegagalan. Tidak keluar dari sana kecuali Anda mengirimnya.

Tidak satu pun dari ini dikirim ke mana pun dengan sendirinya. Saat aplikasi dihapus, Android menghapus semuanya.

## Kapan sesuatu keluar dari ponsel

Hanya saat Anda memintanya, dan selalu kepada pihak yang Anda pilih:

- Agen dengan kunci AI Anda: permintaan Anda, konteks proyek yang perlu dibaca agen, dan lampiran yang Anda berikan dikirim ke penyedia kunci tersebut (OpenAI, Google, Anthropic, OpenRouter, atau yang Anda atur), sesuai ketentuannya. Hefesto tidak melihat atau menyimpan percakapan itu di luar ponsel Anda.
- Agen eksternal (Antigravity, OpenCode, dll.): Anda memasangnya dari Agora dan mereka berbicara dengan layanannya sendiri memakai akun Anda. Ketentuan mereka yang berlaku.
- Model lokal: berjalan di ponsel. Mengunduhnya adalah koneksi ke Hugging Face; menggunakannya tidak terhubung ke mana pun.
- GitHub: mengkloning, mengunggah perubahan, atau membuka pull request memakai akun GitHub Anda. Agar tidak menaruh rahasia di aplikasi, pertukaran otorisasi melewati perantara kecil milik proyek (Cloudflare Worker) yang menyimpan status langkah itu selama lima menit lalu menghapusnya; ia tidak pernah melihat kode atau berkas Anda.
- Agora dan Perpustakaan: mengunduh alat atau materi adalah koneksi ke server tempatnya berada (GitHub, repositori Ubuntu, Hugging Face, Sketchfab, Pexels, Pixabay, Freesound, Poly Haven…). Sumber dengan kunci memakai kunci yang Anda masukkan.
- Pemeriksaan versi baru: satu permintaan ke GitHub untuk daftar versi yang diterbitkan. Tidak membawa apa pun milik Anda selain yang dibawa setiap koneksi (alamat IP Anda).
- Melaporkan masalah: Anda yang mengirimnya. Berisi tulisan Anda, versi Hefesto dan Android, model ponsel, memori, agen aktif, dan baris-baris terakhir log. Kunci, token, dan kata sandi disamarkan sebelum dikirim, meski Anda menempelkannya tanpa sengaja. Anda melihat teks lengkap sebelum mengirim. Laporan tiba di surel penulis melalui layanan formulir; Anda juga bisa menyalin atau membagikannya dengan cara apa pun alih-alih mengirim.
- Mendukung proyek: tombol membuka halaman Ko-fi di peramban Anda. Apa yang terjadi di sana adalah urusan Ko-fi dan Anda.

## Izin

- Internet: untuk semua hal di atas.
- Mikrofon: hanya untuk mendikte di obrolan, dengan pengenalan suara ponsel Anda. Diminta saat pertama kali menyentuh mikrofon dan boleh ditolak: aplikasi tetap berjalan.
- Notifikasi: untuk memberi tahu saat agen selesai, meminta izin, atau gagal, dan untuk terus bekerja saat layar mati.
- Kamera: Hefesto tidak meminta izin kamera. «Ambil foto» membuka aplikasi kamera ponsel dan menerima fotonya.
- Berkas: Hefesto memakai pemilih Android. Hanya menyentuh berkas yang Anda pilih untuk dibuka, diimpor, atau diekspor.
- Memasang aplikasi: agar Anda bisa memasang APK yang Anda kompilasi. Selalu melalui pemasang Android.
- Tanpa batas baterai (opsional): agar Android tidak memotong kompilasi atau jawaban panjang.

## Anak-anak

Hefesto tidak ditujukan untuk usia di bawah 16 tahun dan tidak meminta data dari siapa pun.

## Hak Anda

Karena Hefesto tidak menyimpan data Anda di mana pun, tidak ada yang perlu diminta atau dihapus di luar ponsel Anda. Untuk menghapus yang ada di dalam: hapus proyek yang Anda mau, kosongkan log dari Pengaturan › Bantuan, atau hapus aplikasi. Jika Anda mengirim laporan dan ingin dihapus, tulis dari Pengaturan › Bantuan dan laporan itu dihapus.

## Perubahan

Jika teks ini berubah, nomor versi dan tanggalnya berubah, dan aplikasi menampilkannya bersama kabar baru versi. Versi sebelumnya tetap ada di riwayat repositori publik.

## Kontak

Pengaturan › Bantuan › Laporkan masalah, atau repositori publik Hefesto di GitHub.
