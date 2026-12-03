"""Check Apos Audio FiiO M21 stock and alert via ntfy when any variant is available."""
import json, os, sys, urllib.request

PRODUCT = "https://apos.audio/products/apos-certified-fiio-m21-portable-high-res-lossless-music-player"
TOPIC = os.environ["NTFY_TOPIC"]
STATE_FILE = "last_state.txt"

req = urllib.request.Request(PRODUCT + ".js", headers={
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/131.0 Safari/537.36",
    "Accept": "application/json"})
try:
    data = json.load(urllib.request.urlopen(req, timeout=30))
except Exception as e:
    print(f"Fetch failed: {e}")
    sys.exit(0)  # don't fail the run; try again next time

available = [v for v in data.get("variants", []) if v.get("available")]
lines = [f"{v['title']} - ${v['price']/100:.2f}" for v in available]
state = "\n".join(sorted(str(v["id"]) for v in available))

old = open(STATE_FILE).read().strip() if os.path.exists(STATE_FILE) else ""
print("Available:", lines or "none")

if state and state != old:
    msg = "FiiO M21 IN STOCK at Apos:\n" + "\n".join(lines)
    urllib.request.urlopen(urllib.request.Request(
        f"https://ntfy.sh/{TOPIC}", data=msg.encode(),
        headers={"Title": "FiiO M21 in stock!", "Priority": "urgent",
                 "Tags": "headphones", "Click": PRODUCT}), timeout=30)
    print("Alert sent")

if state != old:
    with open(STATE_FILE, "w") as f:
        f.write(state)
