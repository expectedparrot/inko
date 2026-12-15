"""Inko's notebook and document-review CLI. Every command returns one JSON envelope."""
import argparse
import contextlib
import csv
from importlib import resources
import os
from pathlib import Path
import sys
from urllib.parse import parse_qs, urlsplit

from . import __version__, humanize, notebook, review, revisions
from .envelope import InkoError, emit_error, emit_ok
from .project import Project


class Help(Exception):
    pass


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise InkoError("USAGE_ERROR", message, suggestion="Run: inko <command> --help", exit_code=2)

    def print_help(self, file=None):
        raise Help(self.format_help())


def personal_links(pr):
    layout = notebook.require(pr)
    deployment = pr.meta.get("humanize", {})
    uuid = deployment.get("uuid")
    path = pr.path("upload", "links.csv")
    if not uuid or not path.is_file():
        raise InkoError("NOT_READY", "Personal upload links are missing.", suggestion="Run: inko deploy", exit_code=3)
    if deployment.get("form_id") != layout["survey_id"] or not deployment.get("allow_resubmit"):
        raise InkoError("VALIDATION_ERROR", "Finish deployment for this notebook before printing.", exit_code=5)
    owners = {s["id"]: s["name"] for s in layout["students"]}
    links, tokens = {}, set()
    with path.open(newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            sid, url = row.get("student_id"), row.get("url") or ""
            try:
                parsed = urlsplit(url)
                query = parse_qs(parsed.query)
            except ValueError:
                raise InkoError("VALIDATION_ERROR", "Invalid personal upload URL.", exit_code=5)
            token = query.get("token", [])
            if (sid not in owners or sid in links or row.get("student_name") != owners[sid]
                    or parsed.scheme != "https" or parsed.netloc not in ("expectedparrot.com", "www.expectedparrot.com")
                    or parsed.path != f"/respond/human-surveys/{uuid}" or "save_response" in query
                    or len(token) != 1 or not token[0] or token[0] in tokens):
                raise InkoError("VALIDATION_ERROR", "Invalid or duplicate personal link for this notebook.", exit_code=5)
            links[sid] = url
            tokens.add(token[0])
    if links.keys() != owners.keys():
        raise InkoError("VALIDATION_ERROR", "Missing personal notebook link.", exit_code=5)
    return links


def printable(pr):
    links = personal_links(pr)
    layout = notebook.require(pr)
    pdf = pr.path("sheets", "review-submit.pdf" if "review" in layout else "notebook-submit.pdf")
    if "review" in layout:
        review.print_pdf(pr, pdf, links)
    else:
        notebook.print_pdf(layout, pdf, links)
    return {"files": {"sheets": str(pdf)}, "form_id": layout["survey_id"], "print_ready": True,
            "pages": layout["n_pages"], "next_steps": pr.status()["next_steps"]}


def deploy(args, pr):
    layout = notebook.require(pr)
    meta = pr.meta
    existing = meta.get("humanize", {}).get("uuid")
    if args.uuid:
        if args.uuid == existing and meta["humanize"].get("form_id") != layout["survey_id"]:
            raise InkoError("VALIDATION_ERROR", "The deployment belongs to another notebook.", exit_code=5)
        uuid, details = args.uuid, {"adopted": True}
    elif existing and not args.force:
        raise InkoError("ALREADY_DEPLOYED", "This notebook already has an upload survey.",
                        suggestion=f"Resume setup with inko deploy --uuid {existing}, or use inko fetch.", exit_code=5)
    else:
        if meta.get("upload_form_id") != layout["survey_id"]:
            raise InkoError("VALIDATION_ERROR", "The upload survey belongs to another notebook.", exit_code=5)
        survey = pr.load("upload", "upload_survey.json", required="Run: inko create")
        agents = pr.load("upload", "agent_list.json", required="Run: inko create")
        kind = "document review" if "review" in layout else "notebook"
        uuid, details = humanize.deploy(survey, agents, args.name or f"{layout['title']} - {kind} upload")
    pr.update_meta(humanize={"uuid": uuid, "details": details, "form_id": layout["survey_id"]})
    try:
        humanize.enable_resubmission(uuid)
    except InkoError as exc:
        raise InkoError(exc.code, "Upload survey exists, but repeat uploads could not be enabled.",
                        suggestion=f"Retry with inko deploy --project {pr.root} --uuid {uuid}.", exit_code=exc.exit_code) from exc
    pr.update_meta(humanize=dict(pr.meta["humanize"], allow_resubmit=True))
    warnings, links, printed = [], None, None
    try:
        owner_email = humanize.enable_owner_notifications(uuid)
    except InkoError as exc:
        owner_email = {"status": "unavailable", "reason": exc.code}
        warnings.append(f"Owner email alerts are not enabled: {exc.message} Uploads still work. "
                        "Return to your agent after submitting pages. "
                        f"Retry setup with inko deploy --project {pr.root} --uuid {uuid}.")
    pr.update_meta(humanize=dict(pr.meta["humanize"], owner_email=owner_email))
    try:
        links = humanize.export_links(uuid, pr.path("upload", "links.csv"))
        pr.path("upload", "links.csv").chmod(0o600)
    except InkoError:
        warnings.append(f"Personal links could not be exported. Retry with inko deploy --uuid {uuid}.")
    if links:
        printed = printable(pr)
    return {"humanize_uuid": uuid, "links_file": links, "printable": printed, "owner_email": owner_email,
            "next_steps": [f"Print {Path(printed['files']['sheets']).name}." if printed else f"Resume: inko deploy --uuid {uuid}"]}, warnings


def authenticate(pr):
    """Pin explicitly provided credentials after EDSL's dotenv loading."""
    from dotenv import dotenv_values
    key = os.environ.get("EXPECTED_PARROT_API_KEY")
    for path in (Path.cwd() / ".env", pr.path(".env")):
        if not key and path.is_file():
            key = dotenv_values(path).get("EXPECTED_PARROT_API_KEY")
    from edsl.coop import Coop
    if key:
        os.environ["EXPECTED_PARROT_API_KEY"] = key
        Coop._class_api_key = key


COMMANDS = {
    "create": "Create a lined, gridded or blank notebook and native survey.ep.",
    "review": "Review a document from its source project: build its PDF, then attach --pdf and --source. PDF-only reports also supported.",
    "revise": "Propose source edits from document annotations, with an exact diff.",
    "apply": "Apply an approved proposal to a working source, refusing changed source versions.",
    "extend": "Print the next batch in the same notebook series, using the same upload link.",
    "deploy": "Create a reusable upload endpoint, printable pages, and owner email alerts when permitted.",
    "print": "Reprint existing notebook or review pages with their live upload link.",
    "fetch": "Archive new uploads from this project's Humanize endpoint.",
    "process": "Extract scans with a vision model; optionally run text requests.",
    "respond": "Record a researched response and optional illustration.",
    "render": "Regenerate HTML, PDF and Markdown without any model calls.",
    "context": "Package notes or document review evidence as an EDSL FileTree for another model.",
    "status": "Show project progress and deployment state.",
    "guide": "Read the complete notebook and document-review agent guide.",
    "commands": "List commands and conventions.",
}


def parser():
    root = Parser(prog="inko", description="Paper notebooks and handwritten document review with your coding agent.")
    root.add_argument("--project", default=".")
    subs = root.add_subparsers(dest="command")
    for name, help in COMMANDS.items():
        sub = subs.add_parser(name, help=help)
        sub.add_argument("--project", default=argparse.SUPPRESS)
        if name in {"create", "review"}:
            sub.add_argument("--title", default="My notebook" if name == "create" else None)
            sub.add_argument("--owner", default="Personal notes")
            if name == "create":
                sub.add_argument("--pages", type=int, default=12)
                sub.add_argument("--style", choices=["lined", "gridded", "blank"], default="lined")
            else:
                sub.add_argument("--pdf", required=True, help="Complete PDF built from the current document source using its project's tools.")
                sub.add_argument("--source", help="Recommended: the UTF-8 source that produced the PDF, e.g. Markdown or LaTeX. Omit for PDF-only annotation reports. Read inko guide for the source-project workflow.")
            sub.add_argument("--paper", choices=["letter", "a4"], default="letter")
            sub.add_argument("--duplex", action="store_true")
            sub.add_argument("--deploy", action="store_true")
        elif name == "deploy":
            sub.add_argument("--uuid")
            sub.add_argument("--name")
            sub.add_argument("--force", action="store_true")
        elif name == "revise":
            group = sub.add_mutually_exclusive_group(required=True)
            group.add_argument("--model", help="Ask EDSL to propose source edits.")
            group.add_argument("--edits", help="Validate an agent-written JSON edit plan.")
        elif name == "apply":
            sub.add_argument("--proposal", required=True)
            sub.add_argument("--target", required=True, help="Working source file outside the review project.")
        elif name == "extend":
            sub.add_argument("--pages", type=int, default=12)
        elif name == "context":
            sub.add_argument("--output", help="Output .ep FileTree; defaults to notebook/context.ep.")
        elif name == "process":
            sub.add_argument("inputs", nargs="*")
            sub.add_argument("--model", required=True)
            sub.add_argument("--fetch", action="store_true")
            sub.add_argument("--extract-only", action="store_true")
        elif name == "respond":
            sub.add_argument("--page", type=int, required=True)
            sub.add_argument("--request", type=int, required=True)
            sub.add_argument("--text-file", required=True)
            sub.add_argument("--image")
            sub.add_argument("--note", required=True)
    return root


def run(args, pr):
    name = args.command
    if (name in {"deploy", "fetch", "process"} or name in {"create", "review"} and args.deploy
            or name == "revise" and args.model):
        authenticate(pr)
    if name in {"create", "review"}:
        data = (review.build(pr, args.pdf, args.source, args.title, args.owner, args.paper, args.duplex)
                if name == "review" else
                notebook.build(pr, args.title, args.owner, args.pages, args.style, args.paper, args.duplex))
        warnings = []
        if args.deploy:
            data["deployment"], warnings = deploy(argparse.Namespace(uuid=None, force=False, name=None), pr)
            if printed := data["deployment"]["printable"]:
                data.update(pdf=printed["files"]["sheets"], print_ready=True)
        return data, warnings
    if name == "revise":
        return revisions.propose(pr, model=args.model, edits_file=args.edits), []
    if name == "apply":
        return revisions.apply(pr, args.proposal, args.target), []
    if name == "deploy":
        return deploy(args, pr)
    if name == "extend":
        links = personal_links(pr) if pr.meta.get("humanize", {}).get("uuid") else None
        return notebook.extend(pr, args.pages, links), []
    if name == "context":
        if "review" in pr.layout():
            return review.export(pr, args.output), []
        from .context import export
        return export(pr, args.output), []
    if name == "print":
        return printable(pr), []
    if name == "fetch":
        return notebook.fetch(pr)
    if name == "process":
        warnings = []
        if args.fetch:
            _, warnings = notebook.fetch(pr)
        handler = review if "review" in pr.layout() else notebook
        return handler.process(pr, args.model, args.inputs, args.extract_only), warnings
    if name == "respond":
        return notebook.respond(pr, args.page, args.request, args.text_file, args.image, args.note), []
    if name == "render":
        if "review" in pr.layout():
            return review.render(pr), []
        return notebook._render(pr, notebook.require(pr), pr.load("notebook", "index.json", default={})), []
    if name == "status":
        return pr.status(), []
    if name == "guide":
        return {"instructions": resources.files("inko.guides").joinpath("GUIDE.md").read_text()}, []
    return {"version": __version__, "commands": [{"name": k, "summary": v} for k, v in COMMANDS.items()],
            "global_options": ["--project DIR"]}, []


def main(argv=None):
    output = sys.stdout
    try:
        with contextlib.redirect_stdout(sys.stderr):
            args = parser().parse_args(argv)
            data, warnings = run(args, Project(args.project))
        emit_ok(data, warnings, output)
        return 0
    except Help as help:
        emit_ok({"help": str(help)}, [], output)
        return 0
    except InkoError as exc:
        emit_error(exc, output)
        return exc.exit_code
    except Exception as exc:
        emit_error(InkoError("INTERNAL_ERROR", f"{type(exc).__name__}: {exc}",
                             suggestion="Report this command and error to Inko."), output)
        return 1


if __name__ == "__main__":
    sys.exit(main())
