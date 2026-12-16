"""
Inspect candidate multi-source fact-checking and news verification datasets.
"""
import urllib.request
import json
import io
import pandas as pd

# 1. LIAR-PLUS test
print("--- Testing LIAR-PLUS ---")
try:
    url = "https://raw.githubusercontent.com/Tariq60/LIAR-PLUS/master/dataset/tsv/train2.tsv"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        content = resp.read().decode("utf-8")
        lines = content.strip().split("\n")
        print(f"LIAR-PLUS: {len(lines)} train rows.")
        cols = lines[0].split("\t")
        print(f"Columns count: {len(cols)}")
        print("Sample statement:", cols[3] if len(cols) > 3 else "N/A")
        print("Sample label:", cols[2] if len(cols) > 2 else "N/A")
        print("Sample justification (evidence):", cols[-1][:120] if cols else "N/A")
except Exception as e:
    print("LIAR-PLUS fetch error:", e)

# 2. Emergent test
print("\n--- Testing Emergent ---")
try:
    url = "https://raw.githubusercontent.com/ferres/emergent/master/data/emergent.csv"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        df_em = pd.read_csv(io.BytesIO(resp.read()))
        print(f"Emergent: {len(df_em)} rows.")
        print("Columns:", list(df_em.columns))
        print("Unique claims:", df_em['claimId'].nunique() if 'claimId' in df_em else "N/A")
        print("Unique articles/headlines:", len(df_em))
        if 'claimId' in df_em:
            articles_per_claim = df_em.groupby('claimId').size()
            print(f"Articles per claim: mean={articles_per_claim.mean():.2f}, min={articles_per_claim.min()}, max={articles_per_claim.max()}")
            print("Sample row:\n", df_em.iloc[0][['claimId', 'claim', 'claimHeadline', 'articleHeadline', 'articleHeadlineStance', 'claimTruthiness']])
except Exception as e:
    print("Emergent fetch error:", e)

# 3. AVeriTeC test
print("\n--- Testing AVeriTeC ---")
try:
    url = "https://raw.githubusercontent.com/MichSchli/AVeriTeC/main/data/train.json"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        print(f"AVeriTeC: {len(data)} train claims.")
        sample = data[0]
        print("Keys:", list(sample.keys()))
        print("Claim:", sample.get("claim"))
        print("Label:", sample.get("label"))
        print("Questions count:", len(sample.get("questions", [])))
        if sample.get("questions"):
            q0 = sample["questions"][0]
            print("Sample QA keys:", list(q0.keys()))
            print("Sample answer:", q0.get("answer"))
            print("Sample evidence sources count:", len(q0.get("answers", [])))
except Exception as e:
    print("AVeriTeC fetch error:", e)
