"""
GARUDA Launcher — Standalone executable entry point.
Launches the Streamlit web server and opens the browser.
"""
import sys
import os
import subprocess
import webbrowser
import time
import socket


def find_free_port():
    """Find a free port on localhost."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(('', 0))
        return s.getsockname()[1]


def main():
    # Determine base directory
    if getattr(sys, 'frozen', False):
        # Running as compiled exe
        base_dir = sys._MEIPASS
    else:
        base_dir = os.path.dirname(os.path.abspath(__file__))

    app_path = os.path.join(base_dir, 'app.py')
    port = find_free_port()

    print("=" * 50)
    print("  GARUDA v2.0")
    print("  Gravity Anomaly Reduction Utilizing DEM Analysis")
    print("=" * 50)
    print(f"\n  Starting server on port {port}...")
    print(f"  Opening browser at http://localhost:{port}")
    print("\n  Press Ctrl+C to stop the server.\n")

    # Open browser after a short delay
    def open_browser():
        time.sleep(3)
        webbrowser.open(f'http://localhost:{port}')

    import threading
    threading.Thread(target=open_browser, daemon=True).start()

    # Launch streamlit
    sys.argv = [
        'streamlit', 'run', app_path,
        '--server.port', str(port),
        '--server.headless', 'true',
        '--browser.gatherUsageStats', 'false',
        '--theme.base', 'dark',
        '--global.developmentMode', 'false',
    ]

    from streamlit.web.cli import main as st_main
    st_main()


if __name__ == '__main__':
    main()
