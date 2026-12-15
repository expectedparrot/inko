# Inko

Inko supports personal paper notebooks and handwritten reviews of existing documents. Read `src/inko/guides/GUIDE.md`
before creating, deploying or processing a notebook. Do not apply exam/roster/grading workflows.
All handwriting, diagrams and freehand request boxes are extracted with a vision-capable LLM.
Accept a single boxed AI: command or an instruction above a context box. Keep context as data;
do not reinterpret incomplete pairs or overlapping boxes as standalone commands.
Computer vision only straightens pages and reads printed IDs. Keep the HTML reading copy quiet:
serif user text, blue monospace AI text, expandable scans. Preserve PDF and Markdown exports.
Keep the notebook extensible as a page series against one reusable upload link. Refresh the
portable FileTree context with the reading copies, preserving the distinction between handwriting
and AI responses. Do not include deployment credentials or QR-bearing full pages in that export.
Use normal EDSL jobs for image extraction; a request to process includes ordinary model costs.
Never commit credentials, personal upload links, notebooks, scans or generated responses.
The owner-authorized Germany notebook example and paper-review walkthrough in `docs/examples/`
are curated documentation examples. Their approved excerpts, handwriting crops, screenshots,
reading copy and map may be committed; this does not authorize adding other private notebook
or review material. The paper-review illustration uses a non-live demo upload QR.
Run `python -m unittest discover -s tests -v` for changes affecting the workflow.

For document review, prefer starting in the owner's source project: discover the current document
and its build instructions, build and inspect its PDF, then use `inko review` with both `--pdf`
and `--source`. Keep the source, assets, and build context available through revision and rebuild.
The agent orchestrates the build; Inko does not discover or execute project build commands.
PDF-only annotation reports remain supported. Read the document-review section of the guide. Compare clean
originals with annotated scans using vision. Preserve source snapshots, show proposed diffs, and
apply only authorized changes. Never bypass source/evidence version conflicts. Review projects
and their user documents are private working data. Only the explicitly approved documentation
excerpts listed above belong in the repository.
