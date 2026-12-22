# Market Swarm

[![CI](https://github.com/rockywuest/market-swarm/actions/workflows/ci.yml/badge.svg)](https://github.com/rockywuest/market-swarm/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](pyproject.toml)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

**Generate product hypotheses. Check food concepts with a blind tasting.**

Market Swarm supports two distinct workflows:

- **Blind tasting:** Prepare three coded samples in counterbalanced order, collect
  overall-liking ratings, and compare up to two candidates against a reference.
  Runs locally without an LLM or API key. You collect and supply the ratings.
- **Persona simulation:** Use fictional trade, category or consumer roles to
  generate questions worth testing. Outputs are synthetic and are not market,
  listing, purchase or sales forecasts.

## Start with a blind tasting (DE)

See the [tasting guide](docs/sensory.md), [field setup and CSV import guide](docs/sensory/field-guide-de.md),
and [printable participant sheet](docs/sensory/participant-sheet-de.pdf).
The dry run in the tasting guide uses artificial responses only. It demonstrates
setup and analysis, not a result from people.

## Offline mock example

[View the static example](https://rockywuest.github.io/market-swarm/demo/), or
run it locally with Python 3.11+:

```bash
git clone https://github.com/rockywuest/market-swarm.git
cd market-swarm
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
MARKET_SWARM_MOCK=1 python -m market_swarm simulate \
  --product examples/oat-bar-protein.yaml
```

Mock results are deterministic example output: **no LLM and no people**. For an
LLM-backed **simulation**, configure an API key in `.env` and omit the mock flag.
Use `python server.py` for the local dashboard. Model responses remain fictional;
the public static demo does not accept uploads or run simulations.

## The approach

Every persona is a YAML file with a distinct role, numbered priorities and
hard thresholds — a hard-discount buyer who walks away above a price point,
an in-house category manager who thinks in line capacity and cannibalization,
a health-conscious consumer who reads the ingredient list first. The engine is
industry-agnostic; industry knowledge lives in **packs**:

```
┌─────────────────────────────────────────────────────────┐
│                      Market Swarm                        │
│                                                          │
│  product.yaml ──►  Industry Pack  ──►  Simulation Engine │
│                    (personas +          (async, mock     │
│                     prompt builder)      mode, retries)  │
│                             │                            │
│                             ▼                            │
│               Scores · Objections · Channel Δ            │
│               CLI · Dashboard · PDF/PPTX export          │
└─────────────────────────────────────────────────────────┘
```

Adding an industry = adding a directory. No engine changes
(`market_swarm/industry_packs/` — the registry discovers packs at runtime).

## Industry packs

| Pack | Personas | Status |
|---|---|---|
| **FMCG / Food** — hard-discount, full-range, drugstore buyers; in-house & retail category managers; four consumer archetypes | 12 | ✅ Available |
| **B2B SaaS** — decision makers, users, IT/security, procurement | 10 | ✅ Available |
| **Pharma / Healthcare** — payers, hospital pharmacists, GPs, regulators-context | 10 | ✅ Available |
| **Automotive / Mobility** — fleet managers, dealers, TCO-driven buyers | 10 | ✅ Available |
| Financial Services · Real Estate · Retail/D2C · Energy | — | Roadmap |

The FMCG pack models simplified trade considerations (margin floors, shelf-space productivity in EUR per linear meter,
cannibalization logic, promo mechanics), not generic "retail buyer" prompts.

**Scaling beyond expert panels:** for consumer swarms of hundreds or
thousands of demographically weighted personas, see
[`docs/persona-sources.md`](docs/persona-sources.md) — a curated, license-aware
guide to open persona datasets (Nemotron-Personas, FinePersonas), official
statistics for census-grounded generation, and why there is a
Germany/EU-shaped gap this project intends to fill.

## Product definition

```yaml
product:
  name: "NordOat Protein Bar"
  brand: "NordOat Foods"
  category: "Snack Bars"
  product_type: fmcg
  pricing:
    trade_price_eur: 0.85
    rrp_eur: 1.49
  claims: ["12g protein", "vegan", "no added sugar"]
  competitors:
    - name: "ProBar Elite"
      rrp_eur: 2.49
simulation:
  focus_areas: ["pricing", "differentiation", "channel fit"]
```

See `examples/` for complete definitions across all four packs.

## Limitations & Validation

Persona simulation output is **synthetic** and has not been validated against
real launch outcomes. The tasting tool analyzes supplied scores from a defined
study; it does not verify how collection, eligibility or blinding were managed.

What simulation is expected to be good at (objection discovery, relative
variant ranking, channel differences) vs. weak at (absolute scores, volume
forecasts) — and the blind backtest design we're building to measure it — is
documented in [`docs/validation.md`](docs/validation.md). If you run the
methodology against your own historical launches, we want to hear the results:
positive or negative.

## Data handling and limitations

- **AI Act Art. 50** — simulation reports carry an AI-generation disclaimer.
  Deterministic mock output is labeled as an example; tasting does not use AI.
- **GDPR** — LLM-backed simulation sends product input to the configured provider.
  The tasting workflow is local; use participant codes, not names or contact data.
- **Fair competition** — personas are fictional people at **archetype**
  employers ("a leading hard-discount chain"), never real companies or
  real employees.
- **Product liability** — results are labeled simulation, never prediction.

## Contributing

The most valuable contributions, in order: **validation results from real
launches** (see [docs/validation.md](docs/validation.md)), calibration
question sets with citable reference statistics, personas and industry packs
with real domain depth. Start with [CONTRIBUTING.md](CONTRIBUTING.md) or open
a [Discussion](https://github.com/rockywuest/market-swarm/discussions).
If this project is useful to you, a ⭐ helps others find it.

## Inspired by

- [MiroFish](https://github.com/666ghj/MiroFish) — LLM social simulation at scale
- [CAMEL-AI OASIS](https://github.com/camel-ai/oasis) — multi-agent social simulation
- Hands-on category management experience in European FMCG

## License

MIT © 2026 [Rocky Wüst](https://github.com/rockywuest)

Commercial support, private industry packs and validation projects:
**FRECH & WUEST GmbH** · [frechundwuest.de](https://frechundwuest.de)
