<img align="right" src="docs/logo-friendly.png" width="240" alt="Inko's curious Expected Parrot writing in a notebook">

# Inko

**Write on paper. Put your AI collaborator in the margin.**

<br clear="all">

![How Inko works. 1. Define a notebook in conversation with your agent. 2. Print your pages. 3. Write ordinary notes, ask AI to visualize a boxed integral, and ask it to explain a boxed claim more fully. 4. Scan the sheet's submission QR code to open your personal link. 5. Beautiful, shareable notes with a shaded graph and an explanation distinguishing height from area.](docs/how-it-works.png)

[Expected Parrot](https://www.expectedparrot.com/)'s Inko turns a printed notebook into a way to work with your coding agent. Take notes, sketch an idea, or plan a trip. Draw a box beginning **AI:** when you want help. Upload a photo, and your agent reads the page, researches your questions, and turns your requests into answers, maps, translations, or study material.

Your handwriting stays yours. AI responses appear separately in a readable **HTML notebook**, with **PDF and Markdown** exports. The whole notebook also travels as an **EDSL FileTree**, ready to become context for Claude or another model.

[Start with your agent](#start-with-your-coding-agent) · [John's Germany notebook](#how-it-works-johns-germany-notebook) · [Things to try](#what-would-you-write) · [Use it with Claude](#take-your-notebook-to-another-model) · [Agent guide](src/inko/guides/GUIDE.md)

## Start with your coding agent

Open Codex, Claude Code, or another coding agent that can run commands. Copy this single-line prompt into its chat. Your agent uses the `inko` CLI to guide you through installation, sign-in, notebook choices, and your printable PDF.

```text
Set up Inko from https://github.com/expectedparrot/inko using my GitHub access. Install it with HEIC support in an isolated Python 3.12 environment, including its declared EDSL dependency (https://github.com/expectedparrot/edsl). Verify `ep --help` and `inko --help`, then read `inko guide` and follow it. Run `ep auth login` and guide me through browser sign-in to obtain and store my Expected Parrot API key locally. Use the `inko` CLI to guide me through creating a notebook: ask for its title, owner label, lined/gridded/blank pages, paper size, page count, and single-sided or duplex printing; offer 12 lined letter pages as a starting point. Use `inko create` to show me a marked draft for feedback, then `inko deploy` to create my reusable Humanize upload link and give me one final PDF with the live "Scan to complete" QR. When I ask to process uploads, use `inko process` with a vision-capable EDSL model, follow the guide to fulfill my handwritten AI requests, research current facts and create illustrations where needed, and use `inko respond` to save those results. Show me the HTML notebook and link the PDF, Markdown, and portable FileTree. Use `inko extend` when I need more paper and `inko context` when I want to bring my notes to another agent.
```

**Then write normally.** Put a standalone command in one box—**AI: Research history of pennies**—or stack an instruction box directly above a box of context, such as an equation or passage. The page header shows both forms. The rest of the page is yours. Choose lined, gridded, or blank paper, letter or A4.

## How it works: John's Germany notebook

John asked for **12 lined pages** with a live upload link. He printed the notebook, wrote about a family trip, and added two requests. These are selected excerpts from the first real page and its responses, shared with his permission.

**[Get the public FileTree: John's Germany Notebook — An Inko Example](https://www.expectedparrot.com/content/johnjhorton/johns-germany-notebook).** It packages the original handwriting, transcribed notes, sourced AI responses, and generated map for your own agent. The personal upload link is excluded.

With EDSL installed and signed in (`ep auth login`), your agent can retrieve it with:

```sh
ep clone johnjhorton/johns-germany-notebook --path johns-germany-notebook.ep
ep file-trees materialize johns-germany-notebook.ep -o germany-example
```

Here is the **top of a notebook page**, shown with a torn lower edge to indicate that the writing area continues. The printed reminder shows a standalone command and a command with context. The left QR is a labeled demonstration code; your printed notebook gets its personal “Scan to complete” link. The code on the right identifies the notebook and page. Click the image to see the source screenshot.

[![The top of John's Notebook with ruled writing space and a torn lower edge. A demo submission QR sits on the left. The instructions show one box containing “AI: Research history of pennies” and stacked “AI: Critique this” and “Input / context” boxes. The notebook/page identifier on the right is labeled “Do not scan.”](docs/examples/notebook-pdf-header-framed.png)](docs/examples/notebook-pdf-header.png)

### 1. Put the background on paper

**John's actual handwriting**, including the freehand boxes and rough map, looked like this. This is the saved writing-area crop from his uploaded page, not a recreated example.

![John's handwritten Germany trip notes: flights through Frankfurt, Mannheim on June 28, Friedberg and the Alps, a boxed Ritzau Alm question, and a boxed request for a map with a rough outline and Day 1 and Day 2 blanks.](docs/examples/john-germany-handwriting.png)

The notes described flights in and out of Frankfurt and a fixed stop in Mannheim on June 28. One line read:

> We'd like to visit Friedberg + Alps. Maybe Vienna.

Ordinary notes give the agent context. You don't need to turn the whole page into a prompt.

### 2. Box the places where you want help

John's first instruction was:

> AI: Is Ritzau alm still open? How much a night?

The second was:

> AI: Map of Germany w/ annotated trip

Under the second instruction, he sketched a rough map and spaces for “Day 1” and “Day 2.” The lower box can contain writing, a drawing, or an output sketch. John used the original paired-box format, including an empty context panel for the lodge question. Inko also accepts a standalone **AI:** command in a single box; use stacked boxes when you want to supply specific context.

### 3. Upload the page and ask your agent to process it

Scan **“Scan to complete”** with your phone and upload a photo or PDF. The same personal link accepts later batches, so you can use a few pages at a time. Include all four corners and both codes; the second QR is a page identifier, not another upload link.

A vision-capable LLM reads the handwriting, drawings, and freehand boxes. The printed corner markers straighten the photo, and the identifier puts it in the right notebook and page.

The PDF also prints the upload and photography instructions at the foot of every page:

![Screenshot of the notebook PDF footer: upload a photo or PDF using the left QR, return to the same link for more pages, keep all four corners and both codes visible, keep the upload link private, print at actual size, and photograph pages flat without glare.](docs/examples/notebook-pdf-footer.png)

### 4. Get something useful back

For the lodge question, the agent checked Ritzau Alm's official website and returned a sourced answer. An excerpt from the December 15, 2026 response:

> Shared room (5–8 beds): €52. Double room with private shower/WC: €60. Zirben four-bed room: €65.

Those were advertised starting prices per person per night, including breakfast and taxes; a one-night stay added €7. The response linked the room pages and distinguished published rates from availability for John's dates. These figures document the example, rather than a current booking quote. [Official room information](https://www.ritzau-alm.com/zimmer/)

For the second request, the agent made an **annotated map and itinerary**. It kept Mannheim on June 28 fixed, confirmed that John meant Friedberg in Hesse, and showed Vienna as optional. Other dates were explicitly illustrative.

![An AI-generated map of John's proposed Frankfurt, Friedberg, Alps and Mannheim loop, with Vienna shown as an optional detour.](docs/examples/germany-trip-map.png)

The result becomes part of the notebook: **your words in serif type, AI responses in blue monospace**, and the original handwritten page behind “View handwritten page.” Open the HTML reading copy in a browser, print the PDF, or use the Markdown in another tool.

## What would you write?

| Your notebook | Put this in the instruction box | Your agent can return |
| --- | --- | --- |
| Class notes | **AI: Turn this into five study questions.** | Questions and explanations grounded in your notes. |
| A seminar | **AI: What assumptions does this argument need?** | A critique and questions to follow up on. |
| A trip | **AI: Make a map of this route.** | An annotated map with fixed stops and optional detours. |
| A draft | **AI: Make this paragraph clearer.** | A rewrite alongside your original wording. |
| Language practice | **AI: Translate this to French and explain the idioms.** | A translation with notes on the difficult parts. |
| An idea or sketch | **AI: Critique this design.** | Feedback that uses the drawing as well as the text. |

There is no fixed menu of verbs. The box holds an ordinary request to your agent. Current facts need research; a request for a map should produce a map.

## Keep the series going

A notebook is a continuing series, not “1 of 12.” Print a batch, write, upload, then ask your agent for more paper. The next batch picks up at the next page number and uses the same notebook identity and personal upload link. You don't need a new deployment.

```text
Give me the next 12 pages of this notebook, with the same upload link.
```

A new scan of an existing page is a revision; new printed pages add to the series. Earlier scans and responses remain available. Completed extraction and responses are cached, so interrupted work can resume.

## Take your notebook to another model

Your notes and everything the agent makes can become context for the next conversation. Inko produces **`notebook/context.ep`**, an EDSL FileTree containing the current transcriptions, requests, AI responses, source references, handwriting images, and generated illustrations. Text and image files stay together. Personal upload links and QR-bearing page images stay out of the package.

For **Claude Code**, ask your agent:

```text
Materialize this notebook's context.ep with EDSL FileTree. Read the notes and
look at the images. Use them as background for this new request: critique the
trip plan and suggest a less rushed version, keeping Mannheim on June 28 fixed.
Distinguish my handwritten constraints from earlier AI suggestions.
```

For a **Claude model through EDSL**, load the FileTree into a Scenario and reference `{{ files }}` in the question. EDSL expands the text and attaches the images. Your agent chooses an available vision-capable Claude model and previews the prompt before running it. The same package can be used with other compatible vision models.

The FileTree is a portable context format, not a claim that the Claude web app directly opens `.ep` files. Materialize it to get ordinary Markdown and images for other tools.

## For agents and developers

The [agent guide](src/inko/guides/GUIDE.md) covers the complete workflow. `inko guide` includes it in every installation.

<details>
<summary>Installation and CLI reference</summary>

```sh
git clone https://github.com/expectedparrot/inko.git
cd inko
python -m pip install -e '.[heic]'
inko guide
```

The repository is currently private; use a GitHub account with access. The distribution is `expectedparrot-inko`; the command and Python module are `inko`. Authenticate to Expected Parrot with `ep auth login`, an environment variable, or a local `.env`. The package pins a FileTree-capable EDSL source revision until those features are in a release.

```sh
inko create --project notebooks/mine --title "My notebook" --pages 12 --style lined
inko deploy --project notebooks/mine
inko extend --project notebooks/mine --pages 12
inko process --project notebooks/mine --fetch --model VISION_MODEL --extract-only
inko respond --project notebooks/mine --page 1 --request 1 --text-file answer.md --image map.png --note "Sources and checks"
inko render --project notebooks/mine
inko context --project notebooks/mine
```

Use an available vision model in place of `VISION_MODEL`. Start with `--extract-only` when the agent will research or illustrate requests; omit it for simple text transformations handled directly by EDSL jobs. `--image` is optional.

```sh
ep file-trees materialize notebooks/mine/notebook/context.ep -o context-for-claude
```

Other commands: `print`, `fetch`, `status`, and `commands`. Every command returns a JSON envelope; `--help` describes the arguments.

Processing happens when the agent runs it; Inko does not install a background worker. EP access and normal model usage are required. The native `survey.ep` is saved before paper conversion. Existing BubbleSheet notebooks remain readable; Inko itself has no BubbleSheet dependency.

```sh
python -m unittest discover -s tests -v
python -m pip wheel --no-deps .
```

</details>
