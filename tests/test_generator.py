import unittest

from generator import DOMAINS, DIFFICULTIES, generate_questions


class TestGenerator(unittest.TestCase):
    def test_generate_default_50(self):
        qs = generate_questions(count=50, seed="t1", start_id=1)
        self.assertEqual(len(qs), 50)
        self.assertEqual(qs[0]["id"], 1)
        self.assertEqual(qs[-1]["id"], 50)

        for q in qs:
            self.assertIn(q["category"], DOMAINS)
            self.assertIn(q["difficulty"], DIFFICULTIES)
            self.assertIn(q["correct_answer"], ["A", "B", "C", "D"])
            self.assertEqual(set(q["options"].keys()), {"A", "B", "C", "D"})
            self.assertTrue(all(isinstance(q["options"][k], str) for k in ["A", "B", "C", "D"]))
            self.assertTrue(isinstance(q["question"], str) and len(q["question"]) > 0)

    def test_filters_domain_and_difficulty(self):
        qs = generate_questions(
            count=40,
            seed="t2",
            start_id=10,
            domains=["IP Connectivity"],
            difficulties=["hard"],
            order="random",
        )
        self.assertEqual(len(qs), 40)
        self.assertEqual(qs[0]["id"], 10)
        self.assertEqual(qs[-1]["id"], 49)
        self.assertTrue(all(q["category"] == "IP Connectivity" for q in qs))
        self.assertTrue(all(q["difficulty"] == "hard" for q in qs))

    def test_sorted_order_is_easy_to_hard(self):
        qs = generate_questions(count=120, seed="t3", order="sorted")
        rank = {"easy": 0, "medium": 1, "hard": 2}
        diffs = [rank[q["difficulty"]] for q in qs]
        self.assertEqual(diffs, sorted(diffs))

    def test_generate_max_2000_unique(self):
        qs = generate_questions(count=2000, seed="tmax", order="random")
        self.assertEqual(len(qs), 2000)
        self.assertEqual(len({q["id"] for q in qs}), 2000)
        sigs = {(q["category"], q["difficulty"], q["question"], tuple(q["options"][k] for k in ["A", "B", "C", "D"])) for q in qs}
        self.assertEqual(len(sigs), 2000)

    def test_invalid_filters_raise(self):
        with self.assertRaises(ValueError):
            generate_questions(count=10, domains=["NOT A DOMAIN"])
        with self.assertRaises(ValueError):
            generate_questions(count=10, difficulties=["impossible"])
        with self.assertRaises(ValueError):
            generate_questions(count=10, order="nope")

    def test_count_limits(self):
        with self.assertRaises(ValueError):
            generate_questions(count=0)
        with self.assertRaises(ValueError):
            generate_questions(count=2001)
