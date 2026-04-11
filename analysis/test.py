import json
import os
import pandas as pd

folder = "safety-nonsafety"
rows = []

for file in os.listdir(folder):
    if not file.endswith(".json"):
        continue

    path = os.path.join(folder, file)

    with open(path) as f:
        obj = json.load(f)

    extraction = obj.get("extraction", {})

    for item in extraction.get("safety_use_cases", []):
        rows.append({
            "type": "safety",
            "label": item.get("label", "")
        })

    for item in extraction.get("nonsafety_use_cases", []):
        rows.append({
            "type": "nonsafety",
            "label": item.get("label", "")
        })

df = pd.DataFrame(rows)

print("\nTop labels:\n")
print(df["label"].value_counts().head(20))

d = {
    "PPE compliance monitoring": "Safety Monitoring",
    "Ergonomics risk detection": "Safety Monitoring",
    "Ergonomics risk monitoring": "Safety Monitoring",
    "No-pedestrian zone enforcement": "Safety Monitoring",
    "PIT-to-PIT proximity monitoring": "Safety Monitoring",

    "Assign incidents and track accountability": "Workflow Management",
    "Track and close the loop on safety corrective actions with the Actions workflow": "Workflow Management",
    "Accountable coaching and training via Actions tied to incident clips": "Workflow Management",

    "Enterprise safety analytics and summary view": "Analytics & Reporting",
    "Cross-site safety analytics and benchmarking": "Analytics & Reporting",
    "Use historical data to support internal review": "Analytics & Reporting",
} #key-val mapping

df["category"]=df["label"].map(d).fillna("Other")

def categorize(label):
    l = label.lower()

    if "ppe" in l or "ergonomics" in l or "hazard" in l or "compliance" in l:
        return "Safety Monitoring"

    elif "assign" in l or "track" in l or "action" in l:
        return "Workflow Management"

    elif "analytics" in l or "report" in l or "benchmark" in l:
        return "Analytics & Reporting"

    elif "monitor" in l or "detection" in l:
        return "Operational Monitoring"

    else:
        return "Other"

df["category"] = df["label"].apply(categorize)
print(df["category"].value_counts())


