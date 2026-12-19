"""Where things live. Set SVM_WORK to put the downloaded scans and intermediate files somewhere else."""
import os
from pathlib import Path

REPO = str(Path(__file__).resolve().parents[1])
ANALYSIS = REPO + '/analysis'
WORK = os.environ.get('SVM_WORK', REPO + '/work')
