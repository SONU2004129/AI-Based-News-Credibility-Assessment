import shutil
import zipfile
from pathlib import Path

final_dir = Path('FINAL_NTCC')
if final_dir.exists():
    shutil.rmtree(final_dir)
final_dir.mkdir(parents=True, exist_ok=True)

paper_dir = Path('paper')

# Copy core files
shutil.copy(paper_dir / 'main.tex', final_dir / 'main.tex')
shutil.copy(paper_dir / 'references.bib', final_dir / 'references.bib')
shutil.copy(paper_dir / 'README.md', final_dir / 'README.md')
shutil.copy(paper_dir / 'main.pdf', final_dir / 'Meghnath_Marndi_NTCC_Final.pdf')

# Copy directories
shutil.copytree(paper_dir / 'chapters', final_dir / 'chapters')
shutil.copytree(paper_dir / 'figures', final_dir / 'figures')

# Create zip for overleaf inside FINAL_NTCC
zip_path = final_dir / 'Meghnath_Marndi_NTCC_Source.zip'
with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
    zf.write(final_dir / 'main.tex', arcname='main.tex')
    zf.write(final_dir / 'references.bib', arcname='references.bib')
    zf.write(final_dir / 'README.md', arcname='README.md')
    for f in (final_dir / 'figures').glob('*'):
        zf.write(f, arcname='figures/' + f.name)
        zf.write(f, arcname=f.name)
    for c in (final_dir / 'chapters').glob('*.tex'):
        zf.write(c, arcname='chapters/' + c.name)

# Also update root paper/NTCC_Project_Report.zip
root_zip = paper_dir / 'NTCC_Project_Report.zip'
with zipfile.ZipFile(root_zip, 'w', zipfile.ZIP_DEFLATED) as zf:
    zf.write(paper_dir / 'main.tex', arcname='main.tex')
    zf.write(paper_dir / 'references.bib', arcname='references.bib')
    zf.write(paper_dir / 'README.md', arcname='README.md')
    for f in (paper_dir / 'figures').glob('*'):
        zf.write(f, arcname='figures/' + f.name)
        zf.write(f, arcname=f.name)
    for c in (paper_dir / 'chapters').glob('*.tex'):
        zf.write(c, arcname='chapters/' + c.name)

print("SUCCESS: FINAL_NTCC prepared.")
print(f"Final PDF: {final_dir / 'Meghnath_Marndi_NTCC_Final.pdf'} ({(final_dir / 'Meghnath_Marndi_NTCC_Final.pdf').stat().st_size / 1024:.1f} KB)")
print(f"Final ZIP: {zip_path} ({zip_path.stat().st_size / 1024:.1f} KB)")
