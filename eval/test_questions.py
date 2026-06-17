test_questions: list[str] = [
    # 繁體中文
    "這台筆電的螢幕規格是什麼？",
    "CPU 的核心數和最高頻率是多少？",
    "支援哪些 USB 連接埠？",
    "電池容量是多少？重量呢？",
    "記憶體最高可以擴充到多少？",
    # 英文
    "What GPU options are available for this laptop?",
    "Does it support Thunderbolt 5?",
    "What is the display refresh rate?",
    "What wireless standards does it support?",
    # 中英混合
    "RTX 5090 版本的 VRAM 是多少 GB？",
    "這台有幾個 M.2 slots for SSD?",
]

# Keyword sets used by benchmark.py to score accuracy
expected_keywords: dict[str, list[str]] = {
    "這台筆電的螢幕規格是什麼？":          ["OLED", "2560", "1600", "240Hz", "16"],
    "CPU 的核心數和最高頻率是多少？":       ["24", "5.4", "275HX"],
    "支援哪些 USB 連接埠？":               ["USB3.2", "Thunderbolt"],
    "電池容量是多少？重量呢？":             ["99Wh", "2.5"],
    "記憶體最高可以擴充到多少？":           ["64GB", "DDR5"],
    "What GPU options are available for this laptop?": ["5090", "5080", "5070"],
    "Does it support Thunderbolt 5?":       ["Thunderbolt", "5"],
    "What is the display refresh rate?":    ["240Hz"],
    "What wireless standards does it support?": ["Wi-Fi 7", "802.11", "Bluetooth"],
    "RTX 5090 版本的 VRAM 是多少 GB？":    ["24", "GDDR7"],
    "這台有幾個 M.2 slots for SSD?":       ["2", "Gen5", "Gen4"],
}
