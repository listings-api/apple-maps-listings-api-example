"""Pulls the Apple Maps parts out of each saved response. Usage: python3 view.py sites|codes|status|connected|connect"""
import json, sys

kind = sys.argv[1]
FILE = {"connect": "connect-link"}.get(kind, kind)
FIELD = {"sites": "planSites", "codes": "getLocationsByStoreCodes", "status": "listingsForLocation",
         "connected": "connectedAccountsInfo", "connect": "createConnectUrl"}[kind]
body = json.load(open(f"{FILE}.json"))
# An error or a missing field is not an empty result: stop instead of printing zeros.
if not isinstance(body, dict) or body.get("error") or body.get("errors"):
    sys.exit(f"The {kind} request returned an error: {json.dumps(body)[:300]}")
data = body.get("data")
if not isinstance(data, dict) or FIELD not in data:
    sys.exit(f"The {kind} response has no {FIELD} field. Check the request.")
if data[FIELD] is None and kind != "codes":
    sys.exit(f"The {kind} response returned {FIELD}: null. Check the location ID and plan.")

if kind == "sites":
    sites = data["planSites"] if isinstance(data["planSites"], list) else []
    print(len(sites), "publishers")
    apple = next((s for s in sites if s.get("name") == "Apple Maps"), None)
    if not apple:
        sys.exit("Apple Maps is not on this plan.")
    print(json.dumps({k: apple.get(k) for k in ("name", "id", "url")}, indent=2))
    print("US supported:", "US" in (apple.get("supportedCountries") or []))
elif kind == "codes":
    found = data.get("getLocationsByStoreCodes")  # null when nothing matches
    if found is not None and not isinstance(found, list):
        sys.exit("The codes response is not a list or null. Check the request.")
    print("Matching store codes:", len(found or []))
    for loc in found or []:
        print(loc.get("storeId"), loc.get("id"))
elif kind == "status":
    rows = data["listingsForLocation"] if isinstance(data["listingsForLocation"], list) else []
    apple = [r for r in rows if (r.get("site") or {}).get("url") == "business.apple.com"]
    if not apple:
        sys.exit("No Apple Maps row for this location. Check the location ID and which sites it was sent to.")
    for r in apple:
        print("Apple Maps")
        print(json.dumps({k: r.get(k) for k in ("syncStatus", "displayStatus", "listingUrl", "actionRequired")}, indent=2))
        if r.get("syncIssue"):
            print("Sync issue:", r["syncIssue"])
elif kind == "connected":
    info = data["connectedAccountsInfo"]
    records = info.get("records") or []
    print("Apple accounts:", len(records))
    for a in records:
        # Only CONNECTED means updates can go through the owner's account. Anything else: send a new connect link.
        print(a.get("connectedAccountId"), a.get("status"))
elif kind == "connect":
    result = data["createConnectUrl"]
    # A relative or unreadable redirect URL can come back as success: true with url: null.
    if result.get("errors") or result.get("success") is not True or not result.get("url"):
        sys.exit(f"No connect link: {json.dumps(result)[:300]}")
    print("Send the owner to this link (one location, one use):")
    print(result["url"])
