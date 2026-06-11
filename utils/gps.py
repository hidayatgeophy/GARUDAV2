"""
GPS location acquisition via browser Geolocation API.

Uses streamlit-js-eval to execute JavaScript in the user's browser,
accessing the device's GPS sensor. Requires HTTPS (automatic on
Streamlit Community Cloud). On localhost, works only on http://localhost:*.

Modul akuisisi lokasi GPS via browser Geolocation API.
Menggunakan streamlit-js-eval untuk mengeksekusi JavaScript di browser pengguna.
"""

import streamlit as st


def get_gps_location(key_suffix=""):
    """
    Get GPS coordinates from the smartphone/browser.

    Mendapatkan koordinat GPS dari smartphone/browser pengguna.

    Parameters:
        key_suffix: Unique suffix for the Streamlit component key.
                    Use different suffixes for multiple GPS calls in one page.

    Returns:
        dict with 'latitude', 'longitude', 'accuracy' (in meters)
        or None if GPS is not available or permission denied.

    Note:
        - Requires HTTPS (automatic on Streamlit Community Cloud)
        - On localhost, only works on http://localhost:*
        - User must grant location permission in browser
        - enableHighAccuracy=true requests GPS hardware (not WiFi/cell)
    """
    try:
        from streamlit_js_eval import get_geolocation

        # get_geolocation() returns a dict with 'coords' key on success
        location_data = get_geolocation(component_key=f"gps_{key_suffix}")
        
        if location_data and 'coords' in location_data:
            coords = location_data['coords']
            return {
                'latitude': coords.get('latitude'),
                'longitude': coords.get('longitude'),
                'accuracy': coords.get('accuracy'),
                'altitude': coords.get('altitude')
            }
        elif location_data:
            # If there's an error string or other object
            return {'error': str(location_data)}
            
        return None

    except ImportError:
        st.warning(
            "⚠️ GPS module not available. Install: `pip install streamlit-js-eval`\n\n"
            "⚠️ Modul GPS tidak tersedia. Install: `pip install streamlit-js-eval`"
        )
        return None
    except Exception as e:
        st.warning(
            f"⚠️ GPS not available / GPS tidak tersedia: {e}"
        )
        return None


def display_gps_status(location):
    """
    Display GPS status information in Streamlit.

    Menampilkan informasi status GPS di Streamlit.

    Parameters:
        location: dict from get_gps_location() or None.
    """
    if location is not None:
        accuracy = location.get("accuracy", "N/A")
        st.success(
            f"📍 **GPS Active** — "
            f"Lat: `{location['latitude']:.6f}`, "
            f"Lon: `{location['longitude']:.6f}`, "
            f"Accuracy: `{accuracy:.1f} m`"
        )
    else:
        st.info(
            "📡 Waiting for GPS signal... / Menunggu sinyal GPS...\n\n"
            "Make sure location permission is granted in your browser.\n"
            "Pastikan izin lokasi diberikan di browser Anda."
        )
