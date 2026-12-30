# Apple Maps listings API for multiple locations with curl

The [video](https://www.youtube.com/watch?v=wN_ATPBbKLI) and [written guide](https://www.listingsapi.com/blog/apple-maps-listings-api-multiple-locations?utm_source=github&utm_medium=syndication&utm_campaign=seed_content) show how to use an Apple Maps listings API for multiple locations when 3 branches share a name. The scripts call Listings API, a third-party REST API, at `https://listingsapi.com/api/v4`. You can look up 3 store codes in 1 request. Creating locations takes 1 request per store. The sample batch stops locally, and the video checks the status of a separate location in a demo account.

## What you need

- A Listings API account on the Enterprise plan for [Apple Maps sync](https://www.listingsapi.com/network/apple-maps?utm_source=github&utm_medium=syndication&utm_campaign=seed_content).
- A Read key for lookups and a Write key for creating locations or generating connect links.
- Python 3, Bash and curl.

Run the commands in this folder. Set `LISTINGSAPI_KEY` in your environment to the key for the current step. Start with Read access. For the status check, set `LOCATION_ID` to an existing location’s encoded ID. If you use a local `.env` file, copy `.env.example` and fill in the values. Load it in Bash with `set -a; . ./.env; set +a`.

## Files

| File | What it does |
| --- | --- |
| `branch-1.json`, `branch-2.json`, `branch-3.json` | Describe 3 sample Paw & Pine Demo stores in Portland, Oregon, with codes `PAW-01`, `PAW-02` and `PAW-03`. |
| `requests.sh` | Runs a lookup and saves the response in `sites.json`, `connected.json`, `codes.json` or `status.json`, then calls `view.py`. |
| `connect.sh` | Requests a single-use link for 1 location. Saves `connect-link.json` and calls `view.py connect`. |
| `view.py` | Reads saved JSON and prints the relevant fields. Stops on API errors or a missing result field. Checks that a successful connect response includes a URL. |
| `check.py` | Checks local branch files. With `--for-submit`, also checks for sample markers and requires `verify.py`. |
| `submit.sh` | Checks the whole batch before the first create. Posts each file separately and saves its response as `result-branch-*.json`. Stops on a curl or verification error. |
| `verify.py` | Checks the response for errors and requires success, a location ID and a matching store code. Prints the code and ID on success. |
| `webhook.py` | Shows how to pass an Apple Maps event to a callback. You supply the receiver and the callback. |
| `.env.example`, `.gitignore` | Show the environment variables and keep local settings and response files out of Git by default. |

## 1. Find the Apple Maps site ID

```bash
bash requests.sh sites
```

[GET /plan-sites](https://www.listingsapi.com/docs/api/plan-sites-list?utm_source=github&utm_medium=syndication&utm_campaign=seed_content) lists the publishers on your plan. Check the Apple Maps row for the site ID and confirm that the output says `US supported: True` for these US stores. The demo account returned `384`. Use the ID your account returns.

## 2. Connect the owner’s account if needed

An owner with a verified Apple Business account can authorize your app through a [connect link](https://listingsapi.com/guides/connect-apple-business-connect?utm_source=github&utm_medium=syndication&utm_campaign=seed_content). Otherwise, Listings API can submit through its own Apple Business Connect account. Apple verifies those details before publication.

For the owner route, use a Write key and an existing location ID. Set `SUCCESS_URL` and `ERROR_URL` to absolute HTTPS URLs in your app.

```bash
bash connect.sh "$LOCATION_ID" "$SUCCESS_URL" "$ERROR_URL"
```

The script posts to `/locations/oauth_connect_url` with `site` set to `APPLE`. The owner signs in through the printed link. Generate a fresh link for every location and every attempt. For a new store, return to this step once you have its ID.

After the redirect, switch back to a Read key.

```bash
bash requests.sh connected
```

This reads page 1 of `/connected-accounts` for `publisher=AppleAccount`, up to 20 records. Match the account ID before checking its status. Check later pages separately if needed. `CONNECTED` confirms permission only. Check the place card in step 7.

## 3. Prepare the branch files

Before you add real store details, copy the example folder outside Git and work in that copy. Keep only sample data in the public branch files.

Use 1 `branch-*.json` file per store. Before a real run, replace all sample details, including the 555 numbers and `.example` URLs. Give each branch a distinct `input.storeId` from your own system.

- Set `input.enabledSiteIds` to a list containing only your Apple Maps site ID. Replace the demo value `384` in the files and in `SITE_ID` in `check.py`. Omitting the list queues every publisher on the plan, subject to eligibility and exclusions.
- Look up the business category in [GET /sub-categories](https://www.listingsapi.com/docs/api/subcategories-overview?utm_source=github&utm_medium=syndication&utm_campaign=seed_content). Use its `databaseId` for `input.subCategoryId`. The demo account used `335` for Pet Store. This is a Listings API category.
- Write at least 200 characters for each `input.description`.

## 4. Check the files locally

```bash
python3 check.py
```

This sends nothing. It checks required fields and flags repeated store codes. It also checks the destination list, US country code, description length and phone format. Each phone number must have 10 digits and start with 2 through 9.

## 5. Look up existing stores

```bash
bash requests.sh codes
```

The script sends all the branch codes in 1 [GET /locations-by-store-codes](https://www.listingsapi.com/docs/api/locations-by-store-codes?utm_source=github&utm_medium=syndication&utm_campaign=seed_content) request. To check just 1 code, run `bash requests.sh codes PAW-02` with your own code in place of `PAW-02`.

The viewer treats `data.getLocationsByStoreCodes: null` as 0 matches. Compare addresses even then. An older record may use another code or have none. Set aside files for existing stores and [update those records by ID](https://www.listingsapi.com/guides/update-a-location?utm_source=github&utm_medium=syndication&utm_campaign=seed_content). The submit script does not run this lookup for you.

## 6. Review the batch before creating locations

```bash
python3 check.py --for-submit
```

This local check stops on the supplied samples with `No requests sent.` It looks for the words “example” or “demo” in the name, street, URL or description. It also blocks phone numbers with `5550` in positions 4 through 7. Review the data yourself, since these checks catch only those patterns.

**The next command can create real locations.** Start with just 1 approved file matching `branch-*.json` in this folder. Set `LISTINGSAPI_KEY` to a Write key.

```bash
bash submit.sh
```

After the same local check passes, the loop sends [POST /locations](https://www.listingsapi.com/docs/api/locations-create?utm_source=github&utm_medium=syndication&utm_campaign=seed_content) once per matching file. Even HTTP 200 can contain errors. The verifier checks top-level errors and `data.createLocation.errors` before accepting the result. Save the returned ID alongside the store code.

If the connection drops, look up that code again before retrying. The create may have succeeded. Set aside every confirmed create before restarting the loop. It processes all matching files again.

## 7. Check the Apple Maps listing

With a Read key and `LOCATION_ID` set to the location you want to check, run

```bash
bash requests.sh status
```

The script reads `GET /locations/{locationId}/listings/premium`. The viewer selects rows where `site.url` is `business.apple.com`. The existing demo location showed `IN_PROGRESS` and a null `listingUrl`. Apple’s response was still pending.

| Result | What to do |
| --- | --- |
| `REQUIRING_ACTION` with `actionRequired: true` | Show the manager the `displayStatus` and any available details. |
| `FAILED` | Check `syncIssue` if present. |
| `SYNCED` with a `listingUrl` | Open the link and match the address to the branch before telling the owner it’s live. |

## 8. Recheck after a webhook

`webhook.py` is a design example. Its `handle` function filters for `listing.submission` events where `data.site.name` is `Apple Maps`. It passes `data.location_id` and the top-level `status` and `live_link` to your `recheck` callback.

Have your receiver return HTTP 200 within 5 seconds and queue the status check in step 7 for that ID. The [webhook reports terminal outcomes](https://www.listingsapi.com/guides/check-listing-status-and-live-links?utm_source=github&utm_medium=syndication&utm_campaign=seed_content) and delivery is never retried. Check pending records separately in case no event arrives.

## Keep credentials private

Keep keys in environment variables. Never commit `.env`, real keys or customer data. Treat saved responses and single-use links as private.
