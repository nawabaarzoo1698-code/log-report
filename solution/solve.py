import json
import re
from collections import Counter

LOG_PATH = "/app/access.log"
REPORT_PATH = "/app/report.json"

line_re = re.compile(
    r'^(?P<ip>\S+) \S+ \S+ \[(?P<time>[^\]]+)\] '
    r'"(?P<method>\S+) (?P<path>\S+) (?P<protocol>[^"]+)" '
    r'(?P<status>\d{3}) (?P<size>\S+)'
)

ips = set()
paths = Counter()
total_requests = 0

with open(LOG_PATH, "r", encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if not line:
            continue
        total_requests += 1
        match = line_re.match(line)
        if not match:
            raise ValueError(f"invalid access log line: {line}")
        ips.add(match.group("ip"))
        paths[match.group("path")] += 1

if total_requests == 0:
    raise ValueError("access.log contains no request lines")

top_path = max(paths.items(), key=lambda item: (item[1], item[0]))[0]
report = {
    "total_requests": total_requests,
    "unique_ips": len(ips),
    "top_path": top_path,
}

with open(REPORT_PATH, "w", encoding="utf-8") as out:
    json.dump(report, out, indent=2)

print(f"wrote {REPORT_PATH}")
