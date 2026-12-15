"""Document review round trips: registration, paired vision evidence and safe source edits."""
from contextlib import redirect_stdout
from io import StringIO
import csv
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import cv2
import numpy as np
import pymupdf

from inko import cli, humanize, reader, review, revisions
from inko.envelope import InkoError
from inko.project import Project


def extraction(issue="", anchor="The cat is sleepy."):
    return {"notes":"energetic", "issues":[], "annotations":[{
        "kind":"correction", "mark":"sleepy crossed out; energetic above it", "anchor":anchor,
        "intent":"Replace sleepy with energetic.", "box":[.1,.15,.7,.3], "issue":issue}]}


class ReviewTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.source=self.root/'post.md'
        self.source.write_bytes(b'# Cats\r\n\r\nThe cat is sleepy.\r\n')
        self.pdf=self.root/'input.pdf'
        with pymupdf.open() as doc:
            page=doc.new_page(width=612,height=792)
            page.insert_text((60,140),'The cat is sleepy.',fontsize=16)
            page.draw_rect(pymupdf.Rect(60,180,150,220),color=(0,0,1),fill=(0,0,1))
            doc.save(self.pdf)
        self.pr=Project(self.root/'review')

    def command(self,*args,code=0):
        stream=StringIO()
        with redirect_stdout(stream):
            result=cli.main([*map(str,args),'--project',str(self.pr.root)])
        self.assertEqual(result,code,stream.getvalue())
        self.assertNotIn('token=',stream.getvalue())
        return json.loads(stream.getvalue())

    def build(self,source=True,duplex=False):
        return self.command('review','--pdf',self.pdf,'--title','Cats','--owner','John',
            *(['--source',self.source] if source else []), *(['--duplex'] if duplex else []))['data']

    def scan(self,foreign=False):
        path=self.root/'scan.pdf'
        review.print_pdf(self.pr,path,{'owner':'https://example.com/upload'})
        with pymupdf.open(path) as doc:
            if foreign:
                doc[0].draw_rect(pymupdf.Rect(400,10,540,140),fill=(1,1,1),color=None)
            else:
                doc[0].insert_text((130,290),'energetic',fontsize=16,color=(.9,.05,.1))
            doc.save(self.root/'marked.pdf')
        return self.root/'marked.pdf'

    def process(self,issue=''):
        path=self.scan()
        with patch('inko.writing.ask',return_value=extraction(issue)) as ask:
            result=self.command('process',path,'--model','vision','--extract-only')['data']
        return result,ask

    def plan(self,**updates):
        result={'source_sha256':self.pr.layout()['review']['source_sha256'],
            'evidence_sha256':review.evidence(self.pr), 'edits':[{
                'annotations':['p1-a1'],'before':'The cat is sleepy.','after':'The cat is energetic.','reason':'Direct correction.'}],
            'unresolved':[]}
        result.update(updates)
        path=self.root/'edits.json';path.write_text(json.dumps(result))
        return path

    def test_layout_mixed_pages_and_registered_color(self):
        from edsl import Survey
        # Mixed dimensions, rotation, an existing PDF annotation, and a duplex spacer.
        with pymupdf.open(self.pdf) as doc:
            page=doc.new_page(width=792,height=612)
            page.insert_text((80,150),'Landscape page',fontsize=16)
            page.set_rotation(90)
            page=doc.new_page(width=500,height=700)
            page.insert_text((40,150),'Original annotation',fontsize=16)
            annotation=page.add_freetext_annot(pymupdf.Rect(40,180,300,230),'Keep this existing comment')
            annotation.update()
            doc.save(self.root/'mixed.pdf')
        self.pdf=self.root/'mixed.pdf'
        data=self.build(duplex=True)
        self.assertEqual(len(Survey.load(str(self.pr.path('survey.ep'))).questions),3)
        with pymupdf.open(data['pdf']) as draft:
            self.assertEqual(len(draft),4)
            self.assertTrue(all('DRAFT' in p.get_text() for p in draft))
        final=self.scan()
        with pymupdf.open(final) as printed:
            self.assertNotIn('DRAFT',printed[0].get_text())
            self.assertIn('Landscape page',printed[1].get_text())
            self.assertIn('Please process my edits',printed[0].get_text())
        for n,(_,color) in enumerate(reader.iter_pages([final],color=True),1):
            if n==4:continue
            aligned,why=reader.straighten(color,self.pr.layout())
            self.assertIsNone(why)
            self.assertEqual(reader.read_qr(aligned,self.pr.layout()),f"BS1|{self.pr.layout()['survey_id']}|owner|{n}")
            self.assertEqual(aligned.ndim,3)
        self.command('extend','--pages','1',code=5)

    def test_paired_vision_crop_color_cache_and_context(self):
        from edsl import FileTree
        self.build()
        result,ask=self.process()
        self.assertEqual(ask.call_count,1)
        images=ask.call_args.args[3]
        self.assertEqual(len(images),2)
        original=cv2.imread(str(images[0]));annotated=cv2.imread(str(images[1]))
        self.assertEqual(annotated.ndim,3)
        self.assertTrue(np.any(annotated[:,:,2].astype(int)-annotated[:,:,0].astype(int)>80))
        self.assertLess(abs(original.shape[0]-annotated.shape[0]),3)
        self.assertLess(abs(original.shape[1]-annotated.shape[1]),3)
        self.assertEqual(result['annotations'][0]['id'],'p1-a1')
        # The two header codes are entirely above the crop; footer reminders are below it.
        layout=self.pr.layout()
        self.assertGreater(layout['review']['crop_box'][1],45)
        with pymupdf.open(self.root/'scan.pdf') as pdf:
            self.assertGreater(pdf[0].search_for('1. Scan the left QR')[0].y0,layout['review']['crop_box'][3]*72/25.4)
        tree=FileTree.load(result['files']['filetree'])
        self.assertIn('source/post.md',tree)
        self.assertIn('images/page-001-original.png',tree)
        self.assertIn('images/page-001-annotated.png',tree)
        self.assertFalse(any(name.endswith('page.png') or 'original.pdf' in name for name in tree))
        self.assertNotIn('https://example.com/upload',str(tree['provenance.json']))
        with patch('inko.writing.ask') as again:
            repeated=self.command('process',self.root/'marked.pdf','--model','vision','--extract-only')['data']
            self.assertEqual(repeated['new_model_calls'],0)
            again.assert_not_called()
        self.assertEqual(self.command('status')['data']['pages_digitized'],[1])

    def test_diff_apply_drift_and_evidence_version(self):
        self.build();self.process()
        original=self.source.read_bytes()
        proposal=self.command('revise','--edits',self.plan())['data']
        self.assertEqual(self.source.read_bytes(),original)
        self.assertIn('+The cat is energetic.',Path(proposal['files']['diff']).read_text())
        self.source.write_text('A newer draft.')
        self.command('apply','--proposal',proposal['proposal_id'],'--target',self.source,code=5)
        self.assertEqual(self.source.read_text(),'A newer draft.')
        self.source.write_bytes(original)
        applied=self.command('apply','--proposal',proposal['proposal_id'],'--target',self.source)['data']
        self.assertEqual(self.source.read_bytes(),b'# Cats\r\n\r\nThe cat is energetic.\r\n')
        self.assertEqual(applied['unresolved'],[])
        # Applying the same approved proposal twice is harmless.
        self.command('apply','--proposal',proposal['proposal_id'],'--target',self.source)
        self.command('apply','--proposal',proposal['proposal_id'],'--target',self.pr.path('review','original','source.txt'),code=5)
        record=review.records(self.pr)[0]
        record['extraction']['notes']='A newer annotation revision.'
        path=self.pr.load('review','index.json')['1'];self.pr.save(record,path)
        self.command('apply','--proposal',proposal['proposal_id'],'--target',self.root/'another.md',code=5)

    def test_exact_anchors_conflicts_and_explicit_resolution(self):
        self.build();self.process(issue='Replacement could read energetic or erratic.')
        self.command('revise','--edits',self.plan(),code=5)
        proposal=self.command('revise','--edits',self.plan(resolutions={'p1-a1':'Owner confirmed energetic.'}))['data']
        self.assertEqual(proposal['edits'],1)
        plan=json.loads(self.plan(resolutions={'p1-a1':'Owner confirmed energetic.'}).read_text())
        plan['edits'][0]['before']='This passage is absent.'
        with self.assertRaises(InkoError):revisions.validate(self.pr,plan)
        plan['edits'][0]['before']='The cat is sleepy.'
        plan['edits'].append(dict(plan['edits'][0],before='sleepy'))
        with self.assertRaises(InkoError):revisions.validate(self.pr,plan)
        plan['edits']=[];plan['unresolved']=[]
        with self.assertRaises(InkoError):revisions.validate(self.pr,plan)
        plan['unresolved']=[{'annotation':'p1-a1','reason':'Awaiting clarification.'}]
        before,after=revisions.validate(self.pr,plan)
        self.assertEqual(before,after)

    def test_missing_source_foreign_identifier_and_invalid_extraction(self):
        self.build(source=False)
        foreign=self.scan(foreign=True)
        with patch('inko.writing.ask') as ask:
            rejected=self.command('process',foreign,'--model','vision','--extract-only')['data']
            self.assertEqual(len(rejected['rejected_inputs']),1)
            ask.assert_not_called()
        self.process()
        self.command('revise','--model','vision',code=5)
        with self.assertRaises(InkoError):review.validate({'notes':'','issues':[],'annotations':[{}]})
        self.assertEqual(review.validate({'notes':'','issues':[],'annotations':[]})['annotations'],[])
        review.write(self.pr.path('review','original','original.pdf'),b'changed')
        self.command('render',code=5)

    def test_deploy_review_and_fetch_route(self):
        self.build()
        def links(uuid,path):
            with path.open('w') as f:
                out=csv.DictWriter(f,fieldnames=['student_id','student_name','url']);out.writeheader()
                out.writerow({'student_id':'owner','student_name':'John',
                    'url':f'https://www.expectedparrot.com/respond/human-surveys/{uuid}?token=private'})
            return str(path)
        with patch.object(humanize,'deploy',return_value=('demo',{})), patch.object(humanize,'enable_resubmission'), \
             patch.object(humanize,'enable_owner_notifications',return_value={'status':'enabled'}), \
             patch.object(humanize,'export_links',side_effect=links):
            deployed=self.command('deploy')['data']
        self.assertTrue(deployed['printable']['print_ready'])
        self.assertTrue(deployed['printable']['files']['sheets'].endswith('review-submit.pdf'))
        self.assertTrue(self.command('status')['data']['print_ready'])
        self.assertIn('show me a diff',self.pr.load('upload','upload_survey.json')['questions'][0]['question_text'])
        from inko import notebook
        with patch.object(notebook,'fetch',return_value=({},[])) as fetch, \
             patch('inko.writing.ask',return_value=extraction()):
            self.command('process',self.scan(),'--fetch','--model','vision','--extract-only')
            fetch.assert_called_once()

    def test_automatic_proposal_uses_extraction_and_caches(self):
        self.build();self.process()
        plan=json.loads(self.plan().read_text())
        with patch('inko.writing.ask',return_value=plan) as ask:
            proposed=self.command('revise','--model','vision')['data']
            repeated=self.command('revise','--model','vision')['data']
        self.assertEqual(ask.call_count,1)
        self.assertEqual(proposed['proposal_id'],repeated['proposal_id'])
        self.assertEqual(repeated['new_model_calls'],0)
        self.assertEqual(self.source.read_bytes(),b'# Cats\r\n\r\nThe cat is sleepy.\r\n')


if __name__=='__main__':
    unittest.main()
