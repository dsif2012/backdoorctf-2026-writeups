# Cache Out! (Web — 493 pts)

## Architectural Summary

`Cache Out!` is a Flask/Gunicorn ticketing web application placed behind a **Varnish 7.6** reverse proxy with Edge Side Includes (ESI) enabled.

- Users create support tickets with a `subject` and `body` and can submit them for background moderation review.
- During moderation, an internal worker searches verified records for entries matching the submitted `subject` prefix and pre-fetches the review endpoint `/admin/review/<ticket_uuid>` when a match occurs.

## Root Cause (Defensive Analysis)

Two subtle caching interactions combine into a **cache-state side channel**:

1. **Unexpected cacheability on private review responses**: Although the review endpoint sets private/non-cacheable headers, specific non-include ESI markup in user-supplied ticket bodies alters Varnish's caching behavior for that response even when literal include directives are blocked by input filtering.
2. **Observable cache occupancy via HTTP `Date` headers**: Subsequent unauthenticated `GET` requests to `/admin/review/<ticket_uuid>` expose no sensitive body content, yet the response `Date` header remains frozen when Varnish serves a cached entry warmed by the background reviewer and advances normally on cache misses.

## Key Engineering Observations

- **Asynchronous delay handling**: Background review queues exhibit variable latency (observed up to ~38 seconds). Distinguishing true negatives from queued reviews requires pairing each batch with a known-matching positive control entry.
- **Input normalization edge cases**: Ticket creation trims trailing whitespace on `subject`, meaning a candidate ending in space collapses to the previously matched prefix.
- **Character set assumptions**: Avoid assuming secret suffixes are strictly hexadecimal; full printable symbol fallback is necessary.

## Recommended Remediation

- Disable Varnish ESI processing globally on routes rendering user-generated content, or strip/escape all `<esi:*>` namespaces before upstream emission rather than blocklisting only `esi:include`.
- Enforce `Cache-Control: private, no-store` at the VCL `vcl_backend_response` boundary for `/admin/*` paths regardless of ESI flags, and require authentication before cache lookup.
- Decouple background moderation lookups from externally addressable URLs.
