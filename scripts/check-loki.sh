#!/usr/bin/env sh
set -eu

echo "Labels known to Loki:"
curl -fsS 'http://127.0.0.1:3000/api/datasources/proxy/uid/loki/loki/api/v1/labels' \
  -u 'admin:course-demo-2026'
echo

echo "Recent failed authentications:"
QUERY='{service="auth-api",event="auth_failed"}'
curl -fsSG 'http://127.0.0.1:3000/api/datasources/proxy/uid/loki/loki/api/v1/query_range' \
  -u 'admin:course-demo-2026' \
  --data-urlencode "query=$QUERY" \
  --data-urlencode 'limit=5' \
  --data-urlencode 'direction=backward'
echo
