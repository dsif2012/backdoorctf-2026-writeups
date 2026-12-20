# SnipStash (Web — 473 pts)

## Architectural Summary

`SnipStash` is a client-side note preview application bundled with Webpack, featuring a moderation preview workflow where an automated headless browser visits user-submitted note URLs while holding challenge state in `localStorage`.

Standard script tags and inline event handlers are removed by client-side HTML sanitization.

## Root Cause (Defensive Analysis)

Two client-side trust-boundary weaknesses interact when user HTML is rendered inside the preview container:

1. **Nested object construction without prototype-key filtering**: Frontend logic parses `name` attributes from preview form inputs into nested JavaScript objects without rejecting special keys (`__proto__`, `constructor`, `prototype`). Setting an inherited `widgets.enabled` property unexpectedly activates the optional widget subsystem, causing the application to fetch widget metadata and dynamically load a Webpack chunk.
2. **Implicit reliance on `document.currentScript` for dynamic chunk base URLs**: Webpack's automatic `publicPath` calculation inspects `document.currentScript.src`. Because named HTML elements in the rendered preview shadow properties on `document` (DOM clobbering), the chunk loader can be redirected to an unintended script origin even under a strict nonce/dynamic script policy.

## Key Engineering Observations

- Client-side sanitization alone does not neutralize gadget chains built out of existing application loaders (such as Webpack's runtime chunk loader) when DOM clobbering and prototype pollution coexist.
- Sensitive tokens stored in `localStorage` share the same origin trust boundary as scripts executing in that document context.

## Recommended Remediation

- Use `Object.create(null)` for dynamically keyed dictionaries and explicitly block `__proto__`, `constructor`, and `prototype` in form-to-object parsers.
- Configure an explicit, static Webpack `output.publicPath` (for example `/static/`) rather than relying on `auto` / `document.currentScript.src`.
- Configure the HTML sanitizer to disallow or namespace `id` and `name` attributes (`SANITIZE_NAMED_PROPS`) to prevent DOM clobbering of built-in `document` properties.
- Keep sensitive secrets out of browser `localStorage`; prefer `HttpOnly`, `SameSite` cookies scoped strictly to required endpoints.
