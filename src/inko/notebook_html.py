"""A self-contained reading copy of notebook notes and responses."""
import base64
from html import escape
from importlib import resources
import json
import mimetypes
import re


CSS = """
:root { color-scheme: light; --ink:#263238; --ai:#315c78; --muted:#747a7c; --rule:#dce0df; }
* { box-sizing:border-box; }
body { margin:0; background:#fafaf7; color:var(--ink); font-family:system-ui,sans-serif; }
main { max-width:1000px; margin:auto; padding:64px 48px 48px; }
header { padding-bottom:40px; border-bottom:1px solid var(--rule); margin-bottom:44px; }
h1 { font:normal clamp(38px,6vw,62px)/1.12 Georgia,serif; letter-spacing:-.04em; margin:0; }
h2 { font:normal 30px/1.3 Georgia,serif; margin:0 0 28px; }
.label { font:500 12px/1.5 system-ui,sans-serif; margin:0 0 16px; color:var(--muted); }
.notes { max-width:720px; margin-bottom:56px; }
.handwritten { font:italic 22px/1.65 Georgia,serif; }
.handwritten p { margin:0 0 20px; }
blockquote { margin:0; }
.request { padding:38px 0 44px; border-top:1px solid var(--rule); }
.question { max-width:780px; font-size:26px; line-height:1.5; margin-bottom:32px; }
.answer { color:var(--ai); }
.answer > .label { color:var(--ai); margin-bottom:18px; }
.answer-text { max-width:740px; font:14px/1.85 ui-monospace,"SFMono-Regular",Menlo,Consolas,monospace; }
.answer-text p { margin:0 0 22px; }
.answer-text ul { padding-left:22px; margin:0 0 22px; }
.answer-text li { padding-left:3px; margin-bottom:4px; }
.references { font-size:11px; line-height:1.8; margin-top:28px; }
a { color:inherit; text-decoration-color:#9caeb8; text-underline-offset:3px; }
a:hover { text-decoration-color:currentColor; }
a:focus-visible,summary:focus-visible { outline:2px solid var(--ai); outline-offset:5px; }
figure { margin:34px 0 0; }
figure img { display:block; width:100%; height:auto; background:white; }
.scan { margin:24px 0 54px; border-top:1px solid var(--rule); border-bottom:1px solid var(--rule); }
summary { cursor:pointer; padding:20px 0; color:var(--muted); font-size:13px; }
.scan img { display:block; width:100%; height:auto; margin:0 0 24px; }
.reading-note { color:var(--ai); font:13px/1.7 ui-monospace,Menlo,monospace; }
.brand { display:inline-flex; gap:10px; align-items:center; color:var(--muted); font-size:11px; text-decoration:none; }
.brand img { width:32px; height:auto; mix-blend-mode:multiply; }
footer { padding-top:12px; }
@media(max-width:600px) {
 main { padding:34px 24px; } header { padding-bottom:28px; margin-bottom:32px; }
 .handwritten { font-size:20px; } .question { font-size:23px; }
 .answer-text { font-size:13px; line-height:1.8; overflow-wrap:anywhere; }
 .request { padding:28px 0; } .notes { margin-bottom:36px; }
 figure { margin-left:-12px; margin-right:-12px; }
}
@media print {
 body { background:white; } main { max-width:none; padding:0; }
 .scan > img { display:block!important; } summary { list-style:none; }
 h1,h2,.label,.question { break-after:avoid; } figure,.scan { break-inside:avoid; }
 a { text-decoration:none; } .answer-text { font-size:10pt; }
}
"""


def inline(text):
    """Allow source links, never raw HTML or executable URLs."""
    pieces, end = [], 0
    for match in re.finditer(r"\[([^\]\n]+)\]\((https?://[^\s)]+)\)", text):
        pieces.append(escape(text[end:match.start()]))
        pieces.append(f'<a href="{escape(match[2], quote=True)}" rel="noreferrer">{escape(match[1])}</a>')
        end = match.end()
    pieces.append(escape(text[end:]))
    return "".join(pieces).replace("\n", "<br>")


def paragraphs(text):
    output = []
    for chunk in text.split("\n\n"):
        lines = chunk.splitlines()
        bullet = next((i for i, line in enumerate(lines) if re.match(r"^[•*-] ", line)), None)
        if bullet is not None and all(re.match(r"^[•*-] ", line) for line in lines[bullet:]):
            if bullet:
                output.append("<p>" + inline("\n".join(lines[:bullet])) + "</p>")
            output.append("<ul>" + "".join("<li>" + inline(line[2:]) + "</li>" for line in lines[bullet:]) + "</ul>")
        else:
            cls = ' class="references"' if len(re.findall(r"\]\(https?://", chunk)) > 1 else ""
            output.append(f"<p{cls}>" + inline(chunk) + "</p>")
    return "".join(output)


def render(pr, layout, index):
    def image(path):
        mime = mimetypes.guess_type(str(path))[0] or "image/png"
        return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode("ascii")

    title = escape(layout["title"])
    parts = [f'<header><h1>{title}</h1></header>']
    for number, path in sorted(index.items(), key=lambda item: int(item[0])):
        record = json.loads(pr.path(path).read_text())
        parts.append('<section class="page">')
        if len(index) > 1:
            parts.append(f'<h2>Page {escape(number)}</h2>')
        if notes := record["extraction"]["notes"]:
            parts.append('<section class="notes"><h3 class="label">Your notes</h3>'
                         '<blockquote class="handwritten">' + paragraphs(notes) + '</blockquote></section>')
        for issue in record["extraction"]["issues"]:
            parts.append('<p class="reading-note">AI reading note: ' + inline(issue) + '</p>')
        for i, block in enumerate(record["extraction"]["blocks"], 1):
            response = record["responses"].get(str(i), "Pending processing")
            if block["issue"]:
                response = "Needs review - not executed: " + block["issue"]
            parts.append('<article class="request"><h3 class="label">You asked</h3>'
                         '<blockquote class="handwritten question">' + paragraphs(block["instruction"]) + '</blockquote>'
                         '<section class="answer"><h3 class="label">AI response</h3>'
                         '<div class="answer-text">' + paragraphs(response) + '</div>')
            if artifact := record.get("response_artifacts", {}).get(str(i)):
                parts.append(f'<figure><img src="{image(pr.path(artifact))}" '
                             'alt="Illustration accompanying the AI response" loading="lazy"></figure>')
            parts.append('</section></article>')
        parts.append('<details class="scan"><summary>View handwritten page' +
                     (" " + escape(number) if len(index) > 1 else "") + '</summary>' +
                     f'<img src="{image(pr.path(record["image"]))}" alt="Original handwritten page {escape(number)}" loading="lazy">'
                     '</details></section>')
    if not index:
        parts.append('<p>No notebook pages digitized yet.</p>')
    logo = resources.files("inko").joinpath("assets", "expected-parrot.jpg")
    parts.append('<footer><a class="brand" href="https://expectedparrot.com" rel="noreferrer">'
                 f'<img src="{image(logo)}" alt="Expected Parrot">expectedparrot.com</a></footer>')
    return ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            '<meta name="referrer" content="no-referrer">'
            f'<title>{title}</title><style>{CSS}</style></head><body><main>' +
            "".join(parts) + '</main></body></html>')
