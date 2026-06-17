"""
Converts the structured specs JSON into text chunks for embedding.
Each spec category becomes one chunk; GPU variants get individual chunks.
"""
import json
from pathlib import Path

CATEGORY_LABELS = {
    "os": "作業系統 (Operating System)",
    "cpu": "中央處理器 (CPU)",
    "display": "顯示器 (Display)",
    "memory": "記憶體 (Memory / RAM)",
    "storage": "儲存裝置 (Storage)",
    "keyboard": "鍵盤 (Keyboard)",
    "ports_left": "左側連接埠 (Left Side Ports)",
    "ports_right": "右側連接埠 (Right Side Ports)",
    "audio": "音效 (Audio)",
    "wireless": "無線通訊 (Wireless / Network)",
    "webcam": "視訊鏡頭 (Webcam)",
    "security": "安全裝置 (Security)",
    "battery": "電池 (Battery)",
    "adapter": "變壓器 (Power Adapter)",
    "dimensions": "尺寸 (Dimensions)",
    "weight": "重量 (Weight)",
    "color": "顏色 (Color)",
}

VARIANT_LABELS = {
    "BZH": "BZH 頂規版（RTX 5090）",
    "BYH": "BYH 版（RTX 5080）",
    "BXH": "BXH 版（RTX 5070 Ti）",
}


def load_specs(path: str = "data/specs.json") -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def chunk_specs(specs: dict) -> list[dict]:
    chunks: list[dict] = []

    # One chunk per common spec category
    for key, value in specs.get("specs", {}).items():
        label = CATEGORY_LABELS.get(key, key)
        chunks.append({
            "id": f"spec_{key}",
            "category": label,
            "text": f"{label}：{value}",
            "source": "common",
        })

    # One chunk per GPU variant — include VRAM/顯存 keywords for retrieval
    for variant, variant_data in specs.get("variant_specs", {}).items():
        for key, value in variant_data.items():
            label = f"顯示晶片 GPU / VRAM — {VARIANT_LABELS.get(variant, variant)}"
            # Extract VRAM size from value string for explicit mention
            vram_note = ""
            import re
            m = re.search(r"(\d+)GB\s+GDDR\d+", value)
            if m:
                vram_note = f"（VRAM / 顯存：{m.group(1)}GB）"
            chunks.append({
                "id": f"variant_{variant}_{key}",
                "category": label,
                "text": f"{label}{vram_note}：{value}",
                "source": f"variant_{variant}",
            })

    # Combined GPU overview chunk — include VRAM sizes for mixed-language queries
    gpu_overview_parts = []
    for variant, data in specs.get("variant_specs", {}).items():
        label = VARIANT_LABELS.get(variant, variant)
        gpu_val = data.get("gpu", "")
        import re
        m = re.search(r"(\d+)GB\s+GDDR\d+", gpu_val)
        vram_str = f"，VRAM {m.group(1)}GB" if m else ""
        gpu_overview_parts.append(f"{label}（{variant}）{vram_str}：{gpu_val}")
    if gpu_overview_parts:
        chunks.append({
            "id": "gpu_overview",
            "category": "所有 GPU 型號總覽 / All GPU Variants (VRAM)",
            "text": "顯示晶片型號選項（GPU options / VRAM）：\n" + "\n".join(gpu_overview_parts),
            "source": "combined",
        })

    # Combined ports chunk for "how many ports / Thunderbolt" queries
    ports_left = specs["specs"].get("ports_left", "")
    ports_right = specs["specs"].get("ports_right", "")
    chunks.append({
        "id": "ports_combined",
        "category": "所有連接埠總覽 (All Ports)",
        "text": (
            f"所有連接埠 / All ports：\n"
            f"左側：{ports_left}\n"
            f"右側：{ports_right}\n"
            f"支援 Thunderbolt 5（左側 Type-C）與 Thunderbolt 4（右側 Type-C）。"
        ),
        "source": "combined",
    })

    # Display certifications chunk — improves retrieval for "哪些認證" queries
    display_val = specs["specs"].get("display", "")
    cert_keywords = ["VESA", "Pantone", "TÜV", "Dolby", "G-SYNC", "Optimus", "Validated", "Certified"]
    certs = [part.strip() for part in display_val.split(",")
             if any(kw in part for kw in cert_keywords)]
    if certs:
        chunks.append({
            "id": "display_certifications",
            "category": "螢幕認證 (Display Certifications)",
            "text": (
                "螢幕通過的認證 / Display certifications & validations：\n"
                + "\n".join(f"• {c}" for c in certs)
            ),
            "source": "display_certifications",
        })

    # Product summary chunk
    s = specs["specs"]
    chunks.append({
        "id": "summary",
        "category": "產品概覽 (Product Overview)",
        "text": (
            f"GIGABYTE {specs.get('model', 'AORUS MASTER 16 AM6H')} 是一款高效能電競筆電，"
            f"提供 {', '.join(specs.get('variants', []))} 三種 GPU 型號。"
            f"處理器：{s.get('cpu', '')}。"
            f"螢幕：{s.get('display', '')}。"
            f"重量 {s.get('weight', '')}，尺寸 {s.get('dimensions', '')}，"
            f"電池 {s.get('battery', '')}，變壓器 {s.get('adapter', '')}。"
        ),
        "source": "summary",
    })

    return chunks


if __name__ == "__main__":
    specs = load_specs()
    chunks = chunk_specs(specs)
    print(f"Created {len(chunks)} chunks:")
    for c in chunks:
        print(f"  [{c['id']}] {c['text'][:80]}...")
