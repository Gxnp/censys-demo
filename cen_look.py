import os
import json
import requests
from dotenv import load_dotenv

# --------------------------
# Load PAT Key
# --------------------------
load_dotenv()
CENSYS_PAT = os.getenv("CENSYS_PAT_KEY")
if not CENSYS_PAT:
    raise Exception("❗ Missing CENSYS_PAT_KEY in .env")

HEADERS = {
    "Accept": "application/vnd.censys.api.v3.host.v1+json",
    "Authorization": f"Bearer {CENSYS_PAT}"
}

# --------------------------
# Load IP list from JSON
# --------------------------
with open("ip_found.json", "r", encoding="utf-8") as f:
    ip_list = json.load(f)

print(f"Found {len(ip_list)} IPs to process.\n")

# --------------------------
# Prepare dictionary for all certificates
# --------------------------
all_certificates = {}

# --------------------------
# Loop through each IP
# --------------------------
for ip in ip_list:
    print(f"\n===== Processing IP: {ip} =====\n")
    HOST_API_URL = f"https://api.platform.censys.io/v3/global/asset/host/{ip}"

    try:
        response = requests.get(HOST_API_URL, headers=HEADERS)
        if response.status_code == 200:
            data = response.json()

            # เจาะเข้าไปที่ result -> resource -> services
            resource = data.get("result", {}).get("resource", {})
            services = resource.get("services", [])

            certificates = []
            for service in services:
                cert = service.get("cert")
                if cert:
                    parsed = cert.get("parsed", {})
                    subject = parsed.get("subject", {}) 
                    
                    cert_info = {
                        "port": service.get("port"),
                        "subject_dn": parsed.get("subject_dn"),
                        "subject_common_name": subject.get("common_name"), 
                    }
                    certificates.append(cert_info)

            # เก็บ certificates ของ IP นี้ลง dictionary
            all_certificates[ip] = certificates

            if certificates:
                print(f"✅ {len(certificates)} certificates found for {ip}")
            else:
                print(f"No certificates found for {ip}")

        else:
            print(f"❗ Error {response.status_code}: {response.text}")

    except Exception as e:
        print("❗ Exception:", e)

# --------------------------
# Save all certificates to a single JSON file
# --------------------------
output_file = "certificates.json"
with open(output_file, "w", encoding="utf-8") as f:
    json.dump(all_certificates, f, indent=4, ensure_ascii=False)

print(f"\n✅ All certificates saved to: {output_file}")
