import docx
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

doc = docx.Document()

# Styles
style = doc.styles['Normal']
font = style.font
font.name = 'Arial'
font.size = Pt(11)

# Title
title = doc.add_heading('Laporan Harian Pengembangan GARUDA', 0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER

subtitle = doc.add_paragraph('Gravity Anomaly Reduction Utilizing DEM Analysis')
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
subtitle.runs[0].font.size = Pt(14)
subtitle.runs[0].font.bold = True

doc.add_paragraph('\n')

# 1. Pendahuluan
h1 = doc.add_heading('1. Pendahuluan', level=1)
p_intro = doc.add_paragraph(
    'GARUDA (Gravity Anomaly Reduction Utilizing DEM Analysis) adalah sebuah perangkat lunak (SaaS) '
    'berbasis web app profesional yang dikembangkan untuk mengolah data gravitasi lapangan menjadi Anomali Bouguer Lengkap (CBA). '
    'Aplikasi ini memadukan kemudahan antarmuka Streamlit dengan ketangguhan komputasi NumPy untuk mereduksi '
    'data survei gravitasi menggunakan model elevasi digital (DEMNAS) serta data DGPS.\n\n'
    'Saat ini, aplikasi GARUDA telah berhasil dirilis ke publik secara online dan dapat diakses melalui tautan berikut: '
)
p_intro.add_run('https://garudacba.streamlit.app/').font.color.rgb = RGBColor(0x05, 0x63, 0xC1)

# 2. Log Harian
doc.add_heading('2. Log Harian Pengembangan (18 - 22 Mei)', level=1)

days = [
    ('18 Mei: Inisiasi Proyek & Arsitektur Sistem', 
     'Memulai pembuatan kerangka dasar aplikasi (scaffolding) menggunakan Streamlit. '
     'Menetapkan struktur repositori yang modular dengan memisahkan halaman UI (pages) dan mesin komputasi (modules). '
     'Mengembangkan desain antarmuka modern yang interaktif dengan tema profesional dan penanganan metadata.'),
    
    ('19 Mei: Pengembangan Modul Inti & Koreksi Terrain', 
     'Menulis algoritma reduksi gravitasi standar internasional (Somigliana, FAA, Bouguer Slab). '
     'Fokus utama pada pengembangan modul Terrain Correction (TC) menggunakan metode analitik Prisma Nagy (1966). '
     'Menerapkan sistem komputasi 3-Zona (Near, Inner, Outer) yang meniru standar akurasi Oasis Montaj. '
     'Mengintegrasikan parsing otomatis dari model elevasi DEMNAS berformat GeoTIFF.'),
    
    ('20 Mei: Integrasi DGPS & Fleksibilitas Elevasi', 
     'Menambahkan fitur pemilihan sumber elevasi hibrida (Hybrid), memungkinkan pengguna untuk mencampur '
     'data DGPS lapangan dengan elevasi DEMNAS untuk titik-titik yang kosong. '
     'Menemukan dan memperbaiki sebuah bug matematis kritis pada penerapan rumus kuadran fungsi arctan2 Python '
     'yang menyebabkan nilai koreksi terrain melonjak (bombastis) saat stasiun berada di atas lembah, dan mengubahnya ke principal arctan.'),
     
    ('21 Mei: Pengujian Lapangan & Deployment Web', 
     'Menyelesaikan integrasi sensor GPS perangkat keras (smartphone/laptop) secara langsung melalui web API (Geolocation API). '
     'Memperbaiki masalah asynchronous event (caching state) pada tombol Streamlit agar titik koordinat '
     'Lattitude, Longitude, Elevasi, dan Waktu dapat diambil secara presisi dalam sekali tekan. '
     'Melakukan push versi stabil ke GitHub dan menghubungkannya dengan Streamlit Community Cloud untuk deployment publik.'),
     
    ('22 Mei: Evaluasi & Dokumentasi Komprehensif', 
     'Melakukan stress test menggunakan data dummy Lembang. Memastikan aliran data berjalan dari Data Input '
     'hingga eksport format CSV/Excel. Penyusunan laporan teknis dan algoritma harian, serta persiapan serah terima proyek.')
]

for title, desc in days:
    p = doc.add_paragraph()
    p.add_run(title).bold = True
    p.add_run(f'\n{desc}')

doc.add_page_break()

# 3. Logika Algoritma
doc.add_heading('3. Logika Algoritma Pemrosesan Gravitasi', level=1)

p_algo = doc.add_paragraph('Pemrosesan gravitasi pada GARUDA berjalan melalui pipeline ketat yang secara otomatis '
                           'mereduksi pembacaan alat mentah (Gread) menjadi Anomali Bouguer Lengkap (CBA). Berikut adalah urutan logikanya:')

algos = [
    ('1. Drift Correction (Koreksi Apungan)', 'Menghitung penyimpangan alat terhadap waktu. Diasumsikan linear antara waktu pembukaan dan penutupan Base Station.'),
    ('2. Observed Gravity (Gobs)', 'Mengikatkan pembacaan stasiun lapangan yang sudah terkoreksi drift dengan nilai gravitasi absolut (Absolute Gravity) dari Base Station.'),
    ('3. Normal Gravity (γ)', 'Menggunakan Formula Gravitasi Internasional berbasis elipsoid GRS80 (Somigliana) berdasarkan nilai Lintang (Latitude) stasiun untuk mencari percepatan teoretis akibat bentuk bumi.'),
    ('4. Free Air Anomaly (FAA)', 'Mengkoreksi perbedaan jarak stasiun ke referensi ekuipotensial laut (ketinggian) menggunakan konstanta gradien vertikal (0.3086 mGal/m).'),
    ('5. Simple Bouguer Anomaly (SBA)', 'Menghilangkan efek tarikan massa batuan teoretis di bawah stasiun dengan mengasumsikannya sebagai lempeng tak terhingga setebal elevasi stasiun (densitas standar 2.67 g/cm³).'),
    ('6. Terrain Correction (TC) - Nagy Prism', 'Ini adalah inti komputasi GARUDA. Menghitung efek massa topografi gunung/lembah nyata di sekitar stasiun yang tidak terwakili oleh lempeng Bouguer tak terhingga. Modul membagi radius komputasi ke dalam 3 Zona: Zona Dekat (segitiga miring), Zona Dalam (16 sel resolusi tinggi), dan Zona Luar (downsample). Perhitungan matematis eksak (closed-form) Prisma Nagy 1966 digunakan untuk kalkulasi volumetrik.'),
    ('7. Complete Bouguer Anomaly (CBA)', 'Anomali Bouguer Sederhana ditambahkan dengan Koreksi Terrain (selalu bernilai positif karena gunung menarik ke atas, lembah menarik ke bawah - keduanya menambah SBA).')
]

for title, desc in algos:
    p = doc.add_paragraph(style='List Bullet')
    p.add_run(title).bold = True
    p.add_run(f': {desc}')

doc.add_paragraph('\n')

# 4. Diagram Implementation Plan
doc.add_heading('4. Diagram Implementation Plan (Arsitektur)', level=1)
doc.add_paragraph('Berikut adalah rute dan aliran data arsitektur aplikasi GARUDA (sebagai representasi diagram alir):')

flowchart = """
[ M U L A I ]
      |
      v
[ PAGE 1: Data Input ] 
  --> Modul: loop.py
  --> Mengumpulkan metadata base station.
  --> Menerima input lapangan (Lat, Lon, Waktu, Elevasi opsional) baik via CSV atau sensor GPS Device.
      |
      v
[ PAGE 2: DEM Viewer ]
  --> Modul: dem.py
  --> Mengimpor DEMNAS (GeoTIFF).
  --> Raster metadata di-cache di memori untuk akses kecepatan tinggi.
      |
      v
[ PAGE 3: Processing Engine ]
  --> Modul: gravity.py & terrain.py
  --> Menentukan sumber elevasi (Hybrid: DGPS + DEMNAS).
  --> Melakukan koreksi Gobs, FAA, Bouguer Lempeng.
  --> Menghitung Prisma Terrain Correction secara paralel (vektorisasi numpy).
  --> Menerbitkan tabel Complete Bouguer Anomaly (CBA).
      |
      v
[ PAGE 4: Results & Visualisasi ]
  --> Modul: export.py
  --> Pemetaan geospasial anomali (Scatter Plot Interaktif Plotly).
  --> Mengunduh Data Ekspor (CSV/Excel).
      |
      v
[ S E L E S A I ]
"""

p_diagram = doc.add_paragraph(flowchart)
p_diagram.style.font.name = 'Courier New'
p_diagram.style.font.size = Pt(10)

doc.add_paragraph('\nLaporan ini disusun secara otomatis oleh sistem sebagai dokumentasi resmi pengakhiran modul utama proyek GARUDA.')

# Save Document
doc.save('Laporan_Harian_GARUDA.docx')
print("Document saved successfully.")
