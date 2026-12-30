"""Design example: handle the listing.submission webhook, then read the status again for that location.
Answer with 200 within 5 seconds and do the work afterwards; the event is not retried.
listing.submission has an older shape: status and live_link sit next to event and data,
and data.location_id is the base64 location ID that the other requests take."""


def handle(payload, recheck):
    if payload.get("event") != "listing.submission":
        return
    data = payload.get("data") or {}
    if (data.get("site") or {}).get("name") != "Apple Maps":
        return
    # Don't trust the event alone: queue a fresh status read (GET /locations/{id}/listings/premium).
    recheck(data["location_id"], payload.get("status"), payload.get("live_link"))
