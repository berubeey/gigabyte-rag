"""
Scrapes GIGABYTE AORUS MASTER 16 AM6H specs page and saves structured JSON.
Falls back to hardcoded specs if the live page is unreachable or unparseable.
"""
import json
import os
from pathlib import Path

import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv

load_dotenv()

HARDCODED_SPECS = {
    "model": "AORUS MASTER 16 AM6H",
    "variants": ["BZH", "BYH", "BXH"],
    "specs": {
        "os": "Windows 11 Pro / Windows 11 Home / UEFI Shell OS",
        "cpu": "Intel® Core™ Ultra 9 Processor 275HX, 36MB cache, up to 5.4 GHz, 24 cores, 24 threads",
        "display": "16\" 16:10 OLED WQXGA (2560×1600) 240Hz, 1ms, DCI-P3 100%, 500nits (peak), 1,000,000:1 contrast ratio, NVIDIA® G-SYNC®, NVIDIA® Advanced Optimus, VESA DisplayHDR True Black 500, VESA ClearMR 10000, Pantone® Validated, TÜV Rheinland Low Blue Light, Dolby Vision®",
        "memory": "Up to 64GB DDR5 5600MHz, 2x SO-DIMM sockets for expansion",
        "storage": "1x PCIe Gen5 M.2 slot, 1x PCIe Gen4x4 M.2 slot, Up to 4TB PCIe NVMe™ M.2 SSD",
        "keyboard": "3-zone RGB Backlit Keyboard, Up to 1.7mm Key-travel, Support N-Key",
        "ports_left": "1x DC in, 1x RJ-45, 1x HDMI 2.1, 1x Type-A USB3.2 Gen2, 1x Type-C with Thunderbolt™5 (USB4, DisplayPort™ 2.1, Power Delivery 3.0)",
        "ports_right": "1x Type-A USB3.2 Gen2, 1x Type-C with Thunderbolt™4 (USB4, DisplayPort™ 1.4, Power Delivery 3.0), 1x MicroSD (UHS-II), 1x Audio Jack (mic/headphone combo)",
        "audio": "4x 2W speakers, Microphone, Dolby Atmos®, Smart Amp Technology",
        "wireless": "WIFI 7 (802.11be 2x2), LAN: 1G, Bluetooth v5.4",
        "webcam": "FHD (1080p) IR Webcam, Built-in array Microphone, Windows Hello Face Authentication",
        "security": "Firmware-based TPM, Intel® Platform Trust Technology (Intel® PTT)",
        "battery": "Li Polymer 99Wh",
        "adapter": "330W AC Adapter",
        "dimensions": "357 x 254 x 23~29.9 mm",
        "weight": "~2.5 kg",
        "color": "Dark Tide",
    },
    "variant_specs": {
        "BZH": {
            "gpu": "NVIDIA® GeForce RTX™ 5090 Laptop GPU, 24GB GDDR7, 175W Maximum Graphics Power with Dynamic Boost, AI Boost: 1797 MHz (1597 MHz Boost Clock + 200 MHz OC)"
        },
        "BYH": {
            "gpu": "NVIDIA® GeForce RTX™ 5080 Laptop GPU, 16GB GDDR7, 175W Maximum Graphics Power with Dynamic Boost, AI Boost: 1902 MHz (1702 MHz Boost Clock + 200 MHz OC)"
        },
        "BXH": {
            "gpu": "NVIDIA® GeForce RTX™ 5070 Ti Laptop GPU, 12GB GDDR7, 140W Maximum Graphics Power with Dynamic Boost, AI Boost: 1962 MHz (1762 MHz Boost Clock + 200 MHz OC)"
        },
    },
}


def _parse_spec_table(soup: BeautifulSoup) -> dict:
    specs = {}
    for row in soup.select("tr"):
        cells = row.find_all(["td", "th"])
        if len(cells) >= 2:
            key = cells[0].get_text(separator=" ", strip=True)
            value = cells[1].get_text(separator=" ", strip=True)
            if key and value and len(key) < 60:
                specs[key] = value
    return specs


def scrape_gigabyte_specs(url: str) -> dict:
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        )
    }
    try:
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        scraped = _parse_spec_table(soup)
        if scraped:
            print(f"Scraped {len(scraped)} entries from live page.")
            merged = {**HARDCODED_SPECS}
            merged["specs"] = {**HARDCODED_SPECS["specs"], **scraped}
            return merged
        print("Live page parsed but no table rows found; using hardcoded specs.")
    except Exception as e:
        print(f"Scraping failed ({e}); using hardcoded specs.")
    return HARDCODED_SPECS


def save_specs(output_path: str = "data/specs.json") -> dict:
    url = os.getenv("SPECS_URL", "https://www.gigabyte.com/tw/Laptop/AORUS-MASTER-16-AM6H/sp")
    print(f"Fetching specs from: {url}")
    specs = scrape_gigabyte_specs(url)
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(specs, f, ensure_ascii=False, indent=2)
    print(f"Specs saved → {output_path}")
    return specs


if __name__ == "__main__":
    save_specs()
