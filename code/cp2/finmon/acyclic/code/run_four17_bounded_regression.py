"""Run closed-profile diagnostics privately with the frozen bounded variant."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('frozen_four17_runner', HERE / 'run_four17_bisets.py')
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)
WORK = Path('/workspace/library-files/FINMON_CP2_work/four17_bounded')
runner.OUT = WORK / 'regression'
runner.OUT.mkdir(parents=True, exist_ok=True)
runner.BINARY = WORK / 'four17_bisets_bounded'
runner.SOURCES = [HERE / 'four17_bisets_bounded.cpp'] + runner.SOURCES[1:]
runner.main()
