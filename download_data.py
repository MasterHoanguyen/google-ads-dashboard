"""
Script tải dữ liệu từ Google Sheets (public) → lưu thành các file CSV.
Mỗi sheet = 1 file CSV trong thư mục data/
"""
import requests
import csv
import os
import sys
import time
import re

# Google Sheets ID
SPREADSHEET_ID = "1FDBVkIbWZdsoBvrGO3XNpX3TseT-vVbEIqAWOgUoQyU"

# Thư mục lưu CSV
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")


def get_sheet_names(spreadsheet_id):
    """Lấy danh sách tên sheet và gid từ Google Sheets HTML page."""
    url = f"https://docs.google.com/spreadsheets/d/{spreadsheet_id}/edit"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    resp = requests.get(url, headers=headers, timeout=30)
    resp.raise_for_status()

    # Tìm tất cả sheet info trong HTML response
    # Google Sheets embeds sheet data in the page source
    # Pattern: {"name":"sheet_name","index":N,"id":GID,...}
    html = resp.text

    # Try to find sheet info from the page
    # Look for patterns like: "sheets":[{"properties":{"sheetId":0,"title":"...
    sheets = []

    # Method 1: Look for gid and sheet name patterns in the HTML
    # The sheet tabs contain data-id attributes
    gid_pattern = re.findall(r'"gid":"?(\d+)"?.*?"label":"([^"]+)"', html)
    if gid_pattern:
        for gid, name in gid_pattern:
            sheets.append({"name": name, "gid": gid})
        return sheets

    # Method 2: Try the Sheets API v4 (public read)
    # Export the first sheet to get metadata
    api_url = f"https://docs.google.com/spreadsheets/d/{spreadsheet_id}/gviz/tq?tqx=out:csv&sheet="
    # This won't give us sheet names directly

    # Method 3: Parse from HTML - look for sheet tab elements
    name_pattern = re.findall(r'<li[^>]*data-id="(\d+)"[^>]*>[^<]*<span[^>]*>([^<]+)</span>', html)
    if name_pattern:
        for gid, name in name_pattern:
            sheets.append({"name": name, "gid": gid})
        return sheets

    return sheets


def get_sheet_names_via_export(spreadsheet_id):
    """Fallback: Get sheet names by trying the HTML export."""
    url = f"https://docs.google.com/spreadsheets/d/{spreadsheet_id}/export?format=xlsx"
    # This would download the whole file - too heavy
    # Instead, use the htmlview endpoint
    url = f"https://docs.google.com/spreadsheets/d/{spreadsheet_id}/htmlview"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    resp = requests.get(url, headers=headers, timeout=60)
    resp.raise_for_status()
    html = resp.text

    sheets = []
    # In htmlview, sheet tabs are rendered as: <li id="sheet-button-XXXX">SheetName</li>
    pattern = re.findall(r'id="sheet-button-(\d+)"[^>]*>([^<]+)<', html)
    if pattern:
        for gid, name in pattern:
            name = name.strip()
            if name:
                sheets.append({"name": name, "gid": gid})
    return sheets


def download_sheet_as_csv(spreadsheet_id, gid, sheet_name, output_dir):
    """Tải 1 sheet dưới dạng CSV."""
    url = f"https://docs.google.com/spreadsheets/d/{spreadsheet_id}/export?format=csv&gid={gid}"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }

    resp = requests.get(url, headers=headers, timeout=30)
    resp.raise_for_status()

    # Tạo tên file an toàn
    safe_name = re.sub(r'[<>:"/\\|?*]', '_', sheet_name).strip()
    if not safe_name:
        safe_name = f"sheet_{gid}"

    filepath = os.path.join(output_dir, f"{safe_name}.csv")

    with open(filepath, "w", encoding="utf-8", newline="") as f:
        f.write(resp.text)

    return filepath


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print(f"📡 Đang lấy danh sách sheets từ Google Sheets...")
    print(f"   ID: {SPREADSHEET_ID}")

    sheets = get_sheet_names(SPREADSHEET_ID)
    if not sheets:
        print("   ⚠️ Thử phương pháp 2 (htmlview)...")
        sheets = get_sheet_names_via_export(SPREADSHEET_ID)

    if not sheets:
        print("   ❌ Không thể lấy danh sách sheets tự động.")
        print("   → Thử tải toàn bộ file dưới dạng xlsx...")
        # Fallback: download as xlsx and convert
        download_as_xlsx(SPREADSHEET_ID)
        return

    print(f"   ✅ Tìm thấy {len(sheets)} sheets")
    print()

    # Bỏ qua sheet tổng hợp (>>Các chiến dịch)
    product_sheets = [s for s in sheets if not s["name"].startswith(">>") and not s["name"].startswith(">")]

    print(f"📥 Bắt đầu tải {len(product_sheets)} product sheets...")
    print()

    success = 0
    errors = []

    for i, sheet in enumerate(product_sheets, 1):
        name = sheet["name"]
        gid = sheet["gid"]
        try:
            filepath = download_sheet_as_csv(SPREADSHEET_ID, gid, name, OUTPUT_DIR)
            filesize = os.path.getsize(filepath)
            print(f"   [{i}/{len(product_sheets)}] ✅ {name} ({filesize:,} bytes)")
            success += 1
            # Rate limiting
            time.sleep(0.5)
        except Exception as e:
            print(f"   [{i}/{len(product_sheets)}] ❌ {name}: {e}")
            errors.append((name, str(e)))

    print()
    print(f"{'='*50}")
    print(f"📊 KẾT QUẢ: {success}/{len(product_sheets)} sheets tải thành công")
    print(f"📁 Thư mục: {OUTPUT_DIR}")
    if errors:
        print(f"⚠️ Lỗi: {len(errors)} sheets")
        for name, err in errors:
            print(f"   - {name}: {err}")


def download_as_xlsx(spreadsheet_id):
    """Fallback: Tải toàn bộ file xlsx rồi convert sang CSV."""
    import io
    try:
        import openpyxl
    except ImportError:
        print("   Cần cài openpyxl: pip install openpyxl")
        print("   Đang cài...")
        os.system("pip install openpyxl")
        import openpyxl

    url = f"https://docs.google.com/spreadsheets/d/{spreadsheet_id}/export?format=xlsx"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }

    print("   📥 Đang tải file xlsx (có thể mất vài phút)...")
    resp = requests.get(url, headers=headers, timeout=300)
    resp.raise_for_status()

    xlsx_path = os.path.join(OUTPUT_DIR, "_full_export.xlsx")
    with open(xlsx_path, "wb") as f:
        f.write(resp.content)
    print(f"   ✅ Đã tải xlsx: {os.path.getsize(xlsx_path):,} bytes")

    print("   📤 Đang chuyển đổi từng sheet sang CSV...")
    wb = openpyxl.load_workbook(xlsx_path, read_only=True, data_only=True)

    success = 0
    for sheet_name in wb.sheetnames:
        if sheet_name.startswith(">>") or sheet_name.startswith(">"):
            print(f"   ⏭️ Bỏ qua: {sheet_name}")
            continue

        ws = wb[sheet_name]
        safe_name = re.sub(r'[<>:"/\\|?*]', '_', sheet_name).strip()
        csv_path = os.path.join(OUTPUT_DIR, f"{safe_name}.csv")

        with open(csv_path, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            for row in ws.iter_rows(values_only=True):
                writer.writerow(row)

        print(f"   ✅ {sheet_name} → {safe_name}.csv")
        success += 1

    wb.close()

    # Xóa file xlsx gốc
    os.remove(xlsx_path)

    print()
    print(f"{'='*50}")
    print(f"📊 KẾT QUẢ: {success} sheets đã chuyển thành CSV")
    print(f"📁 Thư mục: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
