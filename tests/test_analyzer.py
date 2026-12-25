import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from store_review_intel import (  # noqa: E402
    Review,
    analyze_reviews,
    render_markdown_report,
    report_to_json,
)
from store_review_intel.analyzer import score_sentiment  # noqa: E402
from store_review_intel.sample_data import SAMPLE_REVIEWS  # noqa: E402


class TestStoreReviewIntel(unittest.TestCase):
    def test_sentiment_scoring_polarity(self):
        pos = Review(id="1", store="play_store", rating=5, text="Fast, smooth, and awesome!")
        neg = Review(id="2", store="app_store", rating=1, text="Terrible bug, app crashes constantly.")
        self.assertEqual(score_sentiment(pos)[0], "positive")
        self.assertEqual(score_sentiment(neg)[0], "negative")

    def test_analyze_sample_reviews_clusters_and_bounds(self):
        report = analyze_reviews(SAMPLE_REVIEWS, app_name="Test App")
        self.assertEqual(report.total_reviews, 8)
        self.assertGreaterEqual(report.health_score, 0)
        self.assertLessEqual(report.health_score, 100)
        cluster_names = {c.name for c in report.clusters}
        self.assertIn("crashes_stability", cluster_names)
        self.assertIn("billing_subscriptions", cluster_names)
        self.assertIn("auth_onboarding", cluster_names)

    def test_markdown_and_json_exporters(self):
        report = analyze_reviews(SAMPLE_REVIEWS, app_name="My Flutter App")
        md = render_markdown_report(report)
        self.assertIn("# Store Review Intelligence Report — My Flutter App", md)
        self.assertIn("crashes_stability", md)

        parsed = json.loads(report_to_json(report))
        self.assertEqual(parsed["app_name"], "My Flutter App")
        self.assertEqual(parsed["total_reviews"], 8)


if __name__ == "__main__":
    unittest.main()
