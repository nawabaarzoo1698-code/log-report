Produce a JSON report at `/app/report.json` summarizing the supplied access log at `/app/access.log`.

Success criteria:

1. `/app/report.json` exists and contains valid JSON with exactly the keys `total_requests`, `unique_ips`, and `top_path`.
2. `total_requests` is the total number of request lines in `/app/access.log`.
3. `unique_ips` is the number of distinct client IP addresses in `/app/access.log`.
4. `top_path` is the request path that appears most often in `/app/access.log`.

The verifier computes expected values from `/app/access.log` and checks that `/app/report.json` matches those values exactly.
