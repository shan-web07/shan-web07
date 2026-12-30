import base64
import os
import urllib.request

USERNAME = "shan-web07"
AVATAR_URL = f"https://github.com/{USERNAME}.png"
FALLBACK_FILE = "pfp.png"
OUTPUT_FILE = "avatar.svg"

GRID_SIZE = 8
SVG_SIZE = 240
TILE_SIZE = SVG_SIZE / GRID_SIZE


def fetch_avatar() -> tuple[bytes, str]:
    if os.path.exists(FALLBACK_FILE):
        with open(FALLBACK_FILE, "rb") as f:
            return f.read(), "image/png"

    req = urllib.request.Request(
        AVATAR_URL,
        headers={
            "User-Agent": "Mozilla/5.0",
            "Accept": "image/avif,image/webp,image/apng,image/*,*/*;q=0.8",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        content_type = resp.headers.get("Content-Type", "").split(";")[0].strip()
        data = resp.read()
        if not content_type.startswith("image/") or len(data) < 200:
            raise RuntimeError(f"Failed to fetch image ({content_type}, {len(data)} bytes)")
        return data, content_type


def build_svg(data_uri: str) -> str:
    rects = []
    for row in range(GRID_SIZE):
        for col in range(GRID_SIZE):
            x = col * TILE_SIZE
            y = row * TILE_SIZE
            parity = (row + col) % 2
            delay = round((row + col) * 0.14 + parity * 0.25, 2)
            rects.append(
                f'      <rect class="tile" x="{x:.2f}" y="{y:.2f}" '
                f'width="{TILE_SIZE + 0.5:.2f}" height="{TILE_SIZE + 0.5:.2f}" '
                f'fill="white" style="animation-delay: {delay}s;" />'
            )

    rects_svg = "\n".join(rects)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{SVG_SIZE}" height="{SVG_SIZE}" viewBox="0 0 {SVG_SIZE} {SVG_SIZE}">
<defs>
<style>
  .tile {{
    opacity: 0;
    transform-box: fill-box;
    transform-origin: center;
    animation: chessReveal 7s ease-in-out infinite;
  }}
  @keyframes chessReveal {{
    0%   {{ opacity: 0; transform: scale(0.2); }}
    15%  {{ opacity: 1; transform: scale(1); }}
    65%  {{ opacity: 1; transform: scale(1); }}
    82%  {{ opacity: 0; transform: scale(0.2); }}
    100% {{ opacity: 0; transform: scale(0.2); }}
  }}
  .ring {{
    fill: none;
    stroke: url(#cyanGrad);
    stroke-width: 4;
  }}
</style>
<linearGradient id="cyanGrad" x1="0%" y1="0%" x2="100%" y2="100%">
  <stop offset="0%" stop-color="#0A192F" />
  <stop offset="50%" stop-color="#00B4D8" />
  <stop offset="100%" stop-color="#00D4FF" />
</linearGradient>
<clipPath id="roundClip">
  <rect x="6" y="6" width="{SVG_SIZE - 12}" height="{SVG_SIZE - 12}" rx="20" ry="20" />
</clipPath>
<mask id="chessMask">
  <rect x="0" y="0" width="{SVG_SIZE}" height="{SVG_SIZE}" fill="black" />
{rects_svg}
</mask>
</defs>
<rect x="6" y="6" width="{SVG_SIZE - 12}" height="{SVG_SIZE - 12}" rx="20" ry="20" fill="#0A192F" />
<g clip-path="url(#roundClip)">
<image href="{data_uri}" xlink:href="{data_uri}" x="6" y="6" width="{SVG_SIZE - 12}" height="{SVG_SIZE - 12}" preserveAspectRatio="xMidYMid slice" mask="url(#chessMask)" />
</g>
<rect class="ring" x="4" y="4" width="{SVG_SIZE - 8}" height="{SVG_SIZE - 8}" rx="22" ry="22" />
</svg>
'''


def main() -> None:
    data, content_type = fetch_avatar()
    data_uri = f"data:{content_type};base64,{base64.b64encode(data).decode('utf-8')}"
    svg = build_svg(data_uri)
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"Wrote {OUTPUT_FILE} ({len(svg)} bytes)")


if __name__ == "__main__":
    main()
