FINPLAN EXPERT SYSTEM - IMPLEMENTATION NOTES

FILES
- app.py: Flask routes and connects the website to the reasoning engine.
- calculations.py: financial formulas.
- knowledge_base.py: fact labels F1-F57 and IF-THEN rules.
- inference_engine.py: generic Forward Chaining and Backward Chaining for savings goals.

INSTALL / RUN
1. Put app.py, calculations.py, knowledge_base.py and inference_engine.py in the same
   FINPLAN root folder.
2. Keep your existing templates/ and static/ folders.
3. Install requirements if needed:
      python -m pip install -r requirements.txt
4. Run:
      python app.py
5. Open:
      http://127.0.0.1:5000

IMPORTANT TEMPLATE UPDATE
The updated app.py sends these extra variables to result.html:
- facts: all facts in working memory after inference
- initial_facts: facts generated directly from user input/calculations
- fired_rules: IDs of production rules that fired
- rule_explanations: explanation and conditions for each fired rule
- goal_result: backward-chaining result for savings-goal questions

To display the reasoning trace, add the optional block below to result.html
where you want the expert-system explanation to appear:

<section class="form-card">
  <h2>How FINPLAN reached this result</h2>
  <h3>Initial facts</h3>
  <ul>
    {% for fact in initial_facts %}
      <li><strong>{{ fact.id }}</strong> — {{ fact.label }}</li>
    {% endfor %}
  </ul>

  <h3>Rules fired</h3>
  {% if rule_explanations %}
    <ol>
      {% for rule in rule_explanations %}
        <li>
          <strong>{{ rule.id }}</strong>:
          {{ rule.explanation }}
          <small>Inferred {{ rule.conclusion }} from {{ rule.conditions|join(", ") }}</small>
        </li>
      {% endfor %}
    </ol>
  {% else %}
    <p>No production rule was triggered by the current facts.</p>
  {% endif %}

  <h3>Final working memory</h3>
  <ul>
    {% for fact in facts %}
      <li><strong>{{ fact.id }}</strong> — {{ fact.label }}</li>
    {% endfor %}
  </ul>

  {% if goal_result %}
    <h3>Backward-chaining goal test</h3>
    <p>{{ goal_result.goal }}. Required monthly saving:
       RM{{ "%.2f"|format(goal_result.required_monthly) }}</p>
    <ul>
      {% for step in goal_result.trace %}
        <li>{{ step }}</li>
      {% endfor %}
    </ul>
  {% endif %}
</section>

NOTES / SCOPE
- This implementation includes the report's F1-F57 fact vocabulary and a normalized
  operational subset of the production rules. The draft report contains duplicate and
  conflicting rules, so it is not safe to execute every printed rule blindly.
- In particular, the report's R16/R17 and some repeated rules have overlapping
  conditions with different conclusions. Review and reconcile the full rule table before
  describing the code as a literal implementation of all R1-R120.
- Forward chaining is used for general financial assessment.
- Backward chaining is used for savings-goal feasibility.
- Fuzzy Logic is not included in this implementation because the report's described
  inference strategy specifies forward and backward chaining.
- Financial thresholds are simplified educational references, not personalized
  professional financial advice.
