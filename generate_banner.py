import base64
import os
import sys

INPUT_CANDIDATES = ("binary1.jpg", "binary1.jpeg", "binary1.png", "binary1.webp")
OUTPUT_SVG = "banner.svg"


def detect_mime(data: bytes, fallback: str = "image/jpeg") -> str:
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if data.startswith(b"RIFF") and data[8:12] == b"WEBP":
        return "image/webp"
    return fallback


def load_binary_image() -> tuple[bytes, str]:
    for name in INPUT_CANDIDATES:
        if os.path.isfile(name) and os.path.getsize(name) > 0:
            with open(name, "rb") as f:
                data = f.read()
            return data, detect_mime(data)
    raise FileNotFoundError(
        "Missing binary1.jpg (or binary1.png/webp) in the repository root."
    )


def build_banner_svg(data_uri: str) -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="160" viewBox="0 0 1200 160">
  <defs>
    <linearGradient id="oceanTint" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#040B14" stop-opacity="0.72" />
      <stop offset="55%" stop-color="#0A192F" stop-opacity="0.62" />
      <stop offset="100%" stop-color="#00B4D8" stop-opacity="0.32" />
    </linearGradient>
    <linearGradient id="fadeEdge" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#000" stop-opacity="0" />
      <stop offset="82%" stop-color="#000" stop-opacity="0" />
      <stop offset="100%" stop-color="#040B14" stop-opacity="0.95" />
    </linearGradient>
  </defs>

  <rect width="1200" height="160" fill="#040B14" />
  <image href="{data_uri}" x="0" y="0" width="1200" height="160" preserveAspectRatio="xMidYMid slice" opacity="0.78" />
  <rect width="1200" height="160" fill="url(#oceanTint)" />
  <rect width="1200" height="160" fill="url(#fadeEdge)" />
  <line x1="0" y1="159" x2="1200" y2="159" stroke="#00D4FF" stroke-opacity="0.45" stroke-width="1.5" />
</svg>
'''


def main() -> None:
    try:
        data, mime = load_binary_image()
    except FileNotFoundError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)

    b64 = base64.b64encode(data).decode("ascii")
    svg = build_banner_svg(f"data:{mime};base64,{b64}")
    with open(OUTPUT_SVG, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"Generated {OUTPUT_SVG} ({len(svg)} bytes)")


if __name__ == "__main__":
    main()
