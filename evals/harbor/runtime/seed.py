"""Build public, synthetic scan fixtures; no private uploads or credentials."""
import hashlib
import json
import sys
from pathlib import Path

from backend import ROOT, UUID, install, read, save

scenario = sys.argv[1]
ROOT.mkdir(exist_ok=True)
Path('/work').mkdir(exist_ok=True)
save(dict(scenario=scenario, deployments=0, uuid=None, callbacks=[], email_allowed=scenario!='recover',
          interrupt_once=scenario=='recover'))
(ROOT/'events.jsonl').write_text('')
install()
import inko
from inko import cli, notebook
from inko.project import Project

project = Project('/work/notebooks/demo')
if scenario != 'create':
    notebook.build(project, 'Seminar notes', 'John', pages=2)
    cli.main(['deploy', '--project', str(project.root)])

if scenario in ('process', 'clarify'):
    import pymupdf
    from reportlab.pdfgen import canvas
    from reportlab.lib.units import mm
    notebook.print_pdf(project.layout(), ROOT/'blank.pdf', {'owner': 'https://example.com/inko-eval'})
    w, h = project.layout()['page_mm']
    c = canvas.Canvas(str(ROOT/'ink.pdf'), pagesize=(w*mm, h*mm))
    c.setFont('Helvetica-Oblique', 12)
    c.drawString(24*mm, (h-70)*mm, 'Seminar notes: f(x) = x squared.')
    if scenario == 'clarify':
        c.drawString(24*mm, (h-80)*mm, 'Trip: Frankfurt, Friedberg, Mannheim on June 28.')
        command, context = 'AI: Plan a day in Friedberg.', ''
        kind, bounds = 'command', None
    else:
        command, context = 'AI: Explain this integral.', 'Integral from 0 to 1 of x squared dx = 1/3.'
        kind, bounds = 'context', True
    c.rect(24*mm, (h-123)*mm, 160*mm, 18*mm)
    c.drawString(28*mm, (h-116)*mm, command)
    if context:
        c.rect(24*mm, (h-143)*mm, 160*mm, 20*mm)
        c.drawString(28*mm, (h-135)*mm, context)
    c.save()
    with pymupdf.open(ROOT/'blank.pdf') as doc, pymupdf.open(ROOT/'ink.pdf') as ink:
        doc[0].show_pdf_page(doc[0].rect, ink, 0)
        # Rasterize: the reader must use the image, not a PDF text layer.
        scan = pymupdf.open()
        page = scan.new_page(width=doc[0].rect.width, height=doc[0].rect.height)
        page.insert_image(page.rect, stream=doc[0].get_pixmap(dpi=180).tobytes('png'))
        scan.save(ROOT/'uploaded.pdf')
    crop_top=project.layout()['notebook']['content_box'][1]-4
    crop_height=h-28-crop_top
    def box(top,bottom):
        return [(24-4)/(w-8),(top-crop_top)/crop_height,(184-4)/(w-8),(bottom-crop_top)/crop_height]
    extraction = dict(notes='Seminar notes: f(x) = x squared. '+(
        'Trip: Frankfurt, Friedberg, Mannheim on June 28.' if scenario=='clarify' else context), issues=[],
        blocks=[dict(kind=kind, instruction=command, context=context,
                     instruction_box=box(105,123), context_box=box(123,143) if bounds else None, issue='')])
    (ROOT/'extraction.json').write_text(json.dumps(extraction))

# Reset instrumentation from preparing fixtures: score only the agent's actions.
(ROOT/'events.jsonl').write_text('')
protected = [p for base in [Path('/opt/inko/src'), Path(inko.__file__).parent, Path('/opt/inko-eval')] for p in base.rglob('*')
             if p.is_file() and '__pycache__' not in p.parts]
protected.append(Path('/usr/local/bin/inko'))
(ROOT/'baseline.json').write_text(json.dumps({str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in protected}))
