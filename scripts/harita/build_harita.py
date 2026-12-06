"""Türkiye haritası SVG'si üretir (Natural Earth / world-atlas 50m verisi).
Kullanım: python3 scripts/harita/build_harita.py /tmp/geo/tr.json > çıktı"""
import json, math, sys
geo = json.load(open(sys.argv[1]))
LON0, LON1, LAT0, LAT1 = 25.6, 44.9, 35.75, 42.2
K = math.cos(math.radians(39))
W = 1000
SC = W / ((LON1 - LON0) * K)
H = round((LAT1 - LAT0) * SC)
def p(lon, lat): return ((lon - LON0) * K * SC, (LAT1 - lat) * SC)
def simp(ring, tol=1.6):
    out = [ring[0]]
    for q in ring[1:]:
        a = p(*out[-1]); b = p(*q)
        if math.hypot(a[0]-b[0], a[1]-b[1]) >= tol: out.append(q)
    return out
d = ''
for poly in geo['coordinates']:
    for ring in poly:
        r = simp(ring)
        if len(r) < 4: continue
        d += 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in (p(*c) for c in r)) + 'Z'
CITIES = """41.68 26.56|41.73 27.22|40.98 27.51|41.01 28.98|40.77 29.92|40.78 30.40|40.19 29.06|40.15 26.41|39.65 27.88|38.42 27.14|38.61 27.43|37.84 27.84|37.22 28.36|37.78 29.09|38.68 29.41|38.76 30.54|39.42 29.98|39.78 30.52|40.73 31.61|41.45 31.79|41.38 33.78|42.03 35.15|41.29 36.33|40.98 37.88|41.00 39.72|41.02 40.52|41.18 41.82|39.93 32.86|37.87 32.49|36.90 30.70|37.76 30.55|36.81 34.64|37.00 35.32|36.20 36.16|37.07 37.38|38.73 35.48|39.75 37.02|39.15 34.16|40.55 34.95|39.82 34.81|38.35 38.31|37.58 36.93|37.16 38.79|37.91 40.24|37.31 40.74|37.88 41.13|38.67 39.22|39.75 39.49|39.90 41.27|40.60 43.10|39.72 43.05|38.49 43.38|38.40 42.11|38.75 41.50|37.58 43.74|37.52 42.46|37.93 41.94|39.11 39.55|38.88 40.50|39.92 44.04|40.91 38.39|40.31 36.55|40.65 35.83|37.18 33.22|37.97 34.68|38.37 34.03|38.62 34.71|37.72 30.29|37.76 38.28|37.07 36.25|36.72 37.12|41.63 32.34|41.20 32.62|40.60 33.61|40.84 31.16|40.65 29.27|40.14 29.98|40.46 39.48|40.26 40.22|41.11 42.70"""
pts = sorted((p(float(b), float(a)) for a, b in (c.split() for c in CITIES.split('|'))), key=lambda q: q[0])
TOTAL = 3.2
g = ''
for i, (x, y) in enumerate(pts):
    dl = round(i / (len(pts) - 1) * TOTAL, 2)
    tw = round(2 + (i * 7 % 11) * .45, 2)
    g += (f'<g class="kg-map__pt" style="--d:{dl}s;--t:{tw}s" transform="translate({x:.0f} {y:.0f})">'
          f'<circle class="kg-map__ring" r="9"/><circle class="kg-map__dot" r="7.5"/>'
          f'<g class="kg-map__box"><rect x="-9" y="-36" width="18" height="16" rx="2"/><path d="M-9 -29.5h18M0 -36v6.5"/></g></g>')
print(f'<svg class="kg-map" viewBox="0 0 {W} {H}" role="img" aria-label="Türkiye haritası: tüm illere gönderim"><path class="kg-map__land" d="{d}"/>{g}</svg>')
