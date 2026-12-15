#!/usr/bin/env python3
# ============================================================
# SMART HACKER - IP TRACKER v6.0
# Developer: Mohsin Khan
# Brand: Smart Hacker
# Python 3 | Termux / Linux / Windows
# ============================================================
# Copyright (C) 2026 Mohsin Khan
# This program is free software under GNU GPL v3.0 or later.
# You may redistribute and modify it under the license terms.
# This program comes WITHOUT ANY WARRANTY.
# See the LICENSE file for details.
import html
import ipaddress
import json
import os
import platform
import socket
import time
import urllib.parse
import urllib.request
from datetime import datetime

APP_NAME = "SMART HACKER IP TRACKER"
VERSION = "6.0"
DEVELOPER = "Mohsin Khan"
BRAND = "Smart Hacker"

HISTORY_FILE = "ip_history.json"
SETTINGS_FILE = "ip_tracker_settings.json"
REPORT_FILE = "ip_tracker_report.html"
DEFAULT_TIMEOUT = 12
MAX_BULK_IPS = 10

RESET = "\033[0m"
CYAN = "\033[96m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"
MAGENTA = "\033[95m"
BLUE = "\033[94m"
WHITE = "\033[97m"


def load_settings():
    defaults = {
        "timeout": DEFAULT_TIMEOUT,
        "abuseipdb_api_key": "",
        "github_repo": "",
        "color": True
    }
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            saved = json.load(f)
        if isinstance(saved, dict):
            defaults.update(saved)
    except (OSError, json.JSONDecodeError):
        pass
    return defaults


SETTINGS = load_settings()


def save_settings():
    with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(SETTINGS, f, indent=4, ensure_ascii=False)


def paint(text, color):
    if SETTINGS.get("color", True):
        return color + str(text) + RESET
    return str(text)


def line():
    print(paint("═" * 58, CYAN))


def title(text):
    line()
    print(paint(str(text).center(58), CYAN))
    line()


def banner():
    os.system("clear" if os.name != "nt" else "cls")
    print(paint(r"""
  _____ __  __    _____ ____      _    ____ _  _______ ____  
 |_   _|  \/  |  |_   _|  _ \    / \  / ___| |/ / ____|  _ \
   | | | |\/| |    | | | |_) |  / _ \| |   | ' /|  _| | |_) |
   | | | |  | |    | | |  _ <  / ___ \ |___| . \| |___|  _ <
   |_| |_|  |_|    |_| |_| \_\/_/   \_\____|_|\_\_____|_| \_\
""", CYAN))
    print(paint(f"             {APP_NAME} v{VERSION}", MAGENTA))
    print(paint(f"             Developer: {DEVELOPER}", GREEN))
    print(paint(f"             Brand: {BRAND}", YELLOW))
    line()


def request_json(url, headers=None, data=None, method=None):
    req = urllib.request.Request(
        url,
        data=data,
        headers=headers or {"User-Agent": "Smart-Hacker-IP-Tracker/6.0"},
        method=method
    )
    timeout = max(3, min(int(SETTINGS.get("timeout", DEFAULT_TIMEOUT)), 30))
    with urllib.request.urlopen(req, timeout=timeout) as response:
        raw = response.read().decode("utf-8", errors="replace")
        return json.loads(raw), response.status


def validate_ip(value, public_only=False):
    try:
        obj = ipaddress.ip_address(value.strip())
        if public_only and not obj.is_global:
            raise ValueError("Only globally routable public IP addresses are supported.")
        return obj
    except ValueError as exc:
        print(paint(f"Invalid IP: {exc}", RED))
        return None


def ask_public_ip():
    value = input(paint("Enter public IP address: ", YELLOW)).strip()
    obj = validate_ip(value, public_only=True)
    return str(obj) if obj else None


def append_history(record):
    history = []
    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            history = json.load(f)
        if not isinstance(history, list):
            history = []
    except (OSError, json.JSONDecodeError):
        history = []
    history.append(record)
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2, ensure_ascii=False)


def fetch_ip_info(ip):
    data, _ = request_json("https://ipwho.is/" + urllib.parse.quote(ip))
    if not data.get("success", False):
        raise RuntimeError(data.get("message", "IP lookup failed"))
    return data


def display_ip_info(data, save=True):
    conn = data.get("connection") or {}
    tz = data.get("timezone") or {}
    fields = [
        ("IP Address", data.get("ip")),
        ("IP Version", data.get("type")),
        ("Country", data.get("country")),
        ("Country Code", data.get("country_code")),
        ("Region", data.get("region")),
        ("City", data.get("city")),
        ("Postal Code", data.get("postal")),
        ("Continent", data.get("continent")),
        ("Latitude", data.get("latitude")),
        ("Longitude", data.get("longitude")),
        ("Timezone", tz.get("id")),
        ("UTC Offset", tz.get("utc")),
        ("ISP", conn.get("isp")),
        ("Organization", conn.get("org")),
        ("ASN", conn.get("asn")),
        ("Domain", conn.get("domain"))
    ]
    title("IP INFORMATION")
    for key, value in fields:
        print(f"{paint(key.ljust(19), GREEN)}: {value or 'N/A'}")
    print(paint("\nIP geolocation is approximate; it does not identify an exact home address.", YELLOW))
    if save:
        append_history({
            "date": datetime.now().isoformat(timespec="seconds"),
            "ip": data.get("ip"),
            "country": data.get("country"),
            "city": data.get("city"),
            "isp": conn.get("isp")
        })


def my_public_ip():
    print(paint("\nDetecting public IP...", YELLOW))
    try:
        data = fetch_ip_info("")
        display_ip_info(data)
    except Exception as exc:
        print(paint(f"Could not retrieve public IP: {exc}", RED))


def check_public_ip():
    ip = ask_public_ip()
    if not ip:
        return
    try:
        print(paint("Looking up IP...", YELLOW))
        display_ip_info(fetch_ip_info(ip))
    except Exception as exc:
        print(paint(f"Lookup failed: {exc}", RED))


def dashboard():
    title("IP INTELLIGENCE DASHBOARD")
    try:
        data = fetch_ip_info("")
        conn = data.get("connection") or {}
        tz = data.get("timezone") or {}
        print(paint("PUBLIC IP", GREEN), ":", data.get("ip", "N/A"))
        print("LOCATION :", ", ".join(x for x in [data.get("city"), data.get("region"), data.get("country")] if x) or "N/A")
        print("ISP      :", conn.get("isp") or "N/A")
        print("ASN      :", conn.get("asn") or "N/A")
        print("TIMEZONE :", tz.get("id") or "N/A")
        print("IP TYPE  :", data.get("type") or "N/A")
        print(paint("\nLocation is approximate.", YELLOW))
        append_history({
            "date": datetime.now().isoformat(timespec="seconds"),
            "ip": data.get("ip"),
            "country": data.get("country"),
            "city": data.get("city"),
            "isp": conn.get("isp")
        })
    except Exception as exc:
        print(paint(f"Dashboard unavailable: {exc}", RED))


def compare_ips():
    title("IP COMPARISON")
    first = ask_public_ip()
    if not first:
        return
    second = ask_public_ip()
    if not second:
        return
    if first == second:
        print(paint("Both entries are the same IP address.", YELLOW))
    try:
        a = fetch_ip_info(first)
        b = fetch_ip_info(second)
        ca, cb = a.get("connection") or {}, b.get("connection") or {}
        rows = [
            ("IP", a.get("ip"), b.get("ip")),
            ("Country", a.get("country"), b.get("country")),
            ("Region", a.get("region"), b.get("region")),
            ("City", a.get("city"), b.get("city")),
            ("ISP", ca.get("isp"), cb.get("isp")),
            ("ASN", ca.get("asn"), cb.get("asn")),
            ("Timezone", (a.get("timezone") or {}).get("id"), (b.get("timezone") or {}).get("id"))
        ]
        print(f"\n{'FIELD':<16} {'IP 1':<20} IP 2")
        line()
        for label, va, vb in rows:
            print(f"{label:<16} {str(va or 'N/A')[:19]:<20} {vb or 'N/A'}")
    except Exception as exc:
        print(paint(f"Comparison failed: {exc}", RED))


def bulk_lookup():
    title("BULK PUBLIC IP LOOKUP")
    print(f"Enter up to {MAX_BULK_IPS} public IP addresses, one per line.")
    print("Press Enter on an empty line to start.")
    values = []
    while len(values) < MAX_BULK_IPS:
        value = input(f"IP {len(values)+1}: ").strip()
        if not value:
            break
        obj = validate_ip(value, public_only=True)
        if obj:
            values.append(str(obj))
    if not values:
        print("No valid public IPs entered.")
        return
    results = []
    for ip in values:
        try:
            data = fetch_ip_info(ip)
            conn = data.get("connection") or {}
            results.append({
                "ip": data.get("ip"),
                "country": data.get("country"),
                "city": data.get("city"),
                "isp": conn.get("isp"),
                "status": "OK"
            })
            print(paint("OK", GREEN), ip, "|", data.get("country"), "|", data.get("city"), "|", conn.get("isp"))
            append_history({
                "date": datetime.now().isoformat(timespec="seconds"),
                "ip": data.get("ip"),
                "country": data.get("country"),
                "city": data.get("city"),
                "isp": conn.get("isp")
            })
        except Exception as exc:
            results.append({"ip": ip, "status": f"Error: {exc}"})
            print(paint("ERROR", RED), ip, "-", exc)
    with open("bulk_lookup_results.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print(paint("\nResults saved to bulk_lookup_results.json", GREEN))


def reputation_check():
    title("IP REPUTATION CHECK")
    ip = ask_public_ip()
    if not ip:
        return
    api_key = str(SETTINGS.get("abuseipdb_api_key", "")).strip()
    if not api_key:
        print(paint("AbuseIPDB API key is not configured.", YELLOW))
        print("Open Settings and add your own AbuseIPDB API key.")
        print("Without a key, reputation cannot be queried from this provider.")
        return
    try:
        query = urllib.parse.urlencode({"ipAddress": ip, "maxAgeInDays": "90"})
        url = "https://api.abuseipdb.com/api/v2/check?" + query
        data, _ = request_json(
            url,
            headers={
                "Key": api_key,
                "Accept": "application/json",
                "User-Agent": "Smart-Hacker-IP-Tracker/6.0"
            }
        )
        result = data.get("data") or {}
        title("REPUTATION RESULT")
        print("IP                 :", result.get("ipAddress", ip))
        print("Abuse Confidence   :", str(result.get("abuseConfidenceScore", "N/A")) + "%")
        print("Total Reports      :", result.get("totalReports", "N/A"))
        print("Last Reported      :", result.get("lastReportedAt", "N/A"))
        print("ISP                :", result.get("isp", "N/A"))
        print("Usage Type         :", result.get("usageType", "N/A"))
        print(paint("\nA score is an indicator, not proof of malicious activity.", YELLOW))
    except Exception as exc:
        print(paint(f"Reputation lookup failed: {exc}", RED))


def dns_lookup():
    title("DNS LOOKUP")
    domain = input("Enter domain (example.com): ").strip()
    domain = domain.replace("https://", "").replace("http://", "").split("/")[0]
    if not domain:
        return
    try:
        results = socket.getaddrinfo(domain, None)
        addresses = sorted(set(item[4][0] for item in results))
        for address in addresses:
            print(paint(address, GREEN))
    except Exception as exc:
        print(paint(f"DNS lookup failed: {exc}", RED))


def domain_rdap():
    title("DOMAIN WHOIS / RDAP")
    domain = input("Enter domain (example.com): ").strip()
    domain = domain.replace("https://", "").replace("http://", "").split("/")[0]
    if not domain:
        return
    try:
        data, _ = request_json("https://rdap.org/domain/" + urllib.parse.quote(domain))
        print("Domain :", data.get("ldhName", domain))
        print("Status :", ", ".join(data.get("status", [])) or "N/A")
        for event in data.get("events", []):
            print(event.get("eventAction", "Event"), ":", event.get("eventDate", "N/A"))
        nameservers = data.get("nameservers", [])
        if nameservers:
            print("Nameservers:")
            for ns in nameservers:
                print("-", ns.get("ldhName", "N/A"))
        print(paint("\nSome registration details may be private or unavailable.", YELLOW))
    except Exception as exc:
        print(paint(f"RDAP lookup failed: {exc}", RED))


def dns_resolver():
    title("DNS RECORD RESOLVER")
    domain = input("Enter domain: ").strip()
    if not domain:
        return
    for record in ["A", "AAAA", "MX", "NS", "TXT"]:
        try:
            url = "https://cloudflare-dns.com/dns-query?" + urllib.parse.urlencode({"name": domain, "type": record})
            data, _ = request_json(
                url,
                headers={"Accept": "application/dns-json", "User-Agent": "Smart-Hacker-IP-Tracker/6.0"}
            )
            print(paint(f"\n{record} RECORDS", CYAN))
            answers = data.get("Answer", [])
            if not answers:
                print("No records found.")
            for answer in answers:
                print(answer.get("data", "N/A"))
        except Exception as exc:
            print(paint(f"{record} lookup error: {exc}", RED))


def network_info():
    title("LOCAL NETWORK INFORMATION")
    print("Device       :", platform.node() or "Unknown")
    print("System       :", platform.system())
    print("OS Version   :", platform.release())
    print("Python       :", platform.python_version())
    try:
        host = socket.gethostname()
        print("Hostname     :", host)
        print("Local IP     :", socket.gethostbyname(host))
    except Exception as exc:
        print("Local IP     : unavailable -", exc)


def connection_test():
    title("SERVICE CONNECTIVITY TEST")
    urls = [
        ("IPWHO.IS", "https://ipwho.is/"),
        ("Cloudflare DNS", "https://cloudflare-dns.com/dns-query?name=example.com&type=A"),
        ("RDAP", "https://rdap.org/domain/example.com")
    ]
    for name, url in urls:
        start = time.time()
        try:
            _, status = request_json(url, headers={"User-Agent": "Smart-Hacker-IP-Tracker/6.0"})
            elapsed = (time.time() - start) * 1000
            print(paint("ONLINE", GREEN), name, "| HTTP", status, "|", f"{elapsed:.0f} ms")
        except Exception as exc:
            print(paint("UNAVAILABLE", RED), name, "-", exc)


def authorized_single_port_check():
    title("AUTHORIZED SINGLE-PORT CHECK")
    print(paint("Only test a device/server you own or have explicit permission to check.", YELLOW))
    host = input("Your authorized hostname/IP: ").strip()
    if not host:
        return
    try:
        port = int(input("Single TCP port (1-65535): ").strip())
        if not 1 <= port <= 65535:
            raise ValueError("Port must be between 1 and 65535.")
        timeout = max(2, min(int(SETTINGS.get("timeout", DEFAULT_TIMEOUT)), 10))
        start = time.time()
        with socket.create_connection((host, port), timeout=timeout):
            elapsed = (time.time() - start) * 1000
            print(paint(f"Connection succeeded: {host}:{port} ({elapsed:.0f} ms)", GREEN))
    except ValueError as exc:
        print(paint(f"Invalid input: {exc}", RED))
    except OSError as exc:
        print(paint(f"Connection unavailable: {exc}", YELLOW))


def history_view():
    title("IP LOOKUP HISTORY")
    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            history = json.load(f)
        if not history:
            print("History is empty.")
            return
        for i, item in enumerate(history, 1):
            print(f"\n[{i}] {item.get('date', 'N/A')}")
            print("IP:", item.get("ip", "N/A"))
            print("Country:", item.get("country", "N/A"))
            print("City:", item.get("city", "N/A"))
            print("ISP:", item.get("isp", "N/A"))
    except FileNotFoundError:
        print("No history file found.")
    except Exception as exc:
        print(paint(f"Could not read history: {exc}", RED))


def clear_history():
    answer = input(paint("Delete all saved history? (y/n): ", YELLOW)).strip().lower()
    if answer == "y":
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump([], f)
        print(paint("History cleared.", GREEN))
    else:
        print("Cancelled.")


def export_html_report():
    title("HTML REPORT GENERATOR")
    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            history = json.load(f)
        if not history:
            print("No history available to export.")
            return
        rows = []
        for item in history:
            rows.append(
                "<tr>" +
                "".join(f"<td>{html.escape(str(item.get(k, 'N/A')))}</td>"
                        for k in ["date", "ip", "country", "city", "isp"]) +
                "</tr>"
            )
        generated = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        document = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Smart Hacker IP Tracker Report</title>
<style>
body{{font-family:Arial,sans-serif;background:#0b1220;color:#e5e7eb;padding:24px}}
h1{{color:#67e8f9}} .meta{{color:#a5b4fc}}
table{{width:100%;border-collapse:collapse;margin-top:20px}}
th,td{{padding:10px;border:1px solid #334155;text-align:left;overflow-wrap:anywhere}}
th{{background:#172554;color:#bae6fd}} tr:nth-child(even){{background:#111c30}}
.note{{color:#fcd34d;margin-top:18px}}
</style></head><body>
<h1>SMART HACKER — IP TRACKER v6.0</h1>
<p class="meta">Developer: Mohsin Khan | Generated: {html.escape(generated)}</p>
<table><thead><tr><th>Date</th><th>IP</th><th>Country</th><th>City</th><th>ISP</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table>
<p class="note">IP geolocation is approximate and does not identify an exact home address.</p>
</body></html>"""
        with open(REPORT_FILE, "w", encoding="utf-8") as f:
            f.write(document)
        print(paint(f"HTML report created: {REPORT_FILE}", GREEN))
    except FileNotFoundError:
        print("No history file found.")
    except Exception as exc:
        print(paint(f"Report export failed: {exc}", RED))


def export_json():
    title("JSON HISTORY EXPORT")
    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            history = json.load(f)
        filename = "IP-Tracker-Export-" + datetime.now().strftime("%Y%m%d-%H%M%S") + ".json"
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(history, f, indent=2, ensure_ascii=False)
        print(paint(f"Saved: {filename}", GREEN))
    except FileNotFoundError:
        print("No history file found.")
    except Exception as exc:
        print(paint(f"Export failed: {exc}", RED))


def settings_menu():
    global SETTINGS
    while True:
        title("SETTINGS")
        print("1. Request timeout:", SETTINGS.get("timeout", DEFAULT_TIMEOUT), "seconds")
        print("2. AbuseIPDB API key:", "Configured" if SETTINGS.get("abuseipdb_api_key") else "Not configured")
        print("3. GitHub repository:", SETTINGS.get("github_repo") or "Not configured")
        print("4. Toggle colored interface:", "ON" if SETTINGS.get("color", True) else "OFF")
        print("5. Save and return")
        choice = input("Select: ").strip()
        if choice == "1":
            try:
                value = int(input("Timeout in seconds (3-30): "))
                if 3 <= value <= 30:
                    SETTINGS["timeout"] = value
                else:
                    print("Enter a value from 3 to 30.")
            except ValueError:
                print("Invalid number.")
        elif choice == "2":
            SETTINGS["abuseipdb_api_key"] = input("Paste your AbuseIPDB API key (blank clears it): ").strip()
        elif choice == "3":
            repo = input("GitHub repo in owner/name format (blank clears): ").strip()
            if repo and ("/" not in repo or " " in repo or repo.startswith("http")):
                print("Use owner/name, for example: username/project")
            else:
                SETTINGS["github_repo"] = repo
        elif choice == "4":
            SETTINGS["color"] = not SETTINGS.get("color", True)
        elif choice == "5":
            save_settings()
            print(paint("Settings saved.", GREEN))
            return
        else:
            print("Invalid option.")


def update_checker():
    title("UPDATE CHECKER")
    repo = str(SETTINGS.get("github_repo", "")).strip()
    if not repo:
        print("GitHub repository is not configured.")
        print("Open Settings and enter your repository as owner/name.")
        print("No repository URL is assumed or invented by this tool.")
        return
    if repo.count("/") != 1 or " " in repo:
        print(paint("Invalid repository format. Use owner/name.", RED))
        return
    try:
        url = f"https://api.github.com/repos/{repo}/releases/latest"
        data, _ = request_json(url, headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "Smart-Hacker-IP-Tracker/6.0"
        })
        latest = str(data.get("tag_name", "")).lstrip("v")
        print("Installed version:", VERSION)
        print("Latest release   :", latest or "Unknown")
        print("Release page     :", data.get("html_url", "N/A"))
        if latest and latest != VERSION:
            print(paint("A different release version is available. Verify release notes before updating.", YELLOW))
        else:
            print(paint("No different latest release detected.", GREEN))
    except Exception as exc:
        print(paint(f"Update check failed: {exc}", RED))


def api_status():
    title("API STATUS")
    endpoints = [
        ("IPWHO.IS", "https://ipwho.is/"),
        ("Cloudflare DNS", "https://cloudflare-dns.com/dns-query?name=example.com&type=A"),
        ("RDAP", "https://rdap.org/domain/example.com")
    ]
    for name, url in endpoints:
        start = time.time()
        try:
            _, status = request_json(url)
            elapsed = (time.time() - start) * 1000
            print(paint("ONLINE", GREEN), name, "| HTTP", status, "|", f"{elapsed:.0f} ms")
        except Exception as exc:
            print(paint("UNAVAILABLE", RED), name, "-", exc)
    if SETTINGS.get("abuseipdb_api_key"):
        print("AbuseIPDB: API key configured; test it using Reputation Check.")
    else:
        print("AbuseIPDB: API key not configured.")


def about():
    title("ABOUT DEVELOPER")
    print("Application :", APP_NAME)
    print("Version     :", VERSION)
    print("Developer   :", DEVELOPER)
    print("Brand       :", BRAND)
    print("Platform    :", "Python 3 / Termux / Linux / Windows")
    print("Purpose     :", "Public IP information and network utilities")


def help_menu():
    title("HELP & SAFETY")
    print("IP lookup and geolocation are approximate.")
    print("Bulk lookup accepts up to 10 public IP addresses.")
    print("Reputation lookup requires your own AbuseIPDB API key.")
    print("WHOIS-style domain details are retrieved through RDAP.")
    print("HTML/JSON reports use locally saved lookup history.")
    print("Update Checker requires your own GitHub owner/name.")
    print("Single-port check is only for systems you own or are")
    print("explicitly authorized to test.")
    print("This tool does not reveal exact home addresses or identify")
    print("the person using an IP address.")


def credits():
    title("CREDITS & DATA SOURCES")
    print("Developer :", DEVELOPER)
    print("Brand     :", BRAND)
    print("Version   :", VERSION)
    print("Data services:")
    print("- ipwho.is (IP metadata)")
    print("- Cloudflare DNS (DNS records)")
    print("- RDAP (domain registration data)")
    print("- AbuseIPDB (optional reputation data; API key required)")
    print("- GitHub Releases API (optional update check)")
    print("License   : Personal / educational use")
    print("Use responsibly and respect privacy and applicable laws.")


def menu():
    print(paint("\n[1]  IP Intelligence Dashboard", GREEN))
    print("[2]  My Public IP / Full Details")
    print("[3]  Check Another Public IP")
    print("[4]  Compare Two Public IPs")
    print("[5]  Bulk Public IP Lookup (max 10)")
    print("[6]  IP Reputation Check (API key required)")
    print("[7]  DNS Lookup")
    print("[8]  Domain WHOIS / RDAP")
    print("[9]  DNS Record Resolver")
    print("[10] Local Network Information")
    print("[11] Service Connectivity Test")
    print("[12] Authorized Single-Port Check")
    print("[13] View IP History")
    print("[14] Clear IP History")
    print("[15] Export HTML Report")
    print("[16] Export JSON History")
    print("[17] Settings")
    print("[18] Update Checker")
    print("[19] API Status")
    print("[20] About Developer")
    print("[21] Help & Safety")
    print("[22] Credits & Data Sources")
    print(paint("[0]  Exit", RED))
    line()


def main():
    actions = {
        "1": dashboard,
        "2": my_public_ip,
        "3": check_public_ip,
        "4": compare_ips,
        "5": bulk_lookup,
        "6": reputation_check,
        "7": dns_lookup,
        "8": domain_rdap,
        "9": dns_resolver,
        "10": network_info,
        "11": connection_test,
        "12": authorized_single_port_check,
        "13": history_view,
        "14": clear_history,
        "15": export_html_report,
        "16": export_json,
        "17": settings_menu,
        "18": update_checker,
        "19": api_status,
        "20": about,
        "21": help_menu,
        "22": credits
    }
    while True:
        banner()
        menu()
        choice = input(paint("SmartHacker@IP-Tracker > ", YELLOW)).strip()
        if choice == "0":
            print(paint(f"\nThank you for using {APP_NAME} v{VERSION}!", GREEN))
            print(paint(f"Developer: {DEVELOPER} | {BRAND}", CYAN))
            break
        action = actions.get(choice)
        if action:
            try:
                action()
            except KeyboardInterrupt:
                print(paint("\nOperation cancelled.", YELLOW))
            except Exception as exc:
                print(paint(f"\nUnexpected error: {exc}", RED))
        else:
            print(paint("Invalid option.", RED))
        input(paint("\nPress Enter to return to menu...", YELLOW))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nGoodbye!")
