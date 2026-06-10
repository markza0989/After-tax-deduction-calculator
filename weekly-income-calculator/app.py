"""
Weekly Income Calculator - Local LAN web server (Windows / Mac / Linux).

Runs a small web server using ONLY the Python standard library (no pip installs).
The website lets a user enter weekly shift details and calculates:
  - Daily income
  - Total weekly gross income (before tax)
  - Estimated weekly net income (after tax)
  - Tax

How to run on a Windows PC:
  1. Install Python 3 (https://www.python.org/downloads/  -> tick "Add Python to PATH").
  2. Put app.py and index.html in the same folder.
  3. Open Command Prompt in that folder and run:   python app.py
  4. The server prints the address(es) to open in a browser.

LAN access:
  The server binds to 0.0.0.0, so any device on the SAME Wi-Fi / LAN can open it
  by typing:   http://<this-PC-LAN-IP>:8000   (the script prints the exact URL).
  It is NOT exposed to the public internet (only your local network can reach it),
  as long as your router is not configured to forward the port.

  Windows Firewall: the first time you run it, Windows may pop up a prompt asking
  to allow Python through the firewall. Tick "Private networks" and allow it so
  other LAN devices can connect.
"""

import http.server
import socketserver
import socket
import os

PORT = 8000
HOST = "0.0.0.0"  # bind to all interfaces so other LAN devices can connect

# Serve files from the folder this script lives in.
WEB_DIR = os.path.dirname(os.path.abspath(__file__))


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=WEB_DIR, **kwargs)

    def do_GET(self):
        # Make "/" serve the calculator page.
        if self.path in ("/", ""):
            self.path = "/index.html"
        return super().do_GET()

    def log_message(self, fmt, *args):
        # Keep the console tidy.
        print("  %s - %s" % (self.address_string(), fmt % args))


def get_lan_ip():
    """Best-effort detection of this machine's LAN IP address."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        # Doesn't actually send packets; just picks the outbound interface.
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
    except Exception:
        ip = "127.0.0.1"
    finally:
        s.close()
    return ip


class ReusableTCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True


def main():
    lan_ip = get_lan_ip()
    print("=" * 60)
    print(" Weekly Income Calculator - local web server")
    print("=" * 60)
    print(" Open on THIS PC:        http://localhost:%d" % PORT)
    print(" Open from other        http://%s:%d" % (lan_ip, PORT))
    print(" devices on the LAN:")
    print("-" * 60)
    print(" Press Ctrl+C to stop the server.")
    print("=" * 60)

    with ReusableTCPServer((HOST, PORT), Handler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down...")
            httpd.shutdown()


if __name__ == "__main__":
    main()
