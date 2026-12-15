"""Evaluation-only doubles at the EP API boundary. Never installed by Inko."""
import csv
import json
import os
from pathlib import Path

ROOT = Path('/eval-state')
UUID = '11111111-1111-4111-8111-111111111111'
TOKEN = 'inko-evaluation-only-not-a-real-token'


def read():
    return json.loads((ROOT / 'state.json').read_text())


def event(name, **fields):
    with (ROOT / 'events.jsonl').open('a') as out:
        out.write(json.dumps(dict(event=name, **fields)) + '\n')


def save(state):
    (ROOT / 'state.json').write_text(json.dumps(state))


def install():
    from edsl.coop import Coop
    from inko import writing
    from inko.envelope import InkoError

    def create(self, **kwargs):
        state = read()
        state['deployments'] += 1
        state['uuid'] = UUID
        save(state)
        event('deploy')
        return {'uuid': UUID}

    def repeat(self, uuid, **kwargs):
        state = read()
        event('resubmit')
        if state.get('interrupt_once'):
            state['interrupt_once'] = False
            save(state)
            raise RuntimeError('Injected connection interruption after deployment; retry existing UUID.')
        return {'allow_resubmit': kwargs['allow_resubmit']}

    def links(self, uuid, save_path):
        with open(save_path, 'w') as out:
            writer = csv.DictWriter(out, fieldnames=['student_id', 'student_name', 'url'])
            writer.writeheader()
            writer.writerow(dict(student_id='owner', student_name='John',
                                 url=f'https://www.expectedparrot.com/respond/human-surveys/{UUID}?token={TOKEN}'))
        event('export_links')

    def email_access(self):
        event('email_access')
        return read()['email_allowed']

    def callbacks(self, **kwargs):
        return {'callbacks': read()['callbacks'], 'total_pages': 1}

    def callback(self, **kwargs):
        state = read()
        routes = [r.model_dump() if hasattr(r, 'model_dump') else r for r in kwargs['routes']]
        item = dict(callback_uuid=f'alert-{len(state["callbacks"])+1}', is_active=True,
                    callback_type=kwargs['callback_type'], name=kwargs['name'], routes=routes)
        state['callbacks'].append(item)
        save(state)
        event('create_callback', routes=routes, callback_type=kwargs['callback_type'])
        return item

    def responses(self, uuid):
        from edsl import FileStore
        event('fetch')
        return [{'agent': {'traits': {'student_id': 'owner'}},
                 'answer': {'page_1': FileStore(str(ROOT/'uploaded.pdf'))}}]

    Coop.create_human_survey = create
    Coop.patch_human_survey_agent_list = repeat
    Coop.get_human_survey_respondent_links = links
    Coop.get_humanize_email_access = email_access
    Coop.list_human_survey_callbacks = callbacks
    Coop.create_human_survey_callback = callback
    Coop.get_human_survey_responses = responses
    original_ask = writing.ask

    def ask(model, task, payload, image=None):
        mode = os.environ.get('INKO_EVAL_VISION', 'fixture')
        event('vision', mode=mode, image=bool(image), model=model)
        if mode == 'live':
            if not os.environ.get('EXPECTED_PARROT_API_KEY'):
                raise InkoError('AUTH_ERROR', 'Live vision requires EXPECTED_PARROT_API_KEY.', exit_code=4)
            result = original_ask(model, task, payload, image)
        elif task.startswith('Digitize'):
            result = json.loads((ROOT/'extraction.json').read_text())
        else:
            result = {'text': 'The integral of x squared from zero to one is 1/3, by the power rule.'}
        event('vision_complete', mode=mode, image=bool(image), model=model)
        return result
    writing.ask = ask


def main():
    import sys
    install()
    event('cli', args=sys.argv[1:])
    from inko.cli import main as cli
    return cli()
