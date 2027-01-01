"""MapLibre comes as modules, which a browser refuses to open straight from a folder. This writes the same library as plain
scripts: lib/maplibre-gl.js (window.maplibregl) and lib/maplibre-gl-worker.js (the worker as text, started from a blob).
Put a new release's maplibre-gl.mjs and maplibre-gl-worker.mjs in a folder and run   python3 fadaa_maplib.py <folder>"""
import json, os, re, sys
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "prototypes/fadaa/"); SRC = sys.argv[1]
END = re.compile(r"export\s*\{([^{}]*)\};?\s*(//# sourceMappingURL=\S*\s*)?$")
js = open(os.path.join(SRC, "maplibre-gl.mjs")).read(); m = END.search(js)
names = ",".join("{1}:{0}".format(*(p.split(" as ") * 2)[:2]) for p in m[1].replace("\n", "").split(",") if p.strip())
js = js[:m.start()].replace("import.meta.url", "document.baseURI"); assert "import.meta" not in js
open(OUT + "lib/maplibre-gl.js", "w").write(f'window.maplibregl=(()=>{{"use strict";\n{js}\nreturn{{{names}}}}})();\n')
wk = open(os.path.join(SRC, "maplibre-gl-worker.mjs")).read(); wk = wk[:END.search(wk).start()]
open(OUT + "lib/maplibre-gl-worker.js", "w").write("window.FADAA_WORKER=" + json.dumps(wk, ensure_ascii=False).replace("\u2028", "\\u2028").replace("\u2029", "\\u2029") + ";\n")
print("maplibre: plain scripts written")
