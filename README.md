# OpenAlex health research funding: pilot queries

Pilot code for my proposal to the OpenAlex call for proposals on the
[health research funding landscape](https://blog.openalex.org/call-for-proposals-health-research-funding-landscape/).

It uses the free [OpenAlex API](https://docs.openalex.org/) to measure how much
health research is linked to a funder, globally and for one country, and which
funders support that country's health research.

**Author:** Victor Luckyboy Dzramado, MPhil student in Epidemiology and Biostatistics,
University of Cape Coast, Ghana · ORCID [0009-0007-1738-963X](https://orcid.org/0009-0007-1738-963X)

## What it computes

For a chosen publication year and country (default: 2023, Ghana):

1. Health Sciences works (OpenAlex domain 4) published worldwide, and the share linked to any funder
2. The same for works with at least one author affiliated in the chosen country
3. The top funders acknowledged by that country's health works
4. The number of funders registered in OpenAlex, by country

Funder coverage is the share of works with at least one `funders.id`. A work with
no funder recorded may still have been funded, so coverage is a lower bound on
funding, not a measure of it. My proposal treats this missing funder metadata as a
missing data problem.

## Requirements

- Python 3.8 or later
- `requests`

```bash
pip install -r requirements.txt
```

## Usage

```bash
python openalex_health_funding_pilot.py --year 2023 --country GH --email you@example.com
```

| Argument    | Default | Meaning |
|-------------|---------|---------|
| `--year`    | `2023`  | Publication year |
| `--country` | `GH`    | ISO 3166-1 alpha-2 country code of an author affiliation |
| `--email`   | (required) | Your email address, sent to OpenAlex so requests use the faster "polite pool" |

## Outputs

Written to `./output`:

| File | Contents |
|------|----------|
| `summary.json` | Work counts, funder coverage (%) for the world and the country, and funders registered in the country |
| `top_funders_<country>_<year>.csv` | Funders acknowledged by the country's health works, with work counts |
| `funders_by_country.csv` | Funders registered in OpenAlex, by country |

OpenAlex is updated continuously, so counts change slightly between runs.
The figures in my proposal come from queries run in December 2026.

## How it works

The script sends a small number of aggregate requests to the OpenAlex API. It uses
`meta.count` for totals and `group_by` for funder breakdowns, so it never pages
through individual records. Failed requests are retried with exponential backoff.

## Data licence

OpenAlex data is released under [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
