# John's Germany notebook: selected excerpts

The owner authorized excerpts, handwriting images, and the finished HTML reading copy for Inko's README and public example.
The README quotes two handwritten requests and one line of trip context. The map is the
actual illustration generated in that session.

- `john-germany-handwriting.png` is an unchanged copy of the writing-area crop saved while
  processing John's uploaded page. It includes the original notes, request boxes and sketch;
  it excludes the printed header and personal submission QR.
- `notebook-pdf-header.png` and `notebook-pdf-footer.png` are 180 dpi raster screenshots of
  the current compact-header demonstration PDF, rendered directly with PyMuPDF. They illustrate
  the current template, not the older header on John's original printed notebook. The left
  QR encodes `https://example.com/inko-demo` and is labeled DEMO QR in the header screenshot;
  the right identifier belongs to a local demonstration notebook, not John's live endpoint.
- `notebook-pdf-header-framed.png` presents the header with more ruled body, a torn lower edge,
  pale backdrop and subtle shadow. It was created with built-in image editing; the README image
  links to the source screenshot. The edit prompt is in `header-framing-prompt.md`.

No raw full-page upload, full notebook record, private respondent link, or credential is included.

## Public FileTree

[John's Germany Notebook — An Inko Example](https://www.expectedparrot.com/content/johnjhorton/johns-germany-notebook)
is public on Expected Parrot under `johnjhorton/johns-germany-notebook`
(UUID `1d6098de-1caf-42b3-9aba-e736a5c6c6a8`). It contains `README.md`, `notes.md`,
`provenance.json`, the handwriting crop and generated map. It was built as a fresh snapshot,
without the private working notebook's history, upload URL or full-page scan.

```sh
ep clone johnjhorton/johns-germany-notebook --path johns-germany-notebook.ep
ep file-trees materialize johns-germany-notebook.ep -o germany-example
```

The example was processed on December 15, 2026. Mannheim on June 28 and Friedberg in Hesse
were supplied or confirmed by John. Other itinerary dates were illustrative. Lodge prices
were reported from its official website at that time, not researched again for this README.

Map boundaries: Natural Earth, public domain. Locations and connecting lines are schematic.

## Finished HTML reading copy

[John’s Germany Notebook — Finished HTML Example](https://www.expectedparrot.com/content/johnjhorton/johns-germany-notebook-html)
is a public HTML FileStore on Expected Parrot (UUID `860daaea-e713-4065-8595-fe79eaa92f4c`).
It was verified to render in a signed-out browser without installing Inko.

- `johns-germany-notebook.html` is the actual self-contained reading copy, unchanged from
  the notebook output. It contains transcriptions, sourced responses, the map, and an expandable
  handwriting crop. Its three embedded images are the approved handwriting crop, map, and EP logo.
- `johns-germany-notebook-screen.png` is an unedited 1000 × 1200 browser screenshot of that
  HTML file, captured with headless Chrome. It is not an illustrated mockup.

The HTML was checked for private upload URLs, credentials, local paths, scripts, and external
image dependencies before publication. It contains no full-page QR-bearing scan. The FileTree
above remains the portable context bundle; this separate HTML object is the readable preview.

## Paper review example

The [paper-review walkthrough](paper-review/README.md) documents a separate real session:
John annotated a printed blog post, uploaded one page, and received a proposed Markdown diff.
It includes approved handwriting and screenshot excerpts, with links to the illustrated story
and shareable FileTree. The original article remains unchanged.
