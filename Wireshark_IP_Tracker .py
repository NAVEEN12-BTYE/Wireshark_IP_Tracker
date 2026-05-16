# ============================================
#   Wireshark-Based IP Address Analysis System
# ============================================
#
# There are Two Modes :
# 1. CSV Mode   - Wireshark CSV file se IPs padhta hai
# 2. Manual Mode - Aap khud IPs type kar sakte ho
#
# BEFORE RUNNING:
# - pip install requests
# ============================================

import csv
import requests
import time
import re     # Regular expressions - IP format validate karne ke liye

# ─────────────────────────────────────────────
# HELPER - Check karo koi IP valid format mein hai ya nahi
# Valid IP = 4 numbers (0-255) dots se alag, e.g. 8.8.8.8
# ─────────────────────────────────────────────

def is_valid_ip(ip):
    # Pattern: exactly 4 groups of digits separated by dots
    pattern = r"^(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})$"
    match = re.match(pattern, ip.strip())

    if not match:
        return False  # Format hi galat hai

    # Har part 0 se 255 ke beech hona chahiye
    for part in match.groups():
        if int(part) > 255:
            return False

    return True


# ─────────────────────────────────────────────
# STEP 1A - CSV file se IPs padhna
# ─────────────────────────────────────────────

def get_ips_from_file():

    filename = r"C:\Users\debya\OneDrive\Documents\New_Project.csv"

    total_ip_entries = 0
    ip_list = []

    with open(filename, newline='', encoding='utf-8') as file:
        reader = csv.DictReader(file)

        for row in reader:
            source_ip      = row["Source"]
            destination_ip = row["Destination"]

            for ip in [source_ip, destination_ip]:
                total_ip_entries += 1

                if ip.startswith("192.168") or ip.startswith("10.") or ip.startswith("127."):
                    pass  # Private IP skip
                else:
                    if ip not in ip_list:
                        ip_list.append(ip)

    print("=" * 40)
    print(f"  Total IP entries in CSV : {total_ip_entries}")
    print(f"  Unique public IPs found : {len(ip_list)}")
    print("=" * 40 + "\n")

    return ip_list


# ─────────────────────────────────────────────
# STEP 1B - Manual mode: User khud IPs type kare
# ─────────────────────────────────────────────

def get_ips_manually():

    print("=" * 40)
    print("  MANUAL IP INPUT MODE  ")
    print("  Type IPs One by One  ")
    print("  Type 'done' for EXIT  ")
    print("=" * 40 + "\n")

    entered_ips = []   # Saari IPs jo user ne type ki (duplicates bhi)
    valid_ips   = []   # Sirf valid + unique IPs
    invalid_ips = []   # Galat format wali IPs

    while True:
        ip = input("  Enter IP (ya 'done'): ").strip()

        if ip.lower() == "done":
            break

        if ip == "":
            continue   # Khali input ignore karo

        entered_ips.append(ip)

        if not is_valid_ip(ip):
            invalid_ips.append(ip)
            print(f"  [INVALID]  {ip}  <-- galat format!")

        elif ip in valid_ips:
            print(f"  [DUPLICATE] {ip}  <-- pehle se add hai")

        else:
            valid_ips.append(ip)
            print(f"  [VALID]    {ip}  ✔")

    # ── Manual Input Summary ──
    print("\n" + "=" * 40)
    print("     MANUAL INPUT SUMMARY")
    print("=" * 40)
    print(f"  Total IPs entered     : {len(entered_ips)}")
    print(f"  Valid (unique) IPs    : {len(valid_ips)}")
    print(f"  Invalid IPs           : {len(invalid_ips)}")

    if invalid_ips:
        print("\n  Invalid IPs list:")
        for ip in invalid_ips:
            print(f"    [X] {ip}")

    print("=" * 40 + "\n")

    return valid_ips   # Sirf valid IPs aage track hongi


# ─────────────────────────────────────────────
# STEP 2 - Ek IP ki location API se dhundna
# ─────────────────────────────────────────────

def get_ip_info(ip):

    url = f"http://ip-api.com/json/{ip}"

    response = requests.get(url)
    data     = response.json()

    if data["status"] == "success":
        print(f"IP       : {ip}")
        print(f"Country  : {data['country']}")
        print(f"City     : {data['city']}")
        print(f"Region   : {data['regionName']}")
        print(f"ISP      : {data['isp']}")
        print(f"Timezone : {data['timezone']}")
        print("-" * 40)
        return True   # Location mili
    else:
        return False  # Location nahi mili


# ─────────────────────────────────────────────
# STEP 3 - Saari IPs track karo aur summary dikhao
# ─────────────────────────────────────────────

def track_and_summarize(ip_list):

    found_count     = 0
    not_found_count = 0
    not_found_ips   = []

    print("=" * 40)
    print("       TRACKING RESULTS")
    print("=" * 40 + "\n")

    for ip in ip_list:
        success = get_ip_info(ip)

        if success:
            found_count += 1
        else:
            not_found_count += 1
            not_found_ips.append(ip)

        time.sleep(1.2)  # API rate limit: max 45 requests/min

    # ── Final Summary ──
    print("\n" + "=" * 40)
    print("          FINAL SUMMARY")
    print("=" * 40)
    print(f"  Total IPs tracked       : {len(ip_list)}")
    print(f"  Location Found           : {found_count}")
    print(f"  Location Not Found      : {not_found_count}")

    if not_found_ips:
        print("\n  IPs whose locations not found :")
        for ip in not_found_ips:
            print(f"    - {ip}")

    print("=" * 40)
    print("\nDone! ALL IPs tracked.")


# ─────────────────────────────────────────────
# STEP 4 - Main: Mode choose karo
# ─────────────────────────────────────────────

def main():

    print("=" * 40)
    print("          IP TRACKER")
    print("=" * 40)
    print("\n  Choose Your Mode ?")
    print("  1 - Read IPs by CSV file (Wireshark)")
    print("  2 - Enter IPs manually !\n")

    choice = input("  Enter Your Choice (1 or 2): ").strip()
    print()

    if choice == "1":
        ip_list = get_ips_from_file()
        track_and_summarize(ip_list)

    elif choice == "2":
        ip_list = get_ips_manually()

        if len(ip_list) == 0:
            print("  NO Valid IPs Found. Program band ho raha hai.")
        else:
            track_and_summarize(ip_list)

    else:
        print("  Wrong choice! Enter 1 or 2. Run Program Again.")


main() 