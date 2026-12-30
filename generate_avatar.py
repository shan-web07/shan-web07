import base64
import os
import sys
import urllib.request

USERNAME = "shan-web07"
GITHUB_AVATAR_URL = f"https://github.com/{USERNAME}.png"
LOCAL_CANDIDATES = ("pfp.png", "pfp.jpg", "pfp.jpeg", "pfp.webp")
OUTPUT_FILE = "avatar.svg"

GRID_SIZE = 8
SVG_SIZE = 240
TILE_SIZE = SVG_SIZE / GRID_SIZE
CYCLE_SECONDS = 6.0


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
    # 1. Prefer an explicit local profile picture in the repo root
    for candidate in LOCAL_CANDIDATES:
        if os.path.isfile(candidate) and os.path.getsize(candidate) > 0:
            with open(candidate, "rb") as f:
                data = f.read()
            mime = detect_mime(data, "image/png")
            print(f"Using local image: {candidate} ({len(data)} bytes, {mime})")
            return data, mime

    # 2. Try downloading from GitHub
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
    inner_size = SVG_SIZE - 12
    rects = []

    for row in range(GRID_SIZE):
        for col in range(GRID_SIZE):
            x = col * TILE_SIZE
            y = row * TILE_SIZE
            parity = (row + col) % 2
            begin = round((row + col) * 0.11 + parity * 0.18, 2)
            # SMIL opacity animation works reliably in static SVG <img> viewers
            rects.append(
                f'      <rect x="{x:.2f}" y="{y:.2f}" '
                f'width="{TILE_SIZE + 0.6:.2f}" height="{TILE_SIZE + 0.6:.2f}" '
                f'fill="#ffffff" opacity="0">'
                f'<animate attributeName="opacity" '
                f'values="0;1;1;0;0" keyTimes="0;0.15;0.65;0.82;1" '
                f'dur="{CYCLE_SECONDS}s" begin="{begin}s" repeatCount="indefinite" />'
                f'</rect>'
            )

    mask_tiles = "\n".join(rects)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{SVG_SIZE}" height="{SVG_SIZE}" viewBox="0 0 {SVG_SIZE} {SVG_SIZE}">
  <defs>
    <linearGradient id="cyanRing" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0A192F" />
      <stop offset="50%" stop-color="#00B4D8" />
      <stop offset="100%" stop-color="#00D4FF" />
    </linearGradient>

    <clipPath id="avatarClip">
      <rect x="6" y="6" width="{inner_size}" height="{inner_size}" rx="20" ry="20" />
    </clipPath>

    <mask id="checkerMask" maskUnits="userSpaceOnUse" x="0" y="0" width="{SVG_SIZE}" height="{SVG_SIZE}">
      <rect x="0" y="0" width="{SVG_SIZE}" height="{SVG_SIZE}" fill="#000000" />
{mask_tiles}
    </mask>
  </defs>

  <rect x="6" y="6" width="{inner_size}" height="{inner_size}" rx="20" ry="20" fill="#0A192F" />

  <g clip-path="url(#avatarClip)">
    <image href="{data_uri}" x="6" y="6" width="{inner_size}" height="{inner_size}" preserveAspectRatio="xMidYMid slice" mask="url(#checkerMask)" />
  </g>

  <rect x="4" y="4" width="{SVG_SIZE - 8}" height="{SVG_SIZE - 8}" rx="22" ry="22" fill="none" stroke="url(#cyanRing)" stroke-width="4" />
</svg>
'''


def main() -> None:
    try:
        data, mime = load_avatar_bytes()
    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)

    b64 = base64.b64encode(data).decode("ascii")
    data_uri = f"data:{mime};base64,{b64}"
    svg = build_svg(data_uri)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(svg)

    print(f"Generated {OUTPUT_FILE} ({len(svg)} bytes)")


if __name__ == "__main__":
    main()
