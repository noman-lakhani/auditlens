"""Public demonstration entry point. No uploaded files or connected models."""
from pathlib import Path
import runpy

runpy.run_path(str(Path(__file__).with_name("app.py")),init_globals={"RESTRICTED_DEMO":True})
