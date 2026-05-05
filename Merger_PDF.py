from pypdf import PdfReader, PdfWriter, PaperSize
import os
from io import BytesIO
from PIL import Image

# List file PDF 
pdf_files = [
    "pdf1.pdf",
    "pdf2.pdf"
]

# Request User 
resize_choice = input("Apakah ingin menyamakan ukuran halaman ke A4? (y/n): ").lower()
compress_choice = input("Apakah ingin kompres standar? (y/n): ").lower()
target_mb_input = input("Berapa target ukuran maksimal file (MB)? (Contoh: 2, kosongkan jika tidak ingin kompres gambar): ")

target_mb = None
if target_mb_input.strip():
    try:
        target_mb = float(target_mb_input)
    except ValueError:
        print("Input tidak valid, kompresi gambar dilewati.")

writer = PdfWriter()
target_width = PaperSize.A4.width
target_height = PaperSize.A4.height

# Kualitas gambar jika ada target MB
# Jika target kecil, akan digunakan kualitas rendah
quality = 50 
if target_mb:
    if target_mb <= 1: quality = 30
    elif target_mb <= 2: quality = 50
    else: quality = 70

print("\nSedang memproses... Harap tunggu, ini mungkin memakan waktu jika mengompres gambar.")

for pdf_file in pdf_files:
    if not os.path.exists(pdf_file):
        print(f"Peringatan: File {pdf_file} tidak ditemukan, dilewati.")
        continue
        
    reader = PdfReader(pdf_file)
    for page in reader.pages:
        if resize_choice == 'y':
            # Skala halaman asli sebelum masuk ke writer
            page.scale_to(width=target_width, height=target_height)
        new_page = writer.add_page(page)
        
        # Kompres Gambar (Maksimal) - Harus dilakukan setelah masuk ke writer
        if target_mb:
            try:
                for img_info in new_page.images:
                    img = Image.open(BytesIO(img_info.data))
                    
                    # Konversi ke RGB untuk JPEG
                    if img.mode in ("RGBA", "P"):
                        img = img.convert("RGB")
                    
                    # DOWNSAMPLING: Jika target kecil, perkecil resolusi gambar
                    if target_mb:
                        if target_mb <= 1:
                            max_dim = 1500 
                        elif target_mb <= 2:
                            max_dim = 2000
                        else:
                            max_dim = 3000
                            
                        if max(img.size) > max_dim:
                            img.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)

                    img_info.replace(img, quality=quality, optimize=True)
            except Exception as e:
                pass
        
        if compress_choice == 'y':
            new_page.compress_content_streams()

if compress_choice == 'y' or target_mb:
    writer.compress_identical_objects()

# Simpan hasil gabungan
output_filename = "merged.pdf"
with open(output_filename, "wb") as f:
    writer.write(f)

# Cek hasil akhir
final_size_mb = os.path.getsize(output_filename) / (1024 * 1024)

print(f"\nSelesai! PDF berhasil digabung ke '{output_filename}'.")
print(f"Ukuran akhir: {final_size_mb:.2f} MB")

if target_mb and final_size_mb > target_mb:
    print(f"Catatan: Ukuran masih di atas {target_mb} MB. Anda bisa mencoba menjalankan ulang dengan target lebih kecil.")
elif target_mb:
    print(f"Berhasil mencapai target di bawah {target_mb} MB!")