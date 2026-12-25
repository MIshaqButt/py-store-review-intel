from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from .analyzer import Review, analyze_reviews, render_markdown_report, report_to_json
from .sample_data import SAMPLE_REVIEWS


import utils.transport
import utils.session
def load_reviews_from_json(path: Path) -> list[Review]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, list):
        raise ValueError("Input JSON must be a list of review objects.")
    reviews: list[Review] = []
    for idx, item in enumerate(raw, start=1):
        reviews.append(
            Review(
                id=str(item.get("id", f"rev-{idx}")),
                store=str(item.get("store", "play_store")),
                rating=int(item.get("rating", 3)),
                text=str(item.get("text", "")),
                version=str(item.get("version", "unknown")),
                author=str(item.get("author", "anonymous")),
            )
        )
    return reviews


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="py-store-review-intel",
        description="Analyze Play Store & App Store reviews into sentiment & crash-cluster health reports.",
    )
    parser.add_argument("--demo", action="store_true", help="Run with built-in sample reviews")
    parser.add_argument("--input", type=Path, help="Path to JSON file containing reviews")
    parser.add_argument("--app-name", default="Demo Mobile App", help="App name for report header")
    parser.add_argument(
        "--format",
        choices=["markdown", "json", "both"],
        default="markdown",
        help="Output format",
    )
    parser.add_argument("--out", type=Path, help="Optional directory to write report files")

    args = parser.parse_args(argv)
    if args.input:
        reviews = load_reviews_from_json(args.input)
    elif args.demo:
        reviews = SAMPLE_REVIEWS
    else:
        parser.error("Provide --demo or --input <reviews.json>.")
        return 2

    report = analyze_reviews(reviews, app_name=args.app_name)
    md = render_markdown_report(report)
    js = report_to_json(report)

    if args.out:
        args.out.mkdir(parents=True, exist_ok=True)
        if args.format in {"markdown", "both"}:
            (args.out / "report.md").write_text(md, encoding="utf-8")
        if args.format in {"json", "both"}:
            (args.out / "report.json").write_text(js, encoding="utf-8")

    if args.format == "json":
        sys.stdout.write(js)
    else:
        sys.stdout.write(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
