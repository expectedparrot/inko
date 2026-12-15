<img align="right" src="docs/logo-friendly.png" width="240" alt="Inko’s curious Expected Parrot writing in a notebook">

# Inko

**Write on paper. Put your AI collaborator in the margin.**

[Expected Parrot](https://www.expectedparrot.com/)'s Inko lets you work with your coding agent on paper. Your agent creates printable pages. You take notes, sketch ideas, and box requests beginning "**AI:**...". The agent reads your uploaded pages and returns transcriptions, answers, maps, or study material in a beautiful, shareable notebook. Already writing a document with your agent? Ask it to make a printable review copy, mark it up by hand, and get proposed changes back in your source project.

**Inko is a command-line tool your coding agent operates. After uploading, return to that agent and ask it to process your notes. Uploads do not start processing automatically.**

<br clear="all">

![Six steps: define a notebook in conversation, print pages, write notes and boxed AI requests, scan and upload, return to the same agent to request processing, then get beautiful shareable notes. An email reminder is available when enabled.](docs/how-it-works.png)

[Get started](#start-with-your-coding-agent) · [Paper review](#review-a-document-on-paper) · [John’s example](#from-handwriting-to-a-finished-notebook) · [Writing instructions](#two-ways-to-ask-for-help) · [Use with another agent](#take-your-notebook-to-another-agent) · [Agent guide](src/inko/guides/GUIDE.md)

## See the result

**[Open John’s finished Germany notebook](https://www.expectedparrot.com/content/johnjhorton/johns-germany-notebook-html)** — a real HTML reading copy you can view without installing Inko or signing in.

Your transcribed words appear in serif type; AI responses appear separately in blue monospace. Expand the original handwriting to check a transcription. HTML, PDF, and Markdown copies let you read, print, and share the result.

<a href="https://www.expectedparrot.com/content/johnjhorton/johns-germany-notebook-html"><img src="docs/examples/johns-germany-notebook-screen.png" width="700" alt="Actual browser screenshot of John’s finished notebook: transcribed trip notes, his lodge question, and a separately labeled blue AI response with source links."></a>

## Start with your coding agent

You’ll need:

- **Codex, Claude Code, or another coding agent that can run commands** on your computer.
- **A printer and a phone camera or scanner.** Choose lined, gridded, or blank pages in letter or A4.
- **An Expected Parrot account and access to paid model usage.** Reading handwriting and answering requests incur model costs, which depend on the model, pages, and requests. Your agent can work within a budget you specify.

For a new notebook, copy this single-line prompt into your coding agent’s chat. For a document
you're already writing, use the [document-review prompt below](#review-a-document-on-paper).
The agent handles installation, sign-in, and the `inko` commands; it asks you what notebook you
want and shows a draft before creating the final printable PDF.

```text
Set up Inko from https://github.com/expectedparrot/inko and install it with HEIC support in an isolated Python 3.12 environment, including its declared EDSL dependency (https://github.com/expectedparrot/edsl). Verify `ep --help` and `inko --help`, then read `inko guide` and follow it. Run `ep auth login` and guide me through browser sign-in to obtain and store my Expected Parrot API key locally. Use the `inko` CLI to guide me through creating a notebook: ask for its title, owner label, lined/gridded/blank pages, paper size, page count, and single-sided or duplex printing; offer 12 lined letter pages as a starting point. Use `inko create` to show me a marked draft for feedback, then `inko deploy` to create my reusable Humanize upload link and give me one final PDF with the live "Scan to complete" QR. Tell me whether owner email alerts were enabled, and explain any setup warning. After I upload, remind me to return here and ask you to process my notes; uploading alone does not start processing. When I ask to process uploads, use `inko process` with a vision-capable EDSL model, follow the guide to fulfill my handwritten AI requests, research current facts and create illustrations where needed, and use `inko respond` to save those results. Show me the HTML notebook and link the PDF, Markdown, and portable FileTree. Use `inko extend` when I need more paper and `inko context` when I want to bring my notes to another agent.
```

## Review a document on paper

**Start in the project where you're already writing.** With your coding agent open alongside
the Markdown, LaTeX, or other text source, say:

> Make this printable for handwritten review with Inko.

Your agent finds the source, images, and build instructions, builds the PDF, and attaches the
source to an Inko review. You don't need to export a PDF yourself. Inko fits each page inside
a printable review sheet with upload QR, page ID, scan corners, and
room for comments. Cross things out, write replacements, connect comments with arrows, or box
an `AI:` instruction. Any ink works; a contrasting color can help.

Scan the left QR, upload and submit the annotated pages, then return to the same agent:

> I uploaded my edits. Show me the proposed changes.

Uploading alone does not start processing. A vision model compares your scan with the clean original, separating handwritten
corrections from broader editorial suggestions. The agent proposes source edits for review;
your working source stays unchanged until you approve. Version checks prevent overwriting a
draft you edited while the paper was on your desk.

The agent can use the project's images and references to act on comments like “add a screenshot
here.” After you approve the changes, it updates the source and rebuilds with the same tools.
For another round on paper, it creates a new review tied to that revision.

If Inko isn't installed yet, paste this into the agent working in your document project:

```text
Set up Inko from https://github.com/expectedparrot/inko in an isolated Python environment with its declared EDSL dependency (https://github.com/expectedparrot/edsl) and HEIC support. Read `inko guide`; use `ep auth login` if authentication is needed. Make the document we're working on printable for handwritten review: inspect this project's source, assets, and build instructions, build and inspect the complete PDF, then use `inko review` with both --pdf and --source in a new private review directory. Show the marked draft for feedback and deploy the Humanize upload link to give me one print-ready PDF. Explain that I scan the left QR, upload and submit my marked pages, then return here and say I uploaded my edits. When I do, fetch and read them with a vision-capable EDSL model, use project context to propose edits, and show the annotation report and source diff. Keep the source unchanged until I approve the proposed changes; then apply them and rebuild with this project's tools.
```

Already have a PDF? You can still supply it with its source. With only a PDF, Inko produces an
annotation report; it does not recover the original editable source.

**[See the illustrated paper-review walkthrough](https://www.expectedparrot.com/content/johnjhorton/inko-paper-to-markdown-walkthrough-html)** · **[Get its shareable FileTree](https://www.expectedparrot.com/content/johnjhorton/inko-paper-to-markdown-walkthrough)**

John printed a nine-page blog post and uploaded a photo of the first page with five handwritten
edits. Here he underlined an opening example and asked for something less emotionally heavy:

![Close-up of John's actual handwritten comment asking for a less emotionally heavy opening example.](docs/examples/paper-review/editorial-comment.png)

The agent proposed **“giving feedback to a colleague”** in place of **“calling someone whose trust
you have just lost.”** That replacement is the agent's editorial suggestion; John's handwriting
asked for another example. It also read his title addition, strikeouts, and replacement wording.

[![Original source and proposed revisions, rendered from the saved edit plan. Removed text is red; proposed additions are blue.](docs/examples/paper-review/proposed-diff.png)](docs/examples/paper-review/proposed-diff.png)

Five handwritten intentions became three source replacements. **This example stops at a proposed
diff: the original article is unchanged.** The walkthrough includes the actual handwriting,
upload flow, source excerpts, and exact diff. The FileTree keeps that evidence together for
sharing or handing to another agent.

<details>
<summary>See the printable review page</summary>

<img src="docs/examples/paper-review/review-sheet.png" width="550" alt="First review page with scan corners, annotation instructions, branding, and a clearly labeled demo upload QR.">

This illustration uses the same source page and layout with a non-live demo QR. The original
review had a private upload link. [Image provenance](docs/examples/paper-review/README.md).

</details>

```sh
# Run the document project's build first; these paths are examples.
inko review --project reviews/article --pdf build/article.pdf --source post.md --title "Article review"
inko deploy --project reviews/article
inko process --project reviews/article --fetch --model VISION_MODEL --extract-only
```

Your agent uses `inko revise` to prepare a diff and `inko apply` after approval, then rebuilds the
PDF with your document's usual tools. Without a source file, you still get an annotation report.
The [document-review guide](src/inko/guides/GUIDE.md#review-an-existing-pdf-and-edit-its-source)
covers edit plans, uncertain marks, portable context, and changed source versions.

## Two ways to ask for help

Write ordinary notes anywhere in the writing area. They are transcribed even if you don’t add any AI requests. When you want help, draw either:

- **One command box:** write a complete request such as **AI: Research history of pennies** inside a single box.
- **Two stacked boxes:** put **AI: Visualize this** in the upper box and an equation in the lower box. The boxes touch, sharing a border. The lower box can hold text, math, a drawing, or a rough outline of the output you want.

Start every instruction with **AI:** and keep each request separate. Use ordinary language; there is no fixed menu of commands. Unboxed notes provide background, while the lower box supplies context for its instruction.

The printed header reminds you of both forms. This is the top of a full page; the torn edge indicates that the writing area continues below. The left QR is a demo here; your final PDF gets a live submission link. The right QR identifies the page and is labeled **Do not scan**.

[![Top of a printed notebook page, with a demo submission QR, a standalone AI command, stacked instruction and context boxes, and a separate page identifier.](docs/examples/notebook-pdf-header-framed.png)](docs/examples/notebook-pdf-header.png)

### What can you do with two boxes?

Use the same structure every time: **the top box says what to do; the bottom box holds what to
work with.** Draw them stacked, sharing a border. These are examples to adapt, not special
commands to memorize.

| Use it for | Top box: your instruction | Bottom box: your content |
| --- | --- | --- |
| Understanding | **AI: Explain this simply, with an example** | A difficult passage or equation |
| Checking your work | **AI: Check each step and explain the first mistake** | Your calculation or derivation |
| Visualizing | **AI: Visualize this** | An integral, a process, data, or a rough sketch |
| Studying | **AI: Make five practice questions; put answers at the end** | Class or seminar notes |
| Testing an idea | **AI: Critique this—focus on the weakest assumption** | An argument, hypothesis, or proposal |
| Researching | **AI: Find evidence for and against this; cite your sources** | A claim or research question |
| Writing | **AI: Make this clearer while keeping my voice** | A rough paragraph |
| Translating | **AI: Translate this into French; explain any tricky phrases** | Text you've written or copied |
| Planning | **AI: Turn this into a practical plan** | A goal, constraints, and rough ideas |
| Making decisions | **AI: Compare these options against my priorities** | Alternatives and what matters to you |
| Organizing | **AI: Extract decisions, open questions, and next actions** | Meeting notes |
| Connecting ideas | **AI: Connect this to my earlier notes on this topic** | A new observation, with the relevant page or topic named |

Put preferences in the top box too: “Keep it under 100 words,” “Give me hints before the answer,”
or “Make a diagram and explain it.” The bottom box can contain handwriting, math, drawings, or
a mixture. You can box something you've already written and add the instruction box above it.

After you upload and return to your agent, it works through the requests using the tools and
context available to it. For connections to earlier notes, keep those notes in the project or
give the agent their FileTree. Your transcribed content and the AI's responses remain distinct
in the finished notebook.

## From paper back to your agent

1. **Scan the left “Scan to complete” QR** with your phone. It opens your personal submission form.
2. **Upload and submit a full-page photo or a PDF batch.** Include all four corners and both codes. Photograph each written side separately; the QR scan itself does not upload the page.
3. **Return to the same coding-agent conversation and say “I’ve uploaded my pages. Please process them.”** The agent fetches the uploads, uses a vision-capable model to read handwriting and drawings, fulfills your boxed requests, and gives you the finished notebook.

Deployment enables an email to the notebook’s Expected Parrot account owner after each submission, with a reminder to return to the agent. Survey email requires EP account approval; if setup cannot enable it, the agent tells you. You can still upload and request processing without waiting for email.

The upload page receives your files; your agent produces and shows the finished notes back in the conversation. You do not need to wait on the upload page or run any commands yourself.

You can submit a few pages at a time and return to the same link for later batches. Keep the personal link private. These upload and photography instructions also appear at the foot of every printed page.

<details>
<summary>See the printed footer</summary>

![Notebook PDF footer with upload, photography, and printing instructions.](docs/examples/notebook-pdf-footer.png)

</details>

## From handwriting to a finished notebook

John printed 12 lined pages, wrote about a family trip to Germany, and added two requests. This is his **actual handwriting**, shared with permission—not a recreated illustration.

![John’s handwritten trip notes, boxed lodge question, and boxed map request with a rough sketch.](docs/examples/john-germany-handwriting.png)

His background notes established flights through Frankfurt, Mannheim on June 28, and possible visits to Friedberg, the Alps, and Vienna. He asked:

> AI: Is Ritzau alm still open? How much a night?
>
> AI: Map of Germany w/ annotated trip

After John uploaded the page and asked for processing, the agent read the notes and researched the lodge’s official website. The answer included sources and distinguished advertised prices from availability for his dates.

For the second request, it generated this **map and itinerary**, keeping Mannheim on June 28 fixed. It treated Vienna as optional; other dates were illustrative.

The agent also paused over an ambiguous place name before drawing the route:

> **Agent:** Which Friedberg do you mean?
>
> **John:** Friedberg, Hesse (near Frankfurt).

The agent’s question is shortened here; John’s reply is verbatim. That clarification became a constraint for the map, rather than a guess hidden in the result.

![AI-generated map of John’s Frankfurt, Friedberg, Alps, and Mannheim route, with Vienna as an optional detour.](docs/examples/germany-trip-map.png)

**[Read the complete result](https://www.expectedparrot.com/content/johnjhorton/johns-germany-notebook-html)** to see the transcriptions, sourced answers, map, and expandable handwriting together. This is a historical example processed on December 15, 2026; its travel information has not been refreshed for this README.

## What would you write?

| Your notebook | Put this in the instruction box | Your agent can return |
| --- | --- | --- |
| Class notes | **AI: Turn this into five study questions.** | Questions and explanations grounded in your notes. |
| A seminar | **AI: What assumptions does this argument need?** | A critique and questions to follow up on. |
| A trip | **AI: Make a map of this route.** | An annotated map with fixed stops and optional detours. |
| A draft | **AI: Make this paragraph clearer.** | A rewrite alongside your original wording. |
| Language practice | **AI: Translate this to French and explain the idioms.** | A translation with notes on difficult parts. |
| An idea or sketch | **AI: Critique this design.** | Feedback using both the drawing and text. |

The agent uses its available tools to research current facts or create illustrations. Requests involving “this” belong above the specific passage or drawing you want it to use.

## Keep the series going

A notebook is a continuing series. Print a batch, write, upload, then ask your agent:

```text
Give me the next 12 pages of this notebook, with the same upload link.
```

The next batch continues the page numbers and uses the same personal link. A new scan of an existing page is a revision; new printed pages add to the series. Ask for more pages instead of photocopying an old page for different notes.

## Take your notebook to another agent

Inko also makes a **portable bundle of text and images**, called an EDSL FileTree. It keeps transcriptions, requests, AI responses, sources, handwriting crops, and generated illustrations together. Personal upload links and full-page images containing their QR codes are excluded.

**[Get John’s public example bundle](https://www.expectedparrot.com/content/johnjhorton/johns-germany-notebook)** to use the trip notes as context for another agent. For your own notebook, ask your coding agent:

```text
Prepare this notebook’s context.ep for Claude Code. Read the notes and look at the images, then help me with this request: suggest a less rushed trip, keeping Mannheim on June 28 fixed. Distinguish my handwritten constraints from earlier AI suggestions.
```

The agent unpacks the bundle into ordinary Markdown and images. The Claude web app does not directly open `.ep` files; use the unpacked files with tools that accept those formats.

<details>
<summary>Retrieve the example or use a FileTree with an EDSL model</summary>

With EDSL installed and signed in (`ep auth login`):

```sh
ep clone johnjhorton/johns-germany-notebook --path johns-germany-notebook.ep
ep file-trees materialize johns-germany-notebook.ep -o germany-example
```

For your own notebook:

```sh
inko context --project notebooks/mine
ep file-trees materialize notebooks/mine/notebook/context.ep -o context-for-claude
```

For a Claude model through EDSL, load the FileTree into a Scenario and reference `{{ files }}` in the question. EDSL expands the text and attaches the images. Choose an available vision-capable model. The same package works with other compatible vision models.

</details>

## Where your notes go

The submission form stores your uploads on Expected Parrot. Processing sends page images to the selected vision model through EDSL; your coding agent may also use its research and image tools to fulfill requests. The working project and generated reading copies are saved on the computer running the agent. This is not an entirely local workflow.

Transcriptions and AI responses remain separately labeled, with the original handwriting available for comparison. Sharing or publishing the resulting notebook is a separate action. John explicitly authorized the public example above.

## For agents and developers

The [Harbor evaluation suite](evals/harbor/README.md) tests coding agents in fresh Docker environments, including draft approval, uploaded-page processing, clarification, and recovery.

The [agent guide](src/inko/guides/GUIDE.md), also available through `inko guide`, covers the complete workflow. EDSL is the library Inko uses for model jobs and portable files; Expected Parrot hosts the reusable upload form, called a Humanize survey.

<details>
<summary>Installation and CLI reference</summary>

Use Python 3.12 in an isolated environment:

```sh
git clone https://github.com/expectedparrot/inko.git
cd inko
python -m pip install -e '.[heic]'
ep auth login
inko guide
```

The distribution is `expectedparrot-inko`; the command and Python module are `inko`. The package pins a FileTree-capable EDSL source revision until those features are in a release.

```sh
inko create --project notebooks/mine --title "My notebook" --pages 12 --style lined
inko deploy --project notebooks/mine
inko extend --project notebooks/mine --pages 12
inko process --project notebooks/mine --fetch --model VISION_MODEL --extract-only
inko respond --project notebooks/mine --page 1 --request 1 --text-file answer.md --image map.png --note "Sources and checks"
inko render --project notebooks/mine
inko context --project notebooks/mine
```

Replace `VISION_MODEL` with an available model that accepts images. Use `--extract-only` when the agent will research or illustrate requests, then save its work with `respond`. Omit `--extract-only` for simple text transformations handled directly by EDSL jobs. `--image` is optional.

Other commands: `print`, `fetch`, `status`, and `commands`. Every command returns a JSON envelope; `--help` describes the arguments. Inko does not install a background worker. The native `survey.ep` is saved before paper conversion. Existing BubbleSheet notebooks remain readable; Inko itself has no BubbleSheet dependency.

```sh
python -m unittest discover -s tests -v
python -m pip wheel --no-deps .
```

</details>
