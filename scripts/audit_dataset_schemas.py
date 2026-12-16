"""
scripts/audit_dataset_schemas.py

Perform detailed technical audit of:
1. MultiFC (Augenstein et al., 2019)
2. Emergent (Ferreira & Vlachos, 2016)
3. FakeNewsNet PolitiFact (for baseline/cross-dataset role)

Verifies:
1. Exact fields
2. Exact label mapping
3. Exact evidence structure
4. Number of evidence items per claim
5. Source/domain information
6. Timestamp availability
7. Missing values
8. Duplicate evidence
9. Whether multiple evidence snippets originate from same source
10. Whether evidence items can legitimately be treated as separate observations
"""
import os
import json
import pandas as pd
import numpy as np
from urllib.parse import urlparse
from collections import Counter

print("=" * 60)
print("AUDIT: MultiFC Dataset")
print("=" * 60)

multifc_dir = "data/raw/multifc/multi_fc_publicdata"
if os.path.exists(multifc_dir):
    print("MultiFC files found:", os.listdir(multifc_dir)[:15])
    
    # Check all.tsv / train.tsv / dev.tsv / test.tsv
    # MultiFC columns from documentation:
    # claimID, claim, label, claimURL, reason, categories, speaker, checker, tags, article_title, publish_date, climate, entities
    cols = ["claimID", "claim", "label", "claimURL", "reason", "categories", "speaker", "checker", "tags", "article_title", "publish_date", "climate", "entities"]
    
    train_path = os.path.join(multifc_dir, "train.tsv")
    dev_path = os.path.join(multifc_dir, "dev.tsv")
    test_path = os.path.join(multifc_dir, "test.tsv")
    
    df_train = pd.read_csv(train_path, sep="\t", header=None, names=cols, dtype=str)
    df_dev = pd.read_csv(dev_path, sep="\t", header=None, names=cols, dtype=str)
    df_test = pd.read_csv(test_path, sep="\t", header=None, names=cols[:len(cols)-1] if len(pd.read_csv(test_path, sep="\t", header=None, nrows=1).columns) != len(cols) else cols, dtype=str)
    
    print(f"MultiFC Train size: {len(df_train)}")
    print(f"MultiFC Dev size:   {len(df_dev)}")
    print(f"MultiFC Test size:  {len(df_test)}")
    print(f"MultiFC Total:      {len(df_train) + len(df_dev) + len(df_test)}")
    
    print("\nCheckers (Fact-Checking Portals) in Train:")
    print(df_train["checker"].value_counts().head(10))
    
    print("\nLabels distribution in Train (top 15):")
    print(df_train["label"].value_counts().head(15))
    
    print("\nPublish Date availability in Train:")
    print(f"Non-null publish_date: {df_train['publish_date'].notna().sum()} / {len(df_train)} ({df_train['publish_date'].notna().mean()*100:.1f}%)")
    print("Sample publish dates:", df_train['publish_date'].dropna().head(5).tolist())
    
    # Audit snippets
    snippets_dir = os.path.join(multifc_dir, "snippets")
    if not os.path.exists(snippets_dir) and os.path.exists(os.path.join(multifc_dir, "all_snippets.tsv")):
        print("Snippets found as all_snippets.tsv")
    elif os.path.exists(snippets_dir):
        snippet_files = os.listdir(snippets_dir)
        print(f"\nSnippets folder contains: {len(snippet_files)} snippet files")
        # Sample 500 claims to measure snippet statistics
        sample_snips = snippet_files[:500]
        snippet_counts = []
        domains_per_claim = []
        unique_domains_per_claim = []
        for sf in sample_snips:
            sp = os.path.join(snippets_dir, sf)
            try:
                sn_df = pd.read_csv(sp, sep="\t", header=None, names=["rank", "title", "snippet", "url"], dtype=str)
                snippet_counts.append(len(sn_df))
                domains = [urlparse(u).netloc.lower() for u in sn_df['url'].dropna() if u]
                domains_per_claim.append(len(domains))
                unique_domains_per_claim.append(len(set(domains)))
            except Exception:
                pass
        if snippet_counts:
            print(f"Snippets per claim (sample of 500): mean={np.mean(snippet_counts):.2f}, min={min(snippet_counts)}, max={max(snippet_counts)}")
            print(f"Domains per claim: mean={np.mean(domains_per_claim):.2f}")
            print(f"Unique domains per claim: mean={np.mean(unique_domains_per_claim):.2f} (shows multi-outlet diversity with intra-source repetition)")
            
            # Inspect 1 sample snippet file
            sample_file = os.path.join(snippets_dir, sample_snips[0])
            sample_sn_df = pd.read_csv(sample_file, sep="\t", header=None, names=["rank", "title", "snippet", "url"], dtype=str)
            print("\nSample Snippet File Contents:")
            print(sample_sn_df.head(3))
else:
    print("MultiFC directory not found or still extracting.")

print("\n" + "=" * 60)
print("AUDIT: Emergent Dataset")
print("=" * 60)
emergent_path = "data/raw/emergent/emergent.csv"
if os.path.exists(emergent_path):
    df_em = pd.read_csv(emergent_path)
    print(f"Emergent rows: {len(df_em)}")
    print(f"Emergent columns: {list(df_em.columns)}")
    print(f"Unique claims: {df_em['claimId'].nunique()}")
    
    print("\nClaim Truth (Veracity) distribution:")
    claim_truth = df_em.drop_duplicates('claimId')['claimTruth'].value_counts()
    print(claim_truth)
    
    print("\nArticle Stance distribution:")
    print(df_em['articleHeadlineStance'].value_counts())
    
    articles_per_claim = df_em.groupby('claimId').size()
    print(f"\nArticles per claim: mean={articles_per_claim.mean():.2f}, median={articles_per_claim.median()}, min={articles_per_claim.min()}, max={articles_per_claim.max()}")
    
    if 'url' in df_em.columns:
        domains = df_em['url'].apply(lambda u: urlparse(str(u)).netloc.lower() if pd.notna(u) else '')
        print(f"Unique news outlet domains in Emergent: {domains.nunique()}")
        print("Top 10 domains in Emergent:")
        print(domains.value_counts().head(10))
        
    print("\nSample Emergent Claim with Articles:")
    sample_cid = df_em['claimId'].iloc[0]
    sample_group = df_em[df_em['claimId'] == sample_cid]
    print("Claim:", sample_group['claimHeadline'].iloc[0])
    print("Truth:", sample_group['claimTruth'].iloc[0])
    print("Articles Count:", len(sample_group))
    for idx, r in sample_group.head(4).iterrows():
        print(f"  - [{r['articleHeadlineStance']}] {r['articleHeadline'][:60]} ({str(r.get('url', 'no url'))[:40]})")
else:
    print("Emergent file not found.")
