import json
import re
from collections import Counter
from pathlib import Path

REPORT_PATH = Path("/app/report.json")
ACCESS_LOG = Path("/app/access.log")
EXPECTED_KEYS = {"total_requests", "unique_ips", "top_path"}

LINE_RE = re.compile(
    r'^(?P<ip>\S+) \S+ \S+ \[(?P<time>[^\]]+)\] '
    r'"(?P<method>\S+) (?P<path>\S+) (?P<protocol>[^"]+)" '
    r'(?P<status>\d{3}) (?P<size>\S+)'
)


def load_report():
    return json.loads(REPORT_PATH.read_text(encoding="utf-8"))


def load_access_log():
    lines = [line.strip() for line in ACCESS_LOG.read_text(encoding="utf-8").splitlines() if line.strip()]
    return lines


def test_report_exists_and_has_valid_json_with_exact_keys():
    """Success criterion 1: /app/report.json exists and contains valid JSON with exactly the required keys."""
    assert REPORT_PATH.exists(), "/app/report.json must exist"

    payload = load_report()
    assert isinstance(payload, dict), "/app/report.json must contain a JSON object"
    assert set(payload.keys()) == EXPECTED_KEYS, f"report.json must contain exactly keys {sorted(EXPECTED_KEYS)}"


def test_total_requests_matches_access_log():
    """Success criterion 2: total_requests is the total number of request lines in /app/access.log."""
    payload = load_report()
    lines = load_access_log()
    assert payload["total_requests"] == len(lines)


def test_unique_ips_matches_access_log():
    """Success criterion 3: unique_ips is the number of distinct client IP addresses in /app/access.log."""
    payload = load_report()
    lines = load_access_log()
    ips = {line.split()[0] for line in lines}
    assert payload["unique_ips"] == len(ips)


def test_top_path_matches_most_frequent_access_log_path():
    """Success criterion 4: top_path is the request path that appears most often in /app/access.log."""
    payload = load_report()
    lines = load_access_log()
    paths = []
    for line in lines:
        match = LINE_RE.match(line)
        assert match, f"invalid access log line: {line}"
        paths.append(match.group("path"))

    counts = Counter(paths)
    expected_top_path = max(counts.items(), key=lambda item: (item[1], item[0]))[0]
    assert payload["top_path"] == expected_top_path
