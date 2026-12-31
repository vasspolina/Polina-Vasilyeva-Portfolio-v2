"""The opening view's map tiles, kept with the site so Copenhagen draws at once: the zoom 14 tiles round it, and those
above them. © OpenStreetMap contributors, OpenMapTiles, by OpenFreeMap.   python3 fadaa_tiles.py"""
import gzip, json, os, urllib.request
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "prototypes/fadaa/tiles/")
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()
url = json.loads(get("https://tiles.openfreemap.org/planet"))["tiles"][0]
T = [(14, x, y) for x in (8763, 8764) for y in (5126, 5127, 5128)]
os.makedirs(OUT, exist_ok=True)
for z, x, y in T:
    b = get(url.format(z=z, x=x, y=y)); b = gzip.decompress(b) if b[:2] == b"\x1f\x8b" else b
    open(f"{OUT}{z}-{x}-{y}.pbf", "wb").write(b); print(z, x, y, len(b))
