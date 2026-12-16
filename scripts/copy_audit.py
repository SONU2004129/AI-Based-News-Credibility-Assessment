import shutil
from pathlib import Path

shutil.copy('FINAL_AUDIT.md', 'FINAL_NTCC/FINAL_AUDIT.md')
shutil.copy('FINAL_AUDIT.md', 'paper/FINAL_AUDIT.md')
print('Copied FINAL_AUDIT.md to FINAL_NTCC and paper.')
