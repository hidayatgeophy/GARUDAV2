"""
Generate a small dummy DEMNAS-style GeoTIFF for testing GARUDA.
Membuat file GeoTIFF DEM dummy kecil untuk menguji GARUDA.

This script creates a synthetic DEM covering the Lembang area
(north of Bandung, West Java) with realistic topography
including volcanic terrain features.

Usage / Cara Penggunaan:
    pip install rasterio numpy
    python generate_dummy_dem.py

Output:
    test_data/dummy_dem_lembang.tif
"""

import numpy as np

try:
    import rasterio
    from rasterio.transform import from_bounds
    from rasterio.crs import CRS
except ImportError:
    print("ERROR: rasterio is required. Install with:")
    print("  pip install rasterio")
    print()
    print("ERROR: rasterio diperlukan. Instal dengan:")
    print("  pip install rasterio")
    exit(1)

import os

def generate_dummy_dem():
    """
    Generate a synthetic DEM GeoTIFF for the Lembang, Bandung area.
    
    Coverage area:
        Latitude:  -6.85 to -6.77  (north of Bandung)
        Longitude: 107.58 to 107.68
    
    Features:
        - Base elevation: ~1200m (Lembang plateau)
        - Volcanic ridge to the north (Tangkuban Parahu ~2084m)
        - Valley to the south descending to ~700m
        - Realistic terrain roughness
    
    Resolution: ~0.0001° (~11m) — 800x1000 pixels
    CRS: EPSG:4326 (WGS84)
    """
    
    # ─── Area definition ─────────────────────────────────────
    lon_min, lon_max = 107.58, 107.68
    lat_min, lat_max = -6.85, -6.77
    
    # Grid dimensions (approx 11m resolution like DEMNAS)
    n_cols = 1000  # longitude
    n_rows = 800   # latitude
    
    print(f"Generating DEM: {n_rows} x {n_cols} pixels")
    print(f"Coverage: Lat [{lat_min}, {lat_max}], Lon [{lon_min}, {lon_max}]")
    
    # ─── Create coordinate grids ─────────────────────────────
    lons = np.linspace(lon_min, lon_max, n_cols)
    lats = np.linspace(lat_max, lat_min, n_rows)  # top to bottom (north to south)
    lon_grid, lat_grid = np.meshgrid(lons, lats)
    
    # Normalized coordinates (0 to 1)
    x_norm = (lon_grid - lon_min) / (lon_max - lon_min)
    y_norm = (lat_grid - lat_min) / (lat_max - lat_min)
    
    # ─── Build synthetic topography ──────────────────────────
    
    # 1. Base elevation: Lembang plateau (~1200m) with south slope
    base = 1200.0 - 500.0 * (1.0 - y_norm)  # Higher in north
    
    # 2. Tangkuban Parahu volcanic peak (north-center)
    peak_lat, peak_lon = -6.77, 107.62
    dist_peak = np.sqrt(
        ((lat_grid - peak_lat) * 111000) ** 2 +
        ((lon_grid - peak_lon) * 111000 * np.cos(np.radians(peak_lat))) ** 2
    )
    volcano = 900.0 * np.exp(-(dist_peak / 3000.0) ** 2)  # Gaussian peak
    
    # 3. Secondary ridge (east-west trending)
    ridge = 200.0 * np.exp(-((y_norm - 0.75) * 10) ** 2) * np.cos(x_norm * np.pi * 3)
    
    # 4. Valley/fault (Lembang fault, roughly E-W)
    fault_depth = 150.0 * np.exp(-((y_norm - 0.55) * 15) ** 2)
    
    # 5. Small-scale terrain roughness (hills and gullies)
    np.random.seed(42)  # Reproducible
    
    # Multi-scale noise for realistic terrain
    noise1 = 30.0 * np.sin(x_norm * 40) * np.cos(y_norm * 35)
    noise2 = 15.0 * np.sin(x_norm * 80 + 1.5) * np.cos(y_norm * 70 + 0.8)
    noise3 = 8.0 * np.sin(x_norm * 160 + 3.0) * np.cos(y_norm * 140 + 2.0)
    
    # Random micro-terrain
    micro = 5.0 * np.random.randn(n_rows, n_cols)
    # Smooth it a bit
    from scipy.ndimage import gaussian_filter
    micro = gaussian_filter(micro, sigma=3)
    
    # ─── Combine all components ──────────────────────────────
    elevation = base + volcano + ridge - fault_depth + noise1 + noise2 + noise3 + micro
    
    # Clamp to realistic range
    elevation = np.clip(elevation, 650.0, 2100.0)
    
    # Convert to float32
    elevation = elevation.astype(np.float32)
    
    print(f"Elevation range: {elevation.min():.1f} m to {elevation.max():.1f} m")
    
    # ─── Write GeoTIFF ───────────────────────────────────────
    output_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'test_data')
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, 'dummy_dem_lembang.tif')
    
    transform = from_bounds(lon_min, lat_min, lon_max, lat_max, n_cols, n_rows)
    
    with rasterio.open(
        output_path,
        'w',
        driver='GTiff',
        height=n_rows,
        width=n_cols,
        count=1,
        dtype='float32',
        crs=CRS.from_epsg(4326),
        transform=transform,
        nodata=-9999.0,
        compress='lzw',  # Compression for smaller file
    ) as dst:
        dst.write(elevation, 1)
        dst.update_tags(
            AREA_OR_POINT='Point',
            TIFFTAG_SOFTWARE='GARUDA Test Data Generator',
            TIFFTAG_IMAGEDESCRIPTION='Synthetic DEM for GARUDA testing - Lembang area'
        )
    
    file_size = os.path.getsize(output_path) / (1024 * 1024)
    print(f"\n✅ DEM file created: {output_path}")
    print(f"   File size: {file_size:.1f} MB")
    print(f"   Shape: {n_rows} x {n_cols}")
    print(f"   CRS: EPSG:4326 (WGS84)")
    print(f"   Resolution: ~{(lon_max-lon_min)/n_cols*111000:.1f} m")
    print()
    print("=" * 50)
    print("TESTING INSTRUCTIONS / INSTRUKSI PENGUJIAN:")
    print("=" * 50)
    print()
    print("1. Run GARUDA:")
    print("   streamlit run app.py")
    print()
    print("2. Upload DEM:")
    print(f"   File: {output_path}")
    print()
    print("3. Upload CSV (or enter manually):")
    print(f"   File: {os.path.join(output_dir, 'dummy_survey.csv')}")
    print(f"   Gobs Base: 978050.000 mGal")
    print()
    print("4. Process with default settings:")
    print("   Density: 2.67 g/cm³")
    print("   TC Radius: 20 km")
    print()
    
    return output_path


if __name__ == '__main__':
    generate_dummy_dem()
