# py-store-review-intel

[![CI](https://github.com/MIshaqButt/py-store-review-intel/actions/workflows/ci.yml/badge.svg)](https://github.com/MIshaqButt/py-store-review-intel/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-0EA5E9.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-3776AB.svg)](https://www.python.org/)
[![Dependencies: Zero](https://img.shields.io/badge/Dependencies-0-10B981.svg)](pyproject.toml)

Zero-dependency **Python 3.10+ NLP CLI & library** that transforms Google Play & Apple App Store reviews into **sentiment scores**, **crash & issue clusters**, a **0–100 Product Health Score**, and weekly **Markdown / JSON** product reports.

> **Day 12/14** of the [Multi-Language Open-Source Shipping Sprint](https://mishaqbutt-portfolio.vercel.app) by [@MIshaqButt](https://github.com/MIshaqButt).

---

## Architecture

```mermaid
flowchart LR
    R["Play Store & App Store<br/>Reviews JSON / --demo"] --> S["Sentiment Scorer<br/>(Star Rating + Lexicon Blend)"]
    R --> C["Issue Clusterer<br/>(Crashes, Perf, Auth, Billing, UI)"]
    S --> H["Product Health Score<br/>(0–100)"]
    C --> H
    H --> MD["Markdown Report<br/>(Weekly Product Brief)"]
    H --> JS["JSON Report<br/>(CI / Slack / BI Pipeline)"]
```

---

## Quick Start (Zero Dependencies)

```bash
git clone https://github.com/MIshaqButt/py-store-review-intel.git
cd py-store-review-intel

# Run built-in demo report immediately
PYTHONPATH=src python3 -m store_review_intel.cli --demo --app-name "My App"

# Export both Markdown & JSON reports from your own reviews file
PYTHONPATH=src python3 -m store_review_intel.cli \
  --input reviews.json \
  --app-name "My App" \
  --format both \
  --out ./reports
```

---

## Run Tests

```bash
python3 -m unittest discover -s tests -v
```

## License

MIT © [Muhammad Ishaq Butt](https://mishaqbutt-portfolio.vercel.app)
