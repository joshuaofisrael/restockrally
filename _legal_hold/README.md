# Legal hold archive (RestockRally)

Reversible hold for media that lacked a recorded commercial licence in `src/content_rights.json`, or that only existed in the published `docs/` tree (live/Pages may be ahead of `src/`).

- Do not republish these files until Joshua approves a licence record with proof.
- Feature flags in `src/legal_config.py` control whether product-like or unrecorded media can render.
- URLs that previously served held assets should keep a 200 hold notice via the build, not a hard 404, unless counsel requires withdrawal.

Contents under `assets/news/` were copied from `docs/assets/news/*.webp` on 2027-01-01 during the legal-gate-2027-01 sprint.
