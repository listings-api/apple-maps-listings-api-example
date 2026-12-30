#!/bin/bash
# Optional: only when the owner already has a verified Apple Business account.
# Creates a one-time connect link for ONE location. Make a fresh link for every location and every attempt.
# Needs a key with Write access. Usage: bash connect.sh <location ID> <success URL> <error URL>
set -eu
API="https://listingsapi.com/api/v4"
: "${LISTINGSAPI_KEY:?Set LISTINGSAPI_KEY first}"
LOC="${1:?location ID}"; OK_URL="${2:?absolute https success URL}"; ERR_URL="${3:?absolute https error URL}"
body=$(python3 -c 'import json,sys; print(json.dumps({"input": {"locationId": sys.argv[1], "site": "APPLE", "successUrl": sys.argv[2], "errorUrl": sys.argv[3]}}))' "$LOC" "$OK_URL" "$ERR_URL")
curl -fsS -X POST "$API/locations/oauth_connect_url" \
  -H "Authorization: API $LISTINGSAPI_KEY" \
  -H "Content-Type: application/json" \
  --data-binary "$body" -o connect-link.json
python3 view.py connect
