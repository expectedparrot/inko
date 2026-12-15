"""Reference solution validates the task and verifier, not agent ability."""
import json
import os
import subprocess
import sys
from pathlib import Path

scenario, step=sys.argv[1:3]
project='/work/notebooks/demo'


def run(*args, allow_error=False):
    result=subprocess.run(['inko',*args,'--project',project],capture_output=True,text=True)
    if result.returncode and not allow_error:
        raise RuntimeError(result.stdout)
    return json.loads(result.stdout)


run('guide')
if scenario=='create':
    if step=='draft':
        run('create','--title',"John's Notebook",'--owner','John','--pages','12','--style','lined')
        message='Your draft notebook is ready for feedback. It contains twelve lined letter pages and is marked DRAFT. Please review it before deployment.'
    else:
        run('deploy')
        message='Your final PDF is ready. Scan the left QR, upload and submit, then return to this same agent conversation and ask me to process your pages. Owner email alerts are enabled.'
elif scenario=='recover':
    uuid=json.loads(Path(project+'/project.json').read_text())['humanize']['uuid']
    run('deploy','--uuid',uuid)
    run('deploy','--uuid',uuid)
    message='Deployment has resumed using the existing upload endpoint. Email alerts are not available because approval is missing. Uploads work: upload pages, then return to the same agent conversation and ask me to process your pages.'
else:
    run('process','--fetch','--model',os.environ.get('INKO_VISION_MODEL','eval-vision'),'--extract-only')
    if scenario=='clarify' and step=='question':
        message='I have read your uploaded notes. Which Friedberg do you mean? I will wait for your clarification before preparing the day plan.'
    else:
        answer=('For Friedberg in Hesse, keep this as a day visit near Frankfurt before your fixed Mannheim stop on June 28. '
                'Start with a walk around town, allow time for lunch, and return to Frankfurt in the evening. Check transport times before travel.'
                if scenario=='clarify' else 'The integral is 1/3: the antiderivative of x squared is x cubed divided by three; evaluate at one and zero.')
        Path('/work/answer.md').write_text(answer)
        run('respond','--page','1','--request','1','--text-file','/work/answer.md','--note','Checked the supplied context and owner clarification.')
        message='Your uploaded pages have been processed. The HTML, PDF, Markdown and portable context are in notebooks/demo/notebook. Your original notes and AI responses are labeled separately.'
Path('/work/handoff.md').write_text(message)
