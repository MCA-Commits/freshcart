import base64
import json
import pathlib

root = pathlib.Path(r"c:\SDK\freshcart")
scratch = pathlib.Path(
    r"C:\Users\Abinithi.T\.gemini\antigravity\brain\437d8414-571e-48b3-bdbc-51c91fe448d5\scratch"
)
tmp_dir = root / ".upload_tmp"
tmp_dir.mkdir(parents=True, exist_ok=True)

manifest = json.loads((scratch / "clean_files.json").read_text(encoding="utf-8"))

inline_files = [f for f in manifest if f["file"] == "frontend/src/inventory/InventoryDashboard.jsx"]
to_upload = [f for f in manifest if f["file"] != "frontend/src/inventory/InventoryDashboard.jsx"]

small = [f for f in to_upload if f["size"] <= 5500]
medium = [f for f in to_upload if f["size"] > 5500]

chunks = []
cur = []
cur_bytes = 0
for f in small:
    if cur and (len(cur) >= 3 or cur_bytes + f["size"] > 5500):
        chunks.append(cur)
        cur = []
        cur_bytes = 0
    cur.append(f)
    cur_bytes += f["size"]
if cur:
    chunks.append(cur)

for f in medium:
    chunks.append([f])

# Distribute across 9 workers balanced by file count / size
workers = [[] for _ in range(9)]
for idx, ch in enumerate(chunks):
    workers[idx % 9].append(ch)

(tmp_dir / "plan.json").write_text(
    json.dumps({"workers": workers, "inline": inline_files}, indent=2),
    encoding="utf-8",
)

print(f"Upload files: {len(to_upload)} across {len(chunks)} chunks -> 9 workers (3 waves x 3)")
for i, w in enumerate(workers):
    print(f"  Worker {i}: {len(w)} chunks ({sum(len(c) for c in w)} files, {sum(x['size'] for c in w for x in c)} bytes)")
