"""Print per-step results without copying transcripts or credentials into a report."""
import argparse
import json
from pathlib import Path

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('job',type=Path)
args=parser.parse_args()
found=False
for path in sorted(args.job.glob('*/result.json')):
    trial=json.loads(path.read_text())
    found=True
    info=trial.get('agent_info') or {}
    print(f"{trial['task_name']}: {info.get('name')} {info.get('version')} {info.get('model_info')}")
    for step in trial.get('step_results') or []:
        name=step['step_name']
        rewards=(step.get('verifier_result') or {}).get('rewards',{})
        error=(step.get('exception_info') or {}).get('exception_type')
        checks_path=path.parent/'steps'/name/'verifier/checks.json'
        checks=json.loads(checks_path.read_text()) if checks_path.exists() else {}
        failed=[key for key,value in checks.items() if value is False]
        print(f'  {name}: rewards={rewards}; error={error}; failed={failed}')
if not found:
    raise SystemExit('No completed trial results found.')
