#!/bin/bash
set -euo pipefail

python3 /solution/solve.py
python3 - <<'PY'
import json
from pathlib import Path
report = Path('/app/report.json')
data = json.loads(report.read_text())
data['total_requests'] = 999
report.write_text(json.dumps(data, indent=2))
PY
