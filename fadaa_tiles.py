"""The map tiles every stop of the Fadaa map opens on, kept with the site, so flipping from space to space draws at once and
the map also works with no web server and no connection. Only the layers the map draws are kept. The rest of the world comes
live from OpenFreeMap. © OpenStreetMap contributors, OpenMapTiles, by OpenFreeMap.   python3 fadaa_tiles.py"""
import base64, gzip, json, math, os, urllib.request
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "prototypes/fadaa/tiles/")
KEEP = {b"landcover", b"landuse", b"water", b"waterway", b"transportation", b"transportation_name", b"water_name", b"poi", b"place", b"boundary"}
# longitude, latitude and zoom of the stops, as in map.js
STOPS = [(12.570351, 55.682397, 15.4476), (12.568439, 55.684358, 15.4476), (12.574481, 55.681794, 15.4476), (12.568108, 55.680907, 15.4476), (12.573694, 55.685183, 15.4476),
         (-73.96, 40.7265, 12.2), (-73.9985, 40.7168, 12.4), (-74.0045, 40.7485, 12.4), (-73.926, 40.7625, 12.4), (-73.9155, 40.6925, 12.4),
         (13.4014, 52.5265, 14.6), (-99.1587, 19.4193, 14.6), (51.5402, 25.2885, 14.2)]
VIEW = (1350, 1000)   # the map on a 1920 screen, beside the panel

get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()

def varint(b, i):
    n = s = 0
    while True:
        c = b[i]; i += 1; n |= (c & 127) << s; s += 7
        if c < 128: return n, i

def slim(b):
    """Drop the layers the map does not draw (buildings, house numbers)."""
    out, i = b"", 0
    while i < len(b):
        a = i; tag, i = varint(b, i); assert tag == 26, tag; n, i = varint(b, i); end = i + n; j = i; name = None
        while j < end and name is None:
            t, j = varint(b, j)
            if t & 7 == 2:
                m, j = varint(b, j)
                if t >> 3 == 1: name = b[j:j + m]
                j += m
            else: _, j = varint(b, j)
        if name in KEEP: out += b[a:end]
        i = end
    return out

T = {(0, 0, 0)} | {(1, x, y) for x in (0, 1) for y in (0, 1)}
for lon, lat, zoom in STOPS:
    z = min(14, int(zoom)); n = 2 ** z; px = 512 * 2 ** (zoom - z)
    cx = (lon + 180) / 360 * n; cy = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n; w, h = VIEW[0] / px / 2, VIEW[1] / px / 2
    T |= {(z, x, y) for x in range(int(cx - w), int(cx + w) + 1) for y in range(int(cy - h), int(cy + h) + 1)}

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); url = json.loads(get("https://tiles.openfreemap.org/planet"))["tiles"][0]; new = {}
    for z, x, y in sorted(T):
        b = get(url.format(z=z, x=x, y=y)); b = gzip.decompress(b) if b[:2] == b"\x1f\x8b" else b
        new[f"{z}-{x}-{y}"] = base64.b64encode(gzip.compress(slim(b), 9, mtime=0)).decode()
    for k, v in new.items(): open(f"{OUT}{k}.js", "w").write(f'fadaaTile("{k}","{v}")\n')
    open(OUT + "index.js", "w").write(f"window.FADAA_TILES={json.dumps(list(new), separators=(',', ':'))};\n")
    print(len(new), "tiles", sum(map(len, new.values())) // 1024, "KB")
