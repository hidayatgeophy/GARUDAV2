import PyInstaller.__main__
import os
import shutil

target_dir = r"D:\____fieldgravityreductor\exe_file"
if not os.path.exists(target_dir):
    os.makedirs(target_dir)

PyInstaller.__main__.run([
    'garuda_launcher.py',
    '--name=GARUDA',
    '--onefile',
    '--distpath', target_dir,
    '--add-data', 'app.py;.',
    '--add-data', 'pages;pages',
    '--add-data', 'modules;modules',
    '--add-data', 'utils;utils',
    '--add-data', '.streamlit;.streamlit',
    '--collect-all', 'streamlit',
    '--collect-all', 'rasterio',
    '--hidden-import', 'streamlit',
    '--hidden-import', 'pandas',
    '--hidden-import', 'numpy',
    '--hidden-import', 'scipy',
    '--hidden-import', 'plotly',
    '--hidden-import', 'pyproj',
    '--clean',
    '--noconfirm',
])

print(f"Build complete! Check {target_dir} for GARUDA.exe")
