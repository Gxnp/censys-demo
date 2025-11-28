import json
from openpyxl import Workbook
from datetime import datetime

# โหลดไฟล์ JSON
with open("m3u8_found.json", "r", encoding="utf-8") as f:
    m3u8_data = json.load(f)

with open("certificates.json", "r", encoding="utf-8") as f:
    certs_data = json.load(f)

# สร้าง workbook และ sheet
wb = Workbook()
ws = wb.active
ws.title = "M3U8 Certificates"

# ตั้ง header
headers = ["domain", "m3u8", "ip", "subject_dn", "host ip"]
ws.append(headers)

# เพิ่ม data
for entry in m3u8_data:
    site_url = entry.get("site_url", "")
    m3u8 = entry.get("m3u8", "")
    ip = entry.get("ip", "")

    certs = certs_data.get(ip, [])
    if certs:
        for cert in certs:
            subject_dn = cert.get("subject_dn", "")
            ws.append([site_url, m3u8, ip, subject_dn])
    else:
        ws.append([site_url, m3u8, ip, ""])

# ปรับความกว้าง column
column_widths = [30, 80, 20, 50, 50]  # กำหนดความกว้างตามลำดับ column
for i, width in enumerate(column_widths, start=1):
    ws.column_dimensions[chr(64 + i)].width = width

# สร้างชื่อไฟล์ตามวันที่ DMY
date_str = datetime.now().strftime("%d%m%Y")
filename = f"{date_str}_host.xlsx"

# บันทึกไฟล์
wb.save(filename)
print(f"สร้างไฟล์ {filename} เรียบร้อย ✅")
