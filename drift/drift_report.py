import csv
import html
import math
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
REFERENCE = BASE / "data" / "churn_v1.csv"
CURRENT = BASE / "data" / "churn_v2.csv"
OUTPUT = BASE / "reports" / "drift_report.html"

NUMERIC = ["tenure_months", "monthly_charges", "support_calls"]
CATEGORICAL = ["contract", "internet_service"]
TARGET = "churn"


def load_csv(path):
    with path.open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))

    # Normalize the renamed feature in the newer dataset.
    for row in rows:
        if "monthly_charges" not in row and "monthly_fee" in row:
            row["monthly_charges"] = row["monthly_fee"]

    return rows


def psi(reference, current):
    """Calculate PSI using reference quantile bins."""
    sorted_ref = sorted(reference)

    if not sorted_ref:
        return 0.0

    edges = []
    for i in range(1, 10):
        index = int(i * len(sorted_ref) / 10)
        if index < len(sorted_ref):
            edges.append(sorted_ref[index])

    edges = sorted(set(edges))

    def bucket(value):
        for i, edge in enumerate(edges):
            if value <= edge:
                return i
        return len(edges)

    ref_counts = Counter(bucket(x) for x in reference)
    cur_counts = Counter(bucket(x) for x in current)
    total_ref = len(reference)
    total_cur = len(current)
    result = 0.0

    for i in range(len(edges) + 1):
        p = max(ref_counts[i] / total_ref, 0.0001)
        q = max(cur_counts[i] / total_cur, 0.0001)
        result += (q - p) * math.log(q / p)

    return result


def categorical_psi(reference, current):
    ref_counts = Counter(reference)
    cur_counts = Counter(current)
    categories = set(ref_counts) | set(cur_counts)
    result = 0.0

    for category in categories:
        p = max(ref_counts[category] / len(reference), 0.0001)
        q = max(cur_counts[category] / len(current), 0.0001)
        result += (q - p) * math.log(q / p)

    return result


def status(value):
    if value < 0.10:
        return "Low"
    if value < 0.20:
        return "Moderate"
    return "High"


reference = load_csv(REFERENCE)
current = load_csv(CURRENT)

if not reference or not current:
    raise ValueError("One of the datasets is empty.")

results = []

for feature in NUMERIC:
    ref_values = [float(row[feature]) for row in reference]
    cur_values = [float(row[feature]) for row in current]

    score = psi(ref_values, cur_values)
    results.append((feature, "Numerical", score, status(score)))

for feature in CATEGORICAL:
    ref_values = [row[feature] for row in reference]
    cur_values = [row[feature] for row in current]

    score = categorical_psi(ref_values, cur_values)
    results.append((feature, "Categorical", score, status(score)))

ref_churn = sum(int(row[TARGET]) for row in reference) / len(reference)
cur_churn = sum(int(row[TARGET]) for row in current) / len(current)

target_change = cur_churn - ref_churn

rows_html = ""
for feature, kind, score, level in results:
    rows_html += (
        "<tr>"
        f"<td>{html.escape(feature)}</td>"
        f"<td>{kind}</td>"
        f"<td>{score:.4f}</td>"
        f"<td>{level}</td>"
        "</tr>"
    )

high_count = sum(1 for item in results if item[3] == "High")
moderate_count = sum(1 for item in results if item[3] == "Moderate")

report = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Churn Data Drift Report</title>
<style>
body {{ font-family: Arial, sans-serif; margin: 40px; color: #222; }}
table {{ border-collapse: collapse; width: 100%; margin-top: 20px; }}
th, td {{ border: 1px solid #ccc; padding: 10px; text-align: left; }}
th {{ background: #eee; }}
</style>
</head>
<body>
<h1>Churn Data Drift Report</h1>
<p>Reference dataset: data/churn_v1.csv ({len(reference)} rows)</p>
<p>Current dataset: data/churn_v2.csv ({len(current)} rows)</p>

<h2>Feature Drift Results</h2>
<p>PSI interpretation: below 0.10 = Low,
0.10–0.20 = Moderate, above or equal to 0.20 = High.</p>

<table>
<tr><th>Feature</th><th>Type</th><th>PSI</th><th>Drift Level</th></tr>
{rows_html}
</table>

<h2>Target Distribution</h2>
<p>Reference churn rate: {ref_churn:.2%}</p>
<p>Current churn rate: {cur_churn:.2%}</p>
<p>Change: {target_change:+.2%} percentage points</p>

<h2>Summary</h2>
<p>High-drift features: {high_count}</p>
<p>Moderate-drift features: {moderate_count}</p>
<p>Low-drift features: {len(results) - high_count - moderate_count}</p>

<p><strong>Note:</strong> PSI measures distribution changes.
It does not prove model performance degradation.
The target distribution is monitored separately.</p>
</body>
</html>
"""

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
OUTPUT.write_text(report, encoding="utf-8")

print("===== DRIFT REPORT GENERATED =====")
print("Reference rows:", len(reference))
print("Current rows:", len(current))
print("\nFeature results:")

for feature, kind, score, level in results:
    print(f"{feature:20} {kind:12} PSI={score:.4f}  {level}")

print("\nReference churn rate:", f"{ref_churn:.2%}")
print("Current churn rate:", f"{cur_churn:.2%}")
print("\nHTML report:", OUTPUT)
