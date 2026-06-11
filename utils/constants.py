"""
Physical constants, ellipsoid parameters, and default values
for gravity data processing.

References:
    - GRS80: Moritz, H. (1980). Geodetic Reference System 1980.
    - Gravity formulas: Hinze et al. (2005). New standards for reducing gravity data.
"""

import numpy as np

# =============================================================================
# Fundamental Constants
# =============================================================================

G = 6.67430e-11              # Gravitational constant (m³ kg⁻¹ s⁻²)
G_SI = G                     # Alias
G_CGS = 6.67430e-8           # Gravitational constant (cm³ g⁻¹ s⁻²)

# =============================================================================
# GRS80 Ellipsoid Parameters
# =============================================================================

GRS80_A = 6378137.0                  # Semi-major axis (m)
GRS80_B = 6356752.3141               # Semi-minor axis (m)
GRS80_F = 1.0 / 298.257222101       # Flattening
GRS80_E2 = 0.00669438002290          # First eccentricity squared
GRS80_GM = 3.986005e14               # Geocentric gravitational constant (m³/s²)
GRS80_OMEGA = 7.292115e-5            # Angular velocity (rad/s)

# Normal gravity at equator and pole (mGal)
GRS80_GAMMA_E = 978032.67715         # γ_e — equatorial normal gravity
GRS80_GAMMA_P = 983218.63685         # γ_p — polar normal gravity

# Somigliana's formula constants
GRS80_K = 0.001931851353             # k = (b·γ_p)/(a·γ_e) - 1

# Simplified International Gravity Formula constants
# g_n = γ_e × (1 + β₁·sin²φ − β₂·sin²2φ)
GRS80_BETA1 = 0.0053024              # β₁
GRS80_BETA2 = 0.0000058              # β₂

# =============================================================================
# Gravity Correction Constants
# =============================================================================

FAC_CONSTANT = 0.3086                # Free Air Correction (mGal/m)
                                      # ≈ -2g/a = -2(980665)/6371000 × 10⁵

BC_CONSTANT = 0.04193                # Bouguer Correction constant
                                      # = 2πG × 10⁵ (mGal per g/cm³ per m)
                                      # BC = 0.04193 × ρ × h

# =============================================================================
# Default Parameters
# =============================================================================

DEFAULT_DENSITY = 2.67               # Default Bouguer density (g/cm³)
DEFAULT_TC_RADIUS = 20000            # Default terrain correction radius (m)
MAX_TC_RADIUS = 166700               # Hayford-Bowie Zone O outer radius (m)

# Terrain correction zone boundaries (in grid cells)
NEAR_ZONE_CELLS = 1                  # Near zone: 0 to 1 cell
INNER_ZONE_CELLS = 16               # Inner zone: 1 to 16 cells
OUTER_ZONE_DOWNSAMPLE = 4           # Outer zone downsampling factor

# Density estimation
DENSITY_RANGE_MIN = 1.50             # Minimum trial density (g/cm³)
DENSITY_RANGE_MAX = 3.50             # Maximum trial density (g/cm³)
DENSITY_STEP = 0.01                  # Density trial step (g/cm³)

# =============================================================================
# Conversion Factors
# =============================================================================

MGAL_TO_SI = 1e-5                    # 1 mGal = 10⁻⁵ m/s²
SI_TO_MGAL = 1e5                     # m/s² to mGal
DEG_TO_RAD = np.pi / 180.0
RAD_TO_DEG = 180.0 / np.pi

# =============================================================================
# Coordinate Helpers
# =============================================================================

# Mean Earth radius (m)
EARTH_RADIUS = 6371000.0

def meters_per_degree_lat():
    """
    Approximate meters per degree of latitude.
    Roughly constant at ~111,320 m/degree.
    """
    return 111320.0


def meters_per_degree_lon(lat_deg):
    """
    Approximate meters per degree of longitude at a given latitude.

    Parameters:
        lat_deg: Latitude in decimal degrees.

    Returns:
        Meters per degree of longitude.
    """
    return 111320.0 * np.cos(np.radians(lat_deg))


def latlon_to_meters(lat1, lon1, lat2, lon2):
    """
    Convert lat/lon difference to approximate metric distance (dx, dy).
    Uses flat-Earth approximation (valid for short distances < ~100 km).

    Parameters:
        lat1, lon1: Reference point (station) in decimal degrees.
        lat2, lon2: Target point in decimal degrees.

    Returns:
        (dx, dy) in meters, where dx = East, dy = North.
    """
    dy = (lat2 - lat1) * meters_per_degree_lat()
    dx = (lon2 - lon1) * meters_per_degree_lon((lat1 + lat2) / 2.0)
    return dx, dy


def haversine_distance(lat1, lon1, lat2, lon2):
    """
    Calculate great-circle distance between two points using Haversine formula.

    Parameters:
        lat1, lon1, lat2, lon2: Coordinates in decimal degrees.

    Returns:
        Distance in meters.
    """
    lat1_r, lat2_r = np.radians(lat1), np.radians(lat2)
    dlat = np.radians(lat2 - lat1)
    dlon = np.radians(lon2 - lon1)

    a = np.sin(dlat / 2) ** 2 + np.cos(lat1_r) * np.cos(lat2_r) * np.sin(dlon / 2) ** 2
    c = 2 * np.arctan2(np.sqrt(a), np.sqrt(1 - a))

    return EARTH_RADIUS * c
