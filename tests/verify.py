import json
import re
import sys
from collections import Counter
from pathlib import Path

LOG_DIR = Path("/logs/verifier")
LOG_DIR.mkdir(parents=True, exist_ok=True)
REPORT_PATH = Path("/app/report.json")
ACCESS_LOG = Path("/app/access.log")

line_re = re.compile(
    r'^(?P<ip>\S+) \S+ \S+ \[(?P<time>[^\]]+)\] '
    r'"(?P<method>\S+) (?P<path>\S+) (?P<protocol>[^"]+)" '
    r'(?P<status>\d{3}) (?P<size>\S+)'
)

reward = 0
checks = []

try:
    if not REPORT_PATH.exists():
        raise AssertionError("report.json not found")
    if not ACCESS_LOG.exists():
        raise AssertionError("access.log not found")

    expected = {}
    paths = Counter()
    ips = set()
    total_requests = 0

    with ACCESS_LOG.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            total_requests += 1
            match = line_re.match(line)
            if not match:
                raise AssertionError(f"invalid access log line: {line}")
            ips.add(match.group("ip"))
            paths[match.group("path")] += 1

    if total_requests == 0:
        raise AssertionError("access.log contains no request lines")

    expected = {
        "total_requests": total_requests,
        "unique_ips": len(ips),
        "top_path": max(paths.items(), key=lambda item: (item[1], item[0]))[0],
    }

    payload = json.loads(REPORT_PATH.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise AssertionError("report.json must contain a JSON object")
    if set(payload.keys()) != set(expected.keys()):
        raise AssertionError(
            f"report.json keys must be exactly {sorted(expected.keys())}, got {sorted(payload.keys())}"
        )

    for key, expected_value in expected.items():
        if payload.get(key) != expected_value:
            raise AssertionError(
                f"expected {key}={expected_value!r}, got {payload.get(key)!r}"
            )

    checks.append({
        "name": "report_validation",
        "status": "pass",
        "message": "report.json contains the expected summary values computed from /app/access.log",
    })
    reward = 1
except Exception as exc:
    checks.append({"name": "report_validation", "status": "fail", "message": str(exc)})

ctrf = {
    "format_version": "0.1",
    "reward": reward,
    "output_files": [str(REPORT_PATH)],
    "checks": checks,
}

LOG_DIR.joinpath("ctrf.json").write_text(json.dumps(ctrf, indent=2), encoding="utf-8")
Path("/logs/verifier/reward.txt").write_text(str(reward), encoding="utf-8")

if reward != 1:
    sys.exit(1)
