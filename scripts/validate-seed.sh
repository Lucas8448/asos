#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${1:-http://localhost:8000/api/v1}"

check() {
    local endpoint="$1"
    local expected="$2"
    local label="$3"
    local count
    count=$(curl -sf "$BASE_URL/$endpoint" | python3 -c "import sys,json; print(len(json.load(sys.stdin)))")
    if [ "$count" -ne "$expected" ]; then
        echo "FAIL: $label — expected $expected, got $count"
        exit 1
    fi
    echo "OK: $label = $count"
}

check "missions" 1 "missions"
check "teams" 3 "teams"
check "assets" 30 "assets"
check "objectives" 4 "objectives"
check "constraints" 2 "constraints"
check "threat-zones" 2 "threat zones"

echo ""
echo "All seed validations passed."
