"""Check Apos Audio products for stock and alert via ntfy when any variant is available."""
import json, os, sys, urllib.request

BASE = "https://apos.audio/products/"
PRODUCTS = {
    "FiiO M21": "apos-certified-fiio-m21-portable-high-res-lossless-music-player",
    "FiiO K13 R2R": "apos-certified-fiio-k13-r2r-desktop-dac-amp",
}
TOPIC = os.environ["NTFY_TOPIC"]
STATE_FILE = "last_state.json"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")

state = json.load(open(STATE_FILE)) if os.path.exists(STATE_FILE) else {}
new_state = dict(state)

for name, handle in PRODUCTS.items():
    url = BASE + handle
    try:
        req = urllib.request.Request(url + ".js", headers={"User-Agent": UA, "Accept": "application/json"})
        data = json.load(urllib.request.urlopen(req, timeout=30))
    except Exception as e:
        print(f"{name}: fetch failed: {e}")
        continue

    available = [v for v in data.get("variants", []) if v.get("available")]
    lines = [f"{v['title']} - ${v['price']/100:.2f}" for v in available]
    key = ",".join(sorted(str(v["id"]) for v in available))
    print(f"{name}: available = {lines or 'none'}")

    if key and key != state.get(handle, ""):
        msg = f"{name} IN STOCK at Apos:\n" + "\n".join(lines)
        urllib.request.urlopen(urllib.request.Request(
            f"https://ntfy.sh/{TOPIC}", data=msg.encode(),
            headers={"Title": f"{name} in stock!", "Priority": "urgent",
                     "Tags": "headphones", "Click": url}), timeout=30)
        print(f"{name}: alert sent")
    new_state[handle] = key

if new_state != state:
    with open(STATE_FILE, "w") as f:
        json.dump(new_state, f)
