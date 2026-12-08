"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

def load(path="data/jobs.json"):
    with open(path) as f:
        return json.load(f)

def normalize_city(city):
    c = " ".join((city or "").split())  # trim + collapse inner spaces
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = (experience or "").lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience"))
    return y is not None and y <= 1

def canonical_url(url):
    """Lower-case scheme/host, drop utm_* / tracking params, fragment and trailing slash."""
    if not url:
        return ""
    p = urlsplit(url.strip())
    q = [(k, v) for k, v in parse_qsl(p.query) if not k.lower().startswith("utm_") and k.lower() not in {"ref", "fbclid", "gclid"}]
    return urlunsplit((p.scheme.lower(), p.netloc.lower(), p.path.rstrip("/"), urlencode(q), ""))

def _dedupe_key(j):
    norm = lambda s: " ".join((s or "").lower().split())
    # The URL is part of the key: in data/jobs.json the same company+title+city
    # is often a *different* post (different URL, date, experience), so keying on
    # those three alone silently threw real jobs away.
    return (norm(j.get("company")), norm(j.get("title")), normalize_city(j.get("city")), canonical_url(j.get("url")))

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city + URL, ignoring case and tracking params)."""
    seen, out = set(), []
    for j in jobs:
        k = _dedupe_key(j)
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Clean + filter jobs. city matches after normalising aliases/case; role_contains is a
    case-insensitive substring of the title. Returns new dicts, newest posted_on first."""
    out = [dict(j, city=normalize_city(j.get("city"))) for j in dedupe(jobs)]
    if fresher_only:
        out = [j for j in out if is_fresher(j)]
    if city and city.strip():
        want = normalize_city(city)
        out = [j for j in out if j["city"] == want]
    if role_contains and role_contains.strip():
        q = " ".join(role_contains.lower().split())
        out = [j for j in out if q in " ".join((j.get("title") or "").lower().split())]
    # ISO dates sort correctly as strings; id breaks ties so the order is stable.
    return sorted(out, key=lambda j: (j.get("posted_on") or "", j.get("id") or ""), reverse=True)
