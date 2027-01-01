"""Feature flags for the 2027-01 legal gate. Defaults fail closed for media and tracking."""
import os

def _flag(name, default=True):
    raw = os.environ.get(name)
    if raw is None:
        return default
    return raw.strip().lower() not in ("0", "false", "no", "off")

# Withhold hero/body media that is not listed with licence+evidence in content_rights.json.
LEGAL_HOLD_UNRECORDED_MEDIA = _flag("LEGAL_HOLD_UNRECORDED_MEDIA", True)
# Do not ship brand logo marks (Nike/Jordan/adidas/etc.). Site logo only.
LEGAL_HOLD_BRAND_LOGOS = _flag("LEGAL_HOLD_BRAND_LOGOS", True)
# Load Cloudflare Web Analytics beacon only after analytics consent (conservative).
LEGAL_HOLD_CF_ANALYTICS_UNTIL_CONSENT = _flag("LEGAL_HOLD_CF_ANALYTICS_UNTIL_CONSENT", True)
# Prefer brand/retailer pages; secondary calendars render as Reported, not Announced.
LEGAL_HOLD_REQUIRE_CLAIM_LABELS = _flag("LEGAL_HOLD_REQUIRE_CLAIM_LABELS", True)

OFFICIAL_HOST_FRAGMENTS = (
    "nike.com",
    "adidas.com",
    "newbalance.com",
    "converse.com",
    "reebok.com",
    "puma.com",
    "asics.com",
    "footlocker.com",
    "finishline.com",
    "jdsports.com",
    "snkrs.com",
)

RUMOR_HOST_FRAGMENTS = (
    "reddit.com",
    "leak",
    "rumor",
)

CLAIM_LABELS = ("announced", "reported", "rumored")

CF_BEACON_TOKEN = "eac63f2b5dbc4539a2d95249baab6472"
