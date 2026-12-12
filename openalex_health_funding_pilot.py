"""
OpenAlex health research funding: pilot queries
Author: Victor Luckyboy Dzramado (ORCID 0009-0007-1738-963X)

Reproduces the pilot indicators in my OpenAlex proposal:
  1. Health Sciences works (OpenAlex domain 4) in a given year, and the share linked to any funder
  2. The same for works with at least one author affiliated in a chosen country
  3. Top funders acknowledged by that country's health works
  4. Funders registered in OpenAlex by country

Usage:  python openalex_health_funding_pilot.py --year 2023 --country GH --email you@example.com
Outputs: CSV files in ./output and a small JSON summary.
"""
import argparse
import csv
import json
import os
import time

import requests

BASE = "https://api.openalex.org"


def get(endpoint, params, email, retries=3):
    """GET an OpenAlex endpoint politely, with simple retry and backoff."""
    params = dict(params, mailto=email)
    for attempt in range(retries):
        r = requests.get(f"{BASE}/{endpoint}", params=params, timeout=60)
        if r.status_code == 200:
            return r.json()
        time.sleep(2 ** attempt)
    r.raise_for_status()


def count(filters, email):
    return get("works", {"filter": filters, "per_page": 1}, email)["meta"]["count"]


def group(endpoint, filters, group_by, email):
    params = {"group_by": group_by}
    if filters:
        params["filter"] = filters
    return get(endpoint, params, email)["group_by"]


def write_csv(path, rows, header):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--year", default="2023")
    ap.add_argument("--country", default="GH")
    ap.add_argument("--email", required=True, help="contact email for the OpenAlex polite pool")
    a = ap.parse_args()
    os.makedirs("output", exist_ok=True)

    health = f"publication_year:{a.year},primary_topic.domain.id:4"
    local = f"{health},authorships.countries:{a.country}"

    summary = {
        "year": a.year,
        "country": a.country,
        "health_works_global": count(health, a.email),
        "health_works_global_with_funder": count(f"{health},funders.id:!null", a.email),
        "health_works_country": count(local, a.email),
        "health_works_country_with_funder": count(f"{local},funders.id:!null", a.email),
    }
    summary["coverage_global_pct"] = round(100 * summary["health_works_global_with_funder"] / summary["health_works_global"], 1)
    summary["coverage_country_pct"] = round(100 * summary["health_works_country_with_funder"] / summary["health_works_country"], 1)

    top = group("works", local, "funders.id", a.email)
    write_csv(f"output/top_funders_{a.country}_{a.year}.csv",
              [(g["key"], g["key_display_name"], g["count"]) for g in top],
              ["funder_id", "funder", "works"])

    reg = group("funders", None, "country_code", a.email)
    write_csv("output/funders_by_country.csv",
              [(g["key"].split("/")[-1], g["key_display_name"], g["count"]) for g in reg],
              ["country_code", "country", "funders"])
    summary["funders_registered_in_country"] = next(
        (g["count"] for g in reg if g["key"].endswith(a.country)), 0)

    with open("output/summary.json", "w") as f:
        json.dump(summary, f, indent=2)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
