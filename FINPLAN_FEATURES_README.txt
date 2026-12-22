FINPLAN FEATURE UPDATE

New features included:
1. Financial Health Dashboard in templates/result.html
   - Income, expenses, remaining balance, savings rate, DTI and emergency fund.
   - Visual allocation bars for needs, wants, debt and savings.
2. Explanation Facility in templates/result.html
   - Initial facts, inferred facts, fired production rules and explanations.
   - Backward-chaining trace for savings-goal assessments.
3. What-if Simulator
   - New /simulate route in app.py and templates/simulator.html.
   - Tests additional monthly needs, wants, debt repayment or savings.
   - Re-runs calculations and inference engine and compares baseline with scenario.

INSTALLATION
- Replace your existing app.py with this package's app.py.
- Keep calculations.py, knowledge_base.py and inference_engine.py in the FINPLAN root folder.
- Add result.html and simulator.html to your existing templates folder.
- Your existing base.html must define a content block named 'content'.
- The existing index.html, financial_info.html, concern.html and summary.html are not replaced.
- Existing CSS can remain, but the new templates use the class names in FINPLAN_FEATURES_README.txt; add the CSS below if your page currently looks unstyled.

CSS TO ADD TO static/css/style.css:

.page-heading{margin:2rem 0}.eyebrow{font-size:.72rem;letter-spacing:.14em;font-weight:700;color:#688575}.recommendation-card,.panel,.metric-card{background:#fff;border:1px solid #e6eae5;border-radius:18px;padding:1.25rem;margin-bottom:1rem}.recommendation-card{background:#eef4ee}.metric-grid,.comparison-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:1rem}.metric-card span,.metric-card small,.compare-values small{display:block;color:#69756e;font-size:.85rem}.metric-card strong{display:block;font-size:1.45rem;margin:.45rem 0}.positive{color:#28734c}.negative{color:#b54747}.section-block{margin:2.5rem 0}.section-heading,.action-row{display:flex;align-items:center;justify-content:space-between;gap:1rem;flex-wrap:wrap}.analysis-grid,.reasoning-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:1rem}.bar-row{display:grid;grid-template-columns:75px 1fr 55px;gap:.6rem;align-items:center;margin:.9rem 0;font-size:.85rem}.bar-track{height:10px;background:#edf0ec;border-radius:20px;overflow:hidden}.bar-track i{display:block;height:100%;background:#86a891;border-radius:20px}.fact-list{display:grid;gap:.55rem;max-height:330px;overflow:auto}.fact-list div{display:flex;gap:.7rem;align-items:flex-start;font-size:.9rem}.fact-list code,.rule-item code{background:#edf2ed;padding:.2rem .45rem;border-radius:6px;color:#42634d}.rule-item{padding:.85rem 0;border-top:1px solid #edf0ec}.rule-item strong{margin-left:.5rem}.rule-item p,.muted,.disclaimer{color:#68736c;font-size:.9rem}.compare-values{display:flex;gap:1rem;flex-wrap:wrap}.compare-values strong{font-size:1rem}.form-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:1rem;margin:1rem 0}.form-grid label{display:grid;gap:.4rem;font-size:.9rem}.form-grid input{padding:.75rem;border:1px solid #d8dfd8;border-radius:10px}.status-pill{background:#edf3ed;padding:.4rem .8rem;border-radius:20px;font-size:.8rem}.button{display:inline-block;padding:.8rem 1.1rem;border-radius:10px;text-decoration:none;border:0;cursor:pointer;font:inherit}.button-primary{background:#355e49;color:#fff}.button-secondary{background:#edf2ed;color:#355e49}.text-link{color:#355e49}.disclaimer{margin:2rem 0}@media(max-width:600px){.metric-grid,.comparison-grid{grid-template-columns:1fr}.bar-row{grid-template-columns:60px 1fr 48px}}

IMPORTANT IMPLEMENTATION NOTES
- This implementation uses the existing simplified facts/rules subset. It does not claim all 120 report rules are implemented.
- The what-if simulator models additional monthly amounts, not one-time purchase prices.
- Session data is used for the current assessment only; no database or transaction history is introduced.
- Validate rule conflicts and financial thresholds with the project report/lecturer before describing outputs as authoritative financial advice.
