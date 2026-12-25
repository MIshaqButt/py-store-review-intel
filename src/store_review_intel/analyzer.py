from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json
import re
from typing import Iterable

POSITIVE_WORDS = {
    "amazing",
    "awesome",
    "clean",
    "easy",
    "excellent",
    "fast",
    "great",
    "helpful",
    "love",
    "loved",
    "perfect",
    "reliable",
    "smooth",
    "super",
    "useful",
}

NEGATIVE_WORDS = {
    "bad",
    "broken",
    "bug",
    "buggy",
    "crash",
    "crashes",
    "crashing",
    "error",
    "freeze",
    "freezes",
    "freezing",
    "hate",
    "lag",
    "laggy",
    "slow",
    "stuck",
    "terrible",
    "uninstall",
    "worst",
}

ISSUE_CLUSTERS: dict[str, set[str]] = {
    "crashes_stability": {
        "crash",
        "crashes",
        "crashing",
        "freeze",
        "freezes",
        "freezing",
        "stuck",
        "close",
        "closes",
        "reboot",
    },
    "performance_speed": {
        "slow",
        "lag",
        "laggy",
        "loading",
        "battery",
        "drain",
        "heavy",
        "latency",
    },
    "auth_onboarding": {
        "login",
        "signin",
        "otp",
        "password",
        "biometric",
        "faceid",
        "fingerprint",
        "logout",
    },
    "billing_subscriptions": {
        "charge",
        "charged",
        "billing",
        "refund",
        "subscription",
        "price",
        "expensive",
        "paywall",
        "payment",
    },
    "ui_ux": {
        "design",
        "ui",
        "ux",
        "button",
        "layout",
        "dark",
        "rtl",
        "confusing",
        "clean",
    },
}

TOKEN_RE = re.compile(r"[a-z0-9]+")


@dataclass(frozen=True)
class Review:
    id: str
    store: str  # "play_store" | "app_store"
    rating: int  # 1..5
    text: str
    version: str = "unknown"
    author: str = "anonymous"


@dataclass(frozen=True)
class ClusterSummary:
    name: str
    count: int
    negative_count: int
    avg_rating: float
    sample_quotes: list[str]


@dataclass(frozen=True)
class AnalysisReport:
    app_name: str
    generated_at: str
    total_reviews: int
    average_rating: float
    health_score: int
    sentiment_breakdown: dict[str, int]
    store_breakdown: dict[str, int]
    clusters: list[ClusterSummary]


def tokenize(text: str) -> list[str]:
    return TOKEN_RE.findall(text.lower())


def score_sentiment(review: Review) -> tuple[str, float]:
    """Blend star rating with lightweight lexicon polarity into (-1.0..+1.0)."""
    tokens = set(tokenize(review.text))
    pos_hits = len(tokens & POSITIVE_WORDS)
    neg_hits = len(tokens & NEGATIVE_WORDS)
    text_score = (pos_hits - neg_hits) / max(1, pos_hits + neg_hits)
    star_score = (max(1, min(5, review.rating)) - 3) / 2.0
    blended = 0.65 * star_score + 0.35 * text_score

    if blended >= 0.2:
        return "positive", round(blended, 3)
    if blended <= -0.2:
        return "negative", round(blended, 3)
    return "neutral", round(blended, 3)


def analyze_reviews(
    reviews: Iterable[Review],
    app_name: str = "Mobile App",
) -> AnalysisReport:
    items = list(reviews)
    if not items:
        return AnalysisReport(
            app_name=app_name,
            generated_at=datetime.now(timezone.utc).isoformat(),
            total_reviews=0,
            average_rating=0.0,
            health_score=0,
            sentiment_breakdown={"positive": 0, "neutral": 0, "negative": 0},
            store_breakdown={},
            clusters=[],
        )

    sentiments = {"positive": 0, "neutral": 0, "negative": 0}
    stores: dict[str, int] = {}
    cluster_buckets: dict[str, list[tuple[Review, str]]] = {
        name: [] for name in ISSUE_CLUSTERS
    }

    total_rating = 0
    for review in items:
        clamped_rating = max(1, min(5, review.rating))
        total_rating += clamped_rating
        label, _ = score_sentiment(review)
        sentiments[label] += 1
        stores[review.store] = stores.get(review.store, 0) + 1

        tokens = set(tokenize(review.text))
        for cluster_name, keywords in ISSUE_CLUSTERS.items():
            if tokens & keywords:
                cluster_buckets[cluster_name].append((review, label))

    avg_rating = round(total_rating / len(items), 2)
    crash_penalty = min(20, len(cluster_buckets["crashes_stability"]) * 4)
    neg_ratio = sentiments["negative"] / len(items)
    health_score = max(
        0,
        min(
            100,
            round((avg_rating / 5.0) * 100 - neg_ratio * 15 - crash_penalty * 0.5),
        ),
    )

    clusters: list[ClusterSummary] = []
    for name, entries in cluster_buckets.items():
        if not entries:
            continue
        neg_count = sum(1 for _, lbl in entries if lbl == "negative")
        c_avg = round(sum(r.rating for r, _ in entries) / len(entries), 2)
        samples = [r.text.strip() for r, _ in entries[:2]]
        clusters.append(
            ClusterSummary(
                name=name,
                count=len(entries),
                negative_count=neg_count,
                avg_rating=c_avg,
                sample_quotes=samples,
            )
        )

    clusters.sort(key=lambda c: (c.negative_count, c.count), reverse=True)

    return AnalysisReport(
        app_name=app_name,
        generated_at=datetime.now(timezone.utc).isoformat(),
        total_reviews=len(items),
        average_rating=avg_rating,
        health_score=health_score,
        sentiment_breakdown=sentiments,
        store_breakdown=stores,
        clusters=clusters,
    )


def render_markdown_report(report: AnalysisReport) -> str:
    lines = [
        f"# Store Review Intelligence Report — {report.app_name}",
        "",
        f"- **Generated:** `{report.generated_at}`",
        f"- **Total Reviews:** **{report.total_reviews}**",
        f"- **Average Rating:** **{report.average_rating} / 5.0**",
        f"- **Product Health Score:** **{report.health_score} / 100**",
        "",
        "## Sentiment Breakdown",
        "",
        "| Sentiment | Count |",
        "| :--- | ---: |",
        f"| Positive | {report.sentiment_breakdown.get('positive', 0)} |",
        f"| Neutral | {report.sentiment_breakdown.get('neutral', 0)} |",
        f"| Negative | {report.sentiment_breakdown.get('negative', 0)} |",
        "",
        "## Store Distribution",
        "",
    ]

    for store, count in sorted(report.store_breakdown.items()):
        lines.append(f"- **{store}:** {count} reviews")

    lines.extend(["", "## Issue & Feedback Clusters", ""])
    if not report.clusters:
        lines.append("_No recurring issue clusters detected._")
    else:
        lines.append("| Cluster | Mentions | Negative | Avg Rating |")
        lines.append("| :--- | ---: | ---: | ---: |")
        for cluster in report.clusters:
            lines.append(
                f"| `{cluster.name}` | {cluster.count} | {cluster.negative_count} | {cluster.avg_rating} |"
            )
        lines.append("")
        lines.append("### Top Sample Quotes")
        for cluster in report.clusters[:3]:
            for quote in cluster.sample_quotes[:1]:
                lines.append(f"- **`{cluster.name}`:** \"{quote}\"")

    return "\n".join(lines).strip() + "\n"


def report_to_json(report: AnalysisReport) -> str:
    return json.dumps(asdict(report), indent=2) + "\n"
