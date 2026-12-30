import base64
import os
import random
import sys
import urllib.request

USERNAME = "shan-web07"
GITHUB_AVATAR_URL = f"https://github.com/{USERNAME}.png"
LOCAL_CANDIDATES = ("pfp.png", "pfp.jpg", "pfp.jpeg", "pfp.webp")
OUTPUT_FILE = "avatar.svg"

GRID_SIZE = 48        # 48x48 = 2,304 micro-tiles
SVG_SIZE = 140
TILE_SIZE = SVG_SIZE / GRID_SIZE
TILE_DURATION = 0.35
MAX_START_DELAY = 2.4


def detect_mime(data: bytes, fallback: str = "image/png") -> str:
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if data.startswith(b"RIFF") and data[8:12] == b"WEBP":
        return "image/webp"
    if data.startswith((b"GIF87a", b"GIF89a")):
        return "image/gif"
    return fallback


def load_avatar_bytes() -> tuple[bytes, str]:
    for candidate in LOCAL_CANDIDATES:
        if os.path.isfile(candidate) and os.path.getsize(candidate) > 0:
            with open(candidate, "rb") as f:
                data = f.read()
            mime = detect_mime(data, "image/png")
            print(f"Using local image: {candidate} ({len(data)} bytes, {mime})")
            return data, mime

    req = urllib.request.Request(
        GITHUB_AVATAR_URL,
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; avatar-builder/1.0)",
            "Accept": "image/png,image/jpeg,image/webp,image/*;q=0.8,*/*;q=0.5",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = resp.read()
            header_mime = resp.headers.get("Content-Type", "").split(";")[0].strip().lower()
            mime = detect_mime(data, header_mime if header_mime.startswith("image/") else "")
            if not mime or len(data) < 200:
                raise RuntimeError(
                    f"GitHub did not return a valid image (Content-Type={header_mime}, bytes={len(data)})"
                )
            print(f"Downloaded GitHub avatar: {GITHUB_AVATAR_URL} ({len(data)} bytes, {mime})")
            return data, mime
    except Exception as exc:
        raise RuntimeError(
            f"Could not load avatar from {GITHUB_AVATAR_URL} ({exc}). "
            "Save your GitHub profile picture as pfp.png in the repo root and re-run."
        ) from exc


def build_svg(data_uri: str) -> str:
    pad = 8
    inner = SVG_SIZE - pad * 2
    rng = random.Random(42)
    center = (GRID_SIZE - 1) / 2.0
    max_dist = ((center ** 2) + (center ** 2)) ** 0.5

    rects = []
    for row in range(GRID_SIZE):
        for col in range(GRID_SIZE):
            x = pad + col * (inner / GRID_SIZE)
            y = pad + row * (inner / GRID_SIZE)
            w = inner / GRID_SIZE + 0.35
            h = inner / GRID_SIZE + 0.35
            dist = (((row - center) ** 2) + ((col - center) ** 2)) ** 0.5 / max_dist
            begin = max(0.0, round(dist * MAX_START_DELAY + rng.uniform(-0.2, 0.2), 3))
            rects.append(
                f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
                f'fill="#fff" opacity="0">'
                f'<animate attributeName="opacity" from="0" to="1" '
                f'begin="{begin}s" dur="{TILE_DURATION}s" repeatCount="1" fill="freeze" />'
                f"</rect>"
            )

    mask_tiles = "\n".join(rects)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{SVG_SIZE}" height="{SVG_SIZE}" viewBox="0 0 {SVG_SIZE} {SVG_SIZE}">
  <defs>
    <clipPath id="clip">
      <rect x="{pad}" y="{pad}" width="{inner}" height="{inner}" rx="6" ry="6" />
    </clipPath>
    <mask id="mosaicMask" maskUnits="userSpaceOnUse" x="0" y="0" width="{SVG_SIZE}" height="{SVG_SIZE}">
      <rect x="0" y="0" width="{SVG_SIZE}" height="{SVG_SIZE}" fill="#000" />
{mask_tiles}
    </mask>
  </defs>

  <rect x="1" y="1" width="{SVG_SIZE - 2}" height="{SVG_SIZE - 2}" rx="8" ry="8" fill="#0A192F" stroke="#0E4D64" stroke-width="1" />

  <g clip-path="url(#clip)">
    <image href="{data_uri}" x="{pad}" y="{pad}" width="{inner}" height="{inner}" preserveAspectRatio="xMidYMid slice" mask="url(#mosaicMask)" />
  </g>

  <!-- Subtle corner brackets -->
  <path d="M2 18 V2 H18 M122 2 H138 V18 M138 122 V138 H122 M18 138 H2 V122" fill="none" stroke="#00D4FF" stroke-width="1.5" opacity="0.8" />
</svg>
'''


def main() -> None:
    try:
        data, mime = load_avatar_bytes()
    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)

    data_uri = f"data:{mime};base64,{base64.b64encode(data).decode('ascii')}"
    svg = build_svg(data_uri)
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"Generated {OUTPUT_FILE} ({len(svg)} bytes)")


if __name__ == "__main__":
    main()
