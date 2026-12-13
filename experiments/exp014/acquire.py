"""One-off official archive acquisition for research-only exploratory evaluation."""
import hashlib
import io
import json
import subprocess
import re
from pathlib import Path
from datetime import datetime, timezone
from urllib.request import urlopen
from zipfile import ZipFile

URL="https://archive.ics.uci.edu/static/public/224/gas+sensor+array+drift+dataset.zip"
SOURCE="https://doi.org/10.24432/C5RP6W"
NAMES={f"batch{i}.dat" for i in range(1,11)}

def read_batches(z):
    matches=[p for p in z.namelist() if Path(p).name in NAMES]
    if len(matches)==10 and {Path(p).name for p in matches}==NAMES:
        return {Path(p).name:z.read(p) for p in matches}
    for p in z.namelist():
        if Path(p).name.lower()=="dataset.zip":
            with ZipFile(io.BytesIO(z.read(p))) as nested:
                return read_batches(nested)
    raise ValueError("official archive layout not recognized")

def current_commit():
    sha = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    if not re.fullmatch(r"[0-9a-f]{40}", sha):
        raise ValueError("Expected a Git commit SHA")
    return sha

def main():
    code_commit = current_commit()
    with urlopen(URL,timeout=60) as response:
        raw=response.read(32*1024*1024+1)
    if len(raw)>32*1024*1024:
        raise ValueError("unexpected archive size")
    with ZipFile(io.BytesIO(raw)) as z:
        batches=read_batches(z)
    dest=Path("exp014-local-data")
    dest.mkdir(exist_ok=False)
    for k,v in batches.items():
        (dest/k).write_bytes(v)
    manifest={"source":SOURCE,"download_url":URL,"acquired_on":datetime.now(timezone.utc).isoformat(),
        "archive_sha256":hashlib.sha256(raw).hexdigest(),
        "protocol_commit":"44a2f74d0ccda864970536c62906681a833f06ab",
        "code_commit":code_commit,"batch10_revision_reference":"current official archive; UCI documents correction on 2013-10-14",
        "rights_review_reference":"UCI official page; research-only use, no raw redistribution",
        "sha256":{k:hashlib.sha256(v).hexdigest() for k,v in batches.items()}}
    Path("exp014-acquisition.json").write_text(json.dumps(manifest,indent=2))
    print("Acquired official UCI 224 archive SHA256:",manifest["archive_sha256"])

if __name__=="__main__":
    main()
