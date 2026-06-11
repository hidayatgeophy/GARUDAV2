import docx
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

def set_cell_background(cell, fill):
    """Set background color of a table cell."""
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), fill)
    tcPr.append(shd)

doc = docx.Document()

# --- STYLES ---
style = doc.styles['Normal']
font = style.font
font.name = 'Calibri'
font.size = Pt(11)

# --- TITLE PAGE ---
title = doc.add_heading('LAPORAN HARIAN PENGEMBANGAN GARUDA', 0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
title.runs[0].font.color.rgb = RGBColor(0, 51, 102) # Dark Blue

subtitle = doc.add_paragraph('Gravity Anomaly Reduction Utilizing DEM Analysis\n')
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
subtitle.runs[0].font.size = Pt(14)
subtitle.runs[0].font.bold = True
subtitle.runs[0].font.color.rgb = RGBColor(102, 102, 102)

doc.add_paragraph('\n')

# --- 1. PENDAHULUAN ---
h1 = doc.add_heading('1. Pendahuluan', level=1)
h1.runs[0].font.color.rgb = RGBColor(0, 102, 204)

p_intro = doc.add_paragraph(
    'GARUDA (Gravity Anomaly Reduction Utilizing DEM Analysis) adalah sebuah perangkat lunak (SaaS) '
    'berbasis web app profesional yang dikembangkan untuk mengolah data gravitasi lapangan menjadi Anomali Bouguer Lengkap (CBA). '
    'Aplikasi ini memadukan kemudahan antarmuka Streamlit dengan ketangguhan komputasi NumPy untuk mereduksi '
    'data survei gravitasi menggunakan model elevasi digital (DEMNAS) serta data DGPS.\n\n'
    'Saat ini, aplikasi GARUDA telah berhasil dirilis ke publik secara online dan dapat diakses melalui tautan berikut: '
)
run_link = p_intro.add_run('https://garudacba.streamlit.app/')
run_link.font.color.rgb = RGBColor(0, 102, 204)
run_link.font.underline = True

doc.add_paragraph('\n')

# --- 2. LOG HARIAN ---
h2 = doc.add_heading('2. Log Harian Pengembangan (18 - 22 Mei 2026)', level=1)
h2.runs[0].font.color.rgb = RGBColor(0, 102, 204)

days = [
    ('18 Mei: Inisiasi Proyek & Arsitektur Sistem', 
     'Memulai pembuatan kerangka dasar aplikasi (scaffolding) menggunakan Streamlit. Menetapkan struktur repositori yang modular dengan memisahkan halaman UI (pages) dan mesin komputasi (modules). Mengembangkan desain antarmuka modern yang interaktif dengan tema profesional dan penanganan metadata.'),
    
    ('19 Mei: Pengembangan Modul Inti & Koreksi Terrain', 
     'Menulis algoritma reduksi gravitasi standar internasional (Somigliana, FAA, Bouguer Slab). Fokus utama pada pengembangan modul Terrain Correction (TC) menggunakan metode analitik Prisma Nagy (1966). Menerapkan sistem komputasi 3-Zona (Near, Inner, Outer) yang meniru standar akurasi Oasis Montaj. Mengintegrasikan parsing otomatis dari model elevasi DEMNAS berformat GeoTIFF.'),
    
    ('20 Mei: Integrasi DGPS & Fleksibilitas Elevasi', 
     'Menambahkan fitur pemilihan sumber elevasi hibrida (Hybrid), memungkinkan pengguna untuk mencampur data DGPS lapangan dengan elevasi DEMNAS untuk titik-titik yang kosong. Menemukan dan memperbaiki sebuah bug matematis kritis pada penerapan rumus kuadran fungsi arctan2 Python yang menyebabkan nilai koreksi terrain melonjak (bombastis) saat stasiun berada di atas lembah, dan mengubahnya ke principal arctan.'),
     
    ('21 Mei: Pengujian Lapangan & Deployment Web', 
     'Menyelesaikan integrasi sensor GPS perangkat keras (smartphone/laptop) secara langsung melalui web API (Geolocation API). Memperbaiki masalah asynchronous event (caching state) pada tombol Streamlit agar titik koordinat Lattitude, Longitude, Elevasi, dan Waktu dapat diambil secara presisi dalam sekali tekan. Melakukan push versi stabil ke GitHub dan menghubungkannya dengan Streamlit Community Cloud untuk deployment publik.'),
     
    ('22 Mei: Evaluasi & Dokumentasi Komprehensif', 
     'Melakukan stress test menggunakan data dummy Lembang. Memastikan aliran data berjalan dari Data Input hingga eksport format CSV/Excel. Penyusunan laporan teknis dan algoritma harian, serta persiapan serah terima proyek.')
]

for title_text, desc in days:
    p = doc.add_paragraph()
    r = p.add_run(f"■ {title_text}")
    r.bold = True
    r.font.color.rgb = RGBColor(0, 153, 153) # Teal
    p.add_run(f'\n{desc}')

doc.add_page_break()

# --- 3. LOGIKA ALGORITMA ---
h3 = doc.add_heading('3. Logika Algoritma Pemrosesan Gravitasi', level=1)
h3.runs[0].font.color.rgb = RGBColor(0, 102, 204)

doc.add_paragraph('Pemrosesan gravitasi pada GARUDA berjalan melalui pipeline ketat yang secara otomatis '
                  'mereduksi pembacaan alat mentah (Gread) menjadi Anomali Bouguer Lengkap (CBA). Berikut adalah urutan logikanya:')

algos = [
    ('1. Drift Correction', 'Menghitung penyimpangan alat terhadap waktu. Diasumsikan linear antara waktu pembukaan dan penutupan Base Station.'),
    ('2. Observed Gravity (Gobs)', 'Mengikatkan pembacaan stasiun lapangan yang sudah terkoreksi drift dengan nilai absolut Base Station.'),
    ('3. Normal Gravity (γ)', 'Menggunakan Formula Gravitasi Internasional berbasis elipsoid GRS80 (Somigliana).'),
    ('4. Free Air Anomaly (FAA)', 'Mengkoreksi elevasi stasiun menggunakan konstanta gradien vertikal (0.3086 mGal/m).'),
    ('5. Simple Bouguer (SBA)', 'Menghilangkan efek lempeng tak terhingga setebal elevasi stasiun (densitas standar 2.67 g/cm³).'),
    ('6. Terrain Correction (TC)', 'Inti komputasi GARUDA. Menghitung efek topografi dengan 3 Zona (Zona Dekat, Zona Dalam, Zona Luar) menggunakan formula Prisma Nagy 1966.'),
    ('7. Complete Bouguer (CBA)', 'SBA ditambahkan dengan nilai TC (selalu positif) untuk mendapatkan CBA final.')
]

for title_text, desc in algos:
    p = doc.add_paragraph(style='List Bullet')
    r = p.add_run(title_text)
    r.bold = True
    r.font.color.rgb = RGBColor(204, 85, 0) # Burnt orange
    p.add_run(f': {desc}')

doc.add_paragraph('\n')

# --- 4. IMPLEMENTATION PLAN (MODERN FLOWCHART) ---
h4 = doc.add_heading('4. Diagram Implementation Plan (Arsitektur)', level=1)
h4.runs[0].font.color.rgb = RGBColor(0, 102, 204)
doc.add_paragraph('Berikut adalah rute dan aliran data arsitektur aplikasi GARUDA:\n')

flow_steps = [
    ("START", "Sistem Diinisialisasi", "1B2838"),
    ("PAGE 1: Data Input", "→ Modul: loop.py\n→ Mengumpulkan metadata base station.\n→ Menerima input lapangan (Lat, Lon, Waktu, Elevasi) via CSV / GPS.", "1B9AAA"),
    ("PAGE 2: DEM Viewer", "→ Modul: dem.py\n→ Mengimpor DEMNAS (GeoTIFF).\n→ Raster metadata di-cache di memori untuk kecepatan tinggi.", "06D6A0"),
    ("PAGE 3: Processing Engine", "→ Modul: gravity.py & terrain.py\n→ Menentukan sumber elevasi (Hybrid: DGPS + DEMNAS).\n→ Reduksi Gobs, FAA, SBA, Prisma TC paralel (numpy).\n→ Menghasilkan Complete Bouguer Anomaly (CBA).", "E94560"),
    ("PAGE 4: Results & Visualisasi", "→ Modul: export.py\n→ Pemetaan geospasial anomali interaktif (Plotly).\n→ Unduh Data Laporan Ekspor (CSV/Excel).", "F4A261"),
    ("FINISH", "Proses Selesai", "1B2838")
]

table = doc.add_table(rows=0, cols=1)
table.alignment = WD_ALIGN_PARAGRAPH.CENTER

for i, (title_text, details, hex_color) in enumerate(flow_steps):
    # Node
    row = table.add_row()
    cell = row.cells[0]
    set_cell_background(cell, hex_color)
    
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_title = p.add_run(f"\n{title_text}\n")
    run_title.bold = True
    run_title.font.color.rgb = RGBColor(255, 255, 255)
    run_title.font.size = Pt(12)
    
    run_desc = p.add_run(f"{details}\n")
    run_desc.font.color.rgb = RGBColor(240, 240, 240)
    run_desc.font.size = Pt(10)
    
    # Arrow
    if i < len(flow_steps) - 1:
        row_arrow = table.add_row()
        cell_arrow = row_arrow.cells[0]
        p_arrow = cell_arrow.paragraphs[0]
        p_arrow.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run_arrow = p_arrow.add_run("⬇")
        run_arrow.font.size = Pt(24)
        run_arrow.font.color.rgb = RGBColor(100, 100, 100)

doc.add_paragraph('\nLaporan ini disusun secara otomatis oleh sistem sebagai dokumentasi resmi pengakhiran modul utama proyek GARUDA.')

# Save Document
doc.save('Laporan_Harian_GARUDA_Modern.docx')
print("Modern document saved successfully.")
