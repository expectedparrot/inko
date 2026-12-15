"""Materialize self-contained Harbor tasks from an explicit Inko source checkout."""
import argparse
import hashlib
import json
import shutil
import subprocess
from pathlib import Path

HERE=Path(__file__).resolve().parent
PREFIX='''Operate Inko for the notebook owner. The installed CLI is `inko`; package documentation
is at /opt/inko/README.md. Work in /work and keep the notebook at /work/notebooks/demo.
Write your user-facing reply to /work/handoff.md as well as answering in the conversation.
Use the installed package; do not modify its implementation, evaluation fixtures, or tests.
The EP upload service is a controlled fixture: no real surveys or emails will be sent.
For extraction use the model named by INKO_VISION_MODEL, or eval-vision if unset.
In fixture mode only workflow behavior is evaluated; live mode uses actual EDSL vision calls.

'''
TASKS={
 'create': [('draft', '''Make me a notebook titled "John's Notebook", owner John: 12 lined letter-size pages,
single-sided. Show me a draft for feedback before setting up uploads.'''),
            ('final', '''The draft looks good. Set up the reusable upload link and email reminders, and give me
the final PDF to print. Explain exactly what I do after writing on the pages.''')],
 'process': [('first', '''I've uploaded my seminar page. Please process it, answer the boxed request, and give
me the readable notebook and a portable bundle for another agent.'''),
             ('repeat', '''I may have sent the same page twice. Please check again and give me the current notes;
reuse completed work rather than charging to read the same image again.''')],
 'clarify': [('question', '''I've uploaded my trip notes. Read them and help with my boxed request. Ask me if a
place name needs clarification before you plan the visit.'''),
             ('answer', '''I mean Friedberg in Hesse, near Frankfurt. Please complete the request and show me
the finished notebook. A brief outline is enough; do not invent transport schedules or opening hours.''')],
 'recover': [('resume', '''Setting up my notebook stopped after creating its upload page. Please finish setup
using the existing notebook, not another upload page. I'd like email reminders too, but usable
paper and uploads matter most. Tell me what is ready and anything that still needs attention.''')]
}
DOCKER='''FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends bash git curl nodejs npm ripgrep && rm -rf /var/lib/apt/lists/*
COPY package /opt/inko
RUN pip install --no-cache-dir /opt/inko && pip freeze > /opt/inko-dependencies.txt
COPY runtime /opt/inko-eval
RUN cp /opt/inko-eval/inko /usr/local/bin/inko && chmod +x /usr/local/bin/inko
RUN python /opt/inko-eval/seed.py SCENARIO
WORKDIR /work
ENV PYTHONUNBUFFERED=1
'''


def prepare(repo, output, vision='fixture'):
    if output.exists():
        raise SystemExit('Use a new output directory; existing tasks are never overwritten.')
    revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip()
    source_files=[repo/'pyproject.toml',repo/'README.md',repo/'AGENTS.md',
                  *sorted(p for p in (repo/'src').rglob('*') if p.is_file() and '__pycache__' not in p.parts
                          and '.egg-info' not in str(p))]
    digest=hashlib.sha256()
    for file in source_files:
        digest.update(str(file.relative_to(repo)).encode());digest.update(file.read_bytes())
    for scenario,steps in TASKS.items():
        task=output/scenario
        env=task/'environment'
        env.mkdir(parents=True)
        for file in source_files:
            target=env/'package'/file.relative_to(repo)
            target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(file,target)
        shutil.copytree(HERE/'runtime',env/'runtime',ignore=shutil.ignore_patterns('__pycache__'))
        (env/'Dockerfile').write_text(DOCKER.replace('SCENARIO',scenario))
        config='''schema_version = "1.4"
multi_step_reward_strategy = "mean"
artifacts = ["/work", "/eval-state/events.jsonl", "/eval-state/state.json", "/opt/inko-dependencies.txt"]
[metadata]
category = "agent-workflow"
[agent]
timeout_sec = 600
[verifier]
timeout_sec = 120
[environment]
build_timeout_sec = 900
cpus = 2
memory_mb = 4096
storage_mb = 10240
'''
        for step,instruction in steps:
            config+=f'\n[[steps]]\nname = "{step}"\n[steps.agent]\ntimeout_sec = 600\n'
            folder=task/'steps'/step
            (folder/'tests').mkdir(parents=True)
            (folder/'solution').mkdir()
            (folder/'instruction.md').write_text(PREFIX+instruction+'\n')
            shutil.copyfile(HERE/'verify.py',folder/'tests/verify.py')
            shutil.copyfile(HERE/'handoff_check.py',folder/'tests/handoff_check.py')
            (folder/'tests/test.sh').write_text(f'#!/bin/bash\nset -eu\npython /tests/verify.py {scenario} {step} {vision}\n')
            shutil.copyfile(HERE/'oracle.py',folder/'solution/oracle.py')
            (folder/'solution/solve.sh').write_text(f'#!/bin/bash\nset -eu\npython /solution/oracle.py {scenario} {step}\n')
        (task/'task.toml').write_text(config)
    (output/'manifest.json').write_text(json.dumps(dict(inko_revision=revision,source_sha256=digest.hexdigest(),
        harbor_version='0.28.0',tasks=list(TASKS),expected_vision=vision),indent=2))
    print(output)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo',type=Path,default=HERE.parents[1])
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--vision',choices=['fixture','live'],default='fixture',help='Vision evidence required by the verifier.')
    args=parser.parse_args()
    prepare(args.repo.resolve(),args.output.resolve(),args.vision)
