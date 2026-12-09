#!/bin/bash
# Moves the generated WB page visuals aside and rebuilds them (Power BI must be closed).
set -e
cd "$(dirname "$0")/.."
python3 - <<'PY'
import uuid
from pathlib import Path
P = Path("pbip/India_Procurement_Monitor.Report/definition/pages")
for pid in ["5c38d998415404b5b39d", "a1b2c3d4e5f60718293a", "b2c3d4e5f6071829304b", "c3d4e5f60718293a4b5c"]:
    v = P / pid / "visuals"
    if v.exists() and any(v.iterdir()):
        t = Path("_to_delete") / f"{pid}_{uuid.uuid4().hex[:6]}"; t.parent.mkdir(exist_ok=True); v.rename(t)
PY
python3 tools/report_patch.py pbip/India_Procurement_Monitor.Report tools/assets
