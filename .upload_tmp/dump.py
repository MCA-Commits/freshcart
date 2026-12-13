import base64
import json
import pathlib
import sys

root = pathlib.Path(r"c:\SDK\freshcart")
plan = json.loads((root / ".upload_tmp" / "plan.json").read_text(encoding="utf-8"))

w_idx = int(sys.argv[1])
c_idx = int(sys.argv[2])
chunks = plan["workers"][w_idx]
if c_idx >= len(chunks):
    print("NO_MORE_CHUNKS")
    sys.exit(0)

for item in chunks[c_idx]:
    raw = (root / item["file"]).read_bytes()
    b64 = base64.encodebytes(raw).decode("ascii").strip()
    print(f"FILE:{item['file']}")
    print(f"SHA:{item['sha']}")
    print(f"SIZE:{item['size']}")
    print("B64_START")
    print(b64)
    print("B64_END")
