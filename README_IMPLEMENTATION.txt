FINPLAN EXPERT SYSTEM - UPDATED IMPLEMENTATION

WHAT WAS UPDATED
- knowledge_base.py now contains all 120 report rules (R1-R120), with unique IDs.
- Original antecedents and conclusions are retained, including overlapping rules.
- RULE_VALIDATION_NOTES documents source-level conflicts/overlaps instead of silently
  deleting or rewriting the rules.
- inference_engine.py records every satisfied rule once, even if another rule has
  already inferred the same conclusion. This gives a more complete explanation trace.
- result.html displays the number of rules in the knowledge base, fired rules, and
  known validation notes.
- simulator.html reuses the same full knowledge base for every what-if evaluation.

PROJECT STRUCTURE
- app.py: Flask routes and integration of input, calculations and inference.
- calculations.py: monthly financial calculations.
- knowledge_base.py: F1-F57 labels and production rules R1-R120.
- inference_engine.py: forward chaining and backward chaining for savings goals.
- templates/: FINPLAN pages (landing, input, concern, result, simulator, summary).
- static/: existing CSS, JavaScript and image assets.

INSTALL / RUN (Mac or Windows)
1. Open a terminal in the FINPLAN project folder.
2. Optional: create a virtual environment:
      python3 -m venv .venv       (Mac)
      py -m venv .venv            (Windows)
3. Activate it:
      source .venv/bin/activate   (Mac)
      .venv\Scripts\activate     (Windows)
4. Install dependencies:
      python -m pip install -r requirements.txt
5. Run:
      python app.py
6. Open http://127.0.0.1:5000

RULE BEHAVIOUR
All 120 rules are implemented in the knowledge base. Not all 120 are expected to
fire for every user. A rule fires only when all its antecedent facts are present.
The result page shows which rules fired for the current assessment.

SOURCE VALIDATION NOTES
- R16 and R17 have identical antecedents but different conclusions in the report;
  both are preserved and both can fire. This can infer both F36 and F37.
- R41 and R42 also share antecedents but infer different advice facts; both remain.
- R2-R5 overlap in existing-debt detection; all are retained.
- R15 and R106 overlap in their conclusion; both are retained.
Confirm these source-level overlaps with the lecturer before making any academic
claim that the source rule set is contradiction-free.

SYSTEM SCOPE
- One-off assessment; no user login, profile, persistent financial history or tracker.
- Forward chaining handles general financial evaluation.
- Backward chaining checks savings-goal feasibility.
- What-if simulation recalculates the same metrics and runs the same R1-R120 rules;
  simulated values are temporary and are not saved as transactions.
- Fuzzy Logic and machine learning are not part of this implementation.
- Thresholds are simplified educational references, not personalized professional
  financial advice.
