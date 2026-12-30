#!/usr/bin/env sh
set -eu

BASE_URL="${BASE_URL:-http://127.0.0.1:18080}"

echo "[1/5] Successful authentication"
curl -sS -X POST "$BASE_URL/api/login" \
  -H 'Content-Type: application/json' \
  -H 'User-Agent: course-demo/1.0' \
  --data '{"user":"student","password":"student123"}'
echo

echo "[2/5] Authorized profile request"
curl -sS "$BASE_URL/api/profile" \
  -H 'Authorization: Bearer demo-token' \
  -H 'User-Agent: course-demo/1.0'
echo

echo "[3/5] Generating 12 failed logins"
i=1
while [ "$i" -le 12 ]; do
  curl -sS -o /dev/null -X POST "$BASE_URL/api/login" \
    -H 'Content-Type: application/json' \
    -H 'User-Agent: security-test/1.0' \
    --data "{\"user\":\"student\",\"password\":\"wrong-$i\"}"
  i=$((i + 1))
done

echo "[4/5] Generating 30 unknown-path requests"
i=1
while [ "$i" -le 30 ]; do
  curl -sS -o /dev/null "$BASE_URL/probe-$i" -H 'User-Agent: scanner-demo/1.0'
  i=$((i + 1))
done

echo "[5/5] Generating 3 controlled server errors"
i=1
while [ "$i" -le 3 ]; do
  curl -sS -o /dev/null "$BASE_URL/api/demo/error" -H 'User-Agent: course-demo/1.0'
  i=$((i + 1))
done

echo "Demo events generated. Open http://127.0.0.1:3000/d/container-security-overview"
