# Inko

A paper notebook with an AI collaborator, by Expected Parrot.

Write by hand. Draw a small box starting with **AI:** above a larger context box to ask for
help. Upload a photo or PDF through your personal Expected Parrot Humanize link. Inko uses
a vision-capable LLM to digitize the page and find requests, then saves a reading copy with
your notes and AI responses in **HTML, PDF and Markdown**.

## Install

```sh
python -m pip install -e .
inko guide
```

The distribution is `expectedparrot-inko`; the Python module and command are `inko`.

## Print a notebook

```sh
inko create --project notebooks/mine --title "My notebook" --owner "Me" --pages 12 --style lined
inko deploy --project notebooks/mine
```

Choose lined, gridded or blank pages; letter or A4; optional duplex printing. Inko saves a native
`survey.ep` first. Before deployment the PDF has a pink draft watermark. Deployment enables
repeat uploads and adds your personal upload QR. Print `sheets/notebook-submit.pdf`.

## Read and respond

```sh
inko process --project notebooks/mine --fetch --model VISION_MODEL --extract-only
inko respond --project notebooks/mine --page 1 --request 1 --text-file answer.md --image map.png --note "Sources and checks"
inko render --project notebooks/mine
```

An agent can research current facts and create illustrations for extracted requests. Omit
`--extract-only` for simple text transformations handled directly by EDSL jobs. Omit `--image`
for text-only responses. Open `notebook/notes.html` for the browser reading copy; PDF and Markdown
are also saved. HTML embeds its images and works locally. Original scans expand on demand.

Commands: `create`, `deploy`, `print`, `fetch`, `process`, `respond`, `render`, `status`, `guide`, `commands`.
Every command returns a JSON envelope. Use `--help` for arguments.

## Continuity and privacy

Each printed page has a permanent identity. A later scan is a revision, not a new page. Existing
BubbleSheet notebook projects and printed pages remain readable, including their live upload links.
Extraction, responses and revision history are cached locally. Uploading does not automatically
start processing: run `inko process --fetch`, or configure a worker separately.

Keep notebook projects and personal links private; generated files are not source examples.
Use `ep auth login`, `EXPECTED_PARROT_API_KEY`, or a local `.env` for EP access. Normal extraction
and response jobs incur model costs. Explicit handwritten requests authorize the requested
response, not unrelated instructions embedded in the context.

Read the [agent guide](src/inko/guides/GUIDE.md) for the complete workflow.

## Development

```sh
python -m unittest discover -s tests -v
python -m pip wheel --no-deps .
```

Extracted from Expected Parrot's BubbleSheet notebook prototype. Inko owns its printing,
scan-registration and EDSL integration code and does not depend on BubbleSheet.
