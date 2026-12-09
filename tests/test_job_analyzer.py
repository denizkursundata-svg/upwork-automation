import unittest

from job_analyzer import _validate_analysis, review_fallback


class JobAnalyzerTests(unittest.TestCase):
    def test_valid_analysis_is_normalized(self):
        result = _validate_analysis(
            {
                "score": 7,
                "verdict": "GO",
                "primary_skill": "Python",
                "pros": ["Scope clear"],
                "risks": [],
                "automation_edge": "Pandas",
                "action_plan": ["Review brief"],
            }
        )
        self.assertEqual(result["score"], 7)
        self.assertEqual(result["verdict"], "GO")

    def test_out_of_range_score_is_rejected(self):
        with self.assertRaises(ValueError):
            _validate_analysis({"score": 11, "verdict": "GO"})

    def test_fallback_never_approves_job(self):
        result = review_fallback()
        self.assertEqual(result["score"], 0)
        self.assertEqual(result["verdict"], "REVIEW")


if __name__ == "__main__":
    unittest.main()
