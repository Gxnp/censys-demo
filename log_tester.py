import json
import os
import threading
from urllib.parse import urlparse

# -----------------------------
# File paths
# -----------------------------
LOG_FILE_IPS = "ip_found.json"
LOG_FILE_M3U8 = "m3u8_found.json"

# -----------------------------
# Thread-safe lock
# -----------------------------
lock = threading.RLock()

# -----------------------------
# Memory cache for fast access
# -----------------------------
IPS_CACHE = []
M3U8_CACHE = []

# -----------------------------
# Load JSON at startup
# -----------------------------
def load_json(file):
    if os.path.exists(file):
        try:
            with open(file, "r", encoding="utf-8") as f:
                data = json.load(f)
                return data if isinstance(data, list) else []
        except Exception:
            return []
    return []

IPS_CACHE = load_json(LOG_FILE_IPS)
M3U8_CACHE = load_json(LOG_FILE_M3U8)

# -----------------------------
# Save JSON (thread-safe)
# -----------------------------
def save_json(file, data):
    with lock:
        with open(file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)

# -----------------------------
# Save unique value (for IPs)
# -----------------------------
def save_unique_ip(value):
    with lock:
        if value not in IPS_CACHE:
            IPS_CACHE.append(value)
            save_json(LOG_FILE_IPS, IPS_CACHE)
            print(f"💾 Saved new unique IP: {value}")

# -----------------------------
# Save unique M3U8 entry
# -----------------------------
def save_unique_m3u8(m3u8_url, ip, site_url):
    entry = {
        "site_url": site_url,
        "m3u8": m3u8_url,
        "ip": ip
    }

    with lock:
        if not any(e["m3u8"] == m3u8_url for e in M3U8_CACHE):
            M3U8_CACHE.append(entry)
            save_json(LOG_FILE_M3U8, M3U8_CACHE)
            print(f"💾 Saved new M3U8 entry: {entry}")


# -----------------------------
# Mitmproxy response handler
# -----------------------------
def response(flow):
    url = flow.request.url
    if ".m3u8" not in url:
        return

    # ดึง remote IP
    server = flow.server_conn
    remote_ip = None
    if server:
        ip_tuple = getattr(server, "ip_address", None) or getattr(server, "address", None)
        if ip_tuple:
            remote_ip = ip_tuple if isinstance(ip_tuple, str) else ip_tuple[0]

    # ดึง URL ของเว็บต้นทาง
    site_url = flow.request.headers.get("Referer") or f"{flow.request.scheme}://{flow.request.host}"

    save_unique_ip(remote_ip)
    save_unique_m3u8(url, remote_ip, site_url)

    print("\n========= M3U8 DETECTED =========")
    print("SITE URL :", site_url)
    print("M3U8 URL :", url)
    print("REMOTE IP:", remote_ip)
    print("=================================\n")

