"""Import this first: then Python also finds the files of the desk, one folder up."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
