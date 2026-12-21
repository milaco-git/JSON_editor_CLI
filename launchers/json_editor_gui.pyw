"""Installed GUI entry point; launch with the selected pythonw.exe."""
import os
import sys
from pathlib import Path

os.environ['JSON_EDITOR_MODE'] = 'installed'
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from json_cli import main

if __name__ == '__main__':
	raise SystemExit(main())
