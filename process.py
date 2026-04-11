import json
import os
import pandas as pd

data = []

folder = "safety-nonsafety"

for file in os.listdir(folder):
    if file.endswith(".json"):
        filepath = os.path.join(folder, file)

        with open(filepath, "r") as f:
            content = json.load(f)

        meeting_title = content.get("meeting_title", "")
        start_time = content.get("start_time", "")
        extraction = content.get("extraction", {})

        for uc in extraction.get("safety_use_cases", []):
            evidence_quotes = []
            for ev in uc.get("evidence", []):
                evidence_quotes.append(ev.get("quote", ""))

            data.append({
                "file_name": file,
                "meeting_title": meeting_title,
                "start_time": start_time,
                "type": "safety",
                "label": uc.get("label", ""),
                "description": uc.get("description", ""),
                "evidence": " | ".join(evidence_quotes)
            })

        for uc in extraction.get("nonsafety_use_cases", []):
            evidence_quotes = []
            for ev in uc.get("evidence", []):
                evidence_quotes.append(ev.get("quote", ""))

            data.append({
                "file_name": file,
                "meeting_title": meeting_title,
                "start_time": start_time,
                "type": "non_safety",
                "label": uc.get("label", ""),
                "description": uc.get("description", ""),
                "evidence": " | ".join(evidence_quotes)
            })

df = pd.DataFrame(data)
df.to_csv("cleaned_use_cases.csv", index=False)

print("Done! Created cleaned_use_cases.csv")