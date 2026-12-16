import fitz
from pathlib import Path

doc = fitz.open("paper/main.pdf")
total_pages = len(doc)
print(f"Total pages in main.pdf: {total_pages}")

bad_patterns = ['[?]', '??', 'peer-to-peer', 'TODO', 'FIXME', 'lorem', 'VERIFY']
found_issues = {}

for idx in range(total_pages):
    page = doc[idx]
    text = page.get_text() or ""
    for bp in bad_patterns:
        if bp in text:
            if bp not in found_issues:
                found_issues[bp] = []
            found_issues[bp].append(idx + 1)

print("\n=== AUDIT SCAN ACROSS ALL PAGES OF COMPILED PDF ===")
for bp in bad_patterns:
    if bp in found_issues:
        print(f"  [FAIL] Found \"{bp}\" on pages: {found_issues[bp]}")
    else:
        print(f"  [PASS] Zero occurrences of \"{bp}\" across all {total_pages} pages")

print("\n=== REFERENCES & APPENDIX PAGE NUMBERING IN PDF ===")
for idx in range(total_pages):
    page = doc[idx]
    text = page.get_text() or ""
    first_lines = [l.strip() for l in text.splitlines() if l.strip()][:3]
    if any("References" in l or "Bibliography" in l for l in first_lines):
        print(f"References section header found on Page {idx+1}: {first_lines}")
    if any("Appendix" in l for l in first_lines):
        print(f"Appendix section header found on Page {idx+1}: {first_lines}")
