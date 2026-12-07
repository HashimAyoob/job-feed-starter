"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

def load(path="data/jobs.json"):
    with open(path) as f:
        return json.load(f)

def normalize_city(city):
    c = city.strip()
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city)."""
    seen, out = set(), []
    for j in jobs:
        k = (j["company"].strip().lower(),
             j["title"].strip().lower(), 
             normalize_city(j["city"]).strip().lower())
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def _clean_jobs(jobs, fresher_only=True):
    return [
        dict(j, city=normalize_city(j["city"]))
        for j in dedupe(jobs)
        if not fresher_only or is_fresher(j)
    ]

def fresher_feed(jobs):
    return _clean_jobs(jobs, fresher_only=True)

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter cleaned jobs by city and role substring, sorted newest first."""
    results = _clean_jobs(jobs, fresher_only=fresher_only)
    target_city = normalize_city(city).lower() if city and city.strip() else None
    needle = role_contains.strip().lower() if role_contains and role_contains.strip() else None

    if target_city is not None:
        results = [j for j in results if j["city"].lower() == target_city]
    if needle is not None:
        results = [j for j in results if needle in j["title"].lower()]

    return sorted(results, key=lambda j: j.get("posted_on", ""), reverse=True)
