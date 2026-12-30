import base64

INPUT_IMAGE = "binary1.jpg"
OUTPUT_SVG = "banner.svg"

with open(INPUT_IMAGE, "rb") as f:
    b64 = base64.b64encode(f.read()).decode("ascii")

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="160" viewBox="0 0 1200 160">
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
  <image href="data:image/jpeg;base64,{b64}" x="0" y="0" width="1200" height="160" preserveAspectRatio="xMidYMid slice" opacity="0.78" />
  <rect width="1200" height="160" fill="url(#oceanTint)" />
  <rect width="1200" height="160" fill="url(#fadeEdge)" />
  <line x1="0" y1="159" x2="1200" y2="159" stroke="#00D4FF" stroke-opacity="0.45" stroke-width="1.5" />
</svg>
'''

with open(OUTPUT_SVG, "w", encoding="utf-8") as f:
    f.write(svg)
