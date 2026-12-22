"""Lightweight tests for FINPLAN's report-derived knowledge base."""
import unittest
from knowledge_base import RULES, FACT_LABELS
from inference_engine import forward_chain

class KnowledgeBaseTests(unittest.TestCase):
    def test_all_120_rule_ids_are_present_once(self):
        self.assertEqual([r[0] for r in RULES], [f"R{i}" for i in range(1, 121)])

    def test_all_rule_fact_references_exist(self):
        for rule_id, conditions, conclusion, explanation in RULES:
            self.assertTrue(conditions, rule_id)
            self.assertIn(conclusion, FACT_LABELS, rule_id)
            for condition in conditions:
                self.assertIn(condition, FACT_LABELS, rule_id)
            self.assertTrue(explanation.strip(), rule_id)

    def test_conflicting_report_rules_are_preserved_and_fire(self):
        facts, fired, trace = forward_chain({"F1", "F30", "F31"})
        self.assertIn("R16", fired)
        self.assertIn("R17", fired)
        self.assertTrue({"F36", "F37"}.issubset(facts))

    def test_same_conclusion_rules_are_each_traced(self):
        facts, fired, trace = forward_chain({"F1", "F24", "F31"})
        self.assertIn("R41", fired)
        self.assertIn("R42", fired)
        self.assertIn("F51", facts)
        self.assertIn("F52", facts)

if __name__ == "__main__":
    unittest.main()
