"""Reusable personal Expected Parrot Humanize uploads."""
import re
import shutil
from pathlib import Path
from .envelope import InkoError, EXIT_AUTH, EXIT_REMOTE, EXIT_VALIDATION
def _edsl():
    try:
        import edsl
        return edsl
    except ImportError:
        raise InkoError("DEPENDENCY_ERROR", "the edsl package is not installed",
                          suggestion="pip install edsl", exit_code=EXIT_VALIDATION)

def _remote(fn, what):
    try:
        return fn()
    except InkoError:
        raise
    except Exception as e:  # network, auth, server-side validation
        text = str(e)
        auth = any(w in text.lower() for w in ("api key", "unauthorized", "401", "403", "forbidden"))
        raise InkoError("AUTH_ERROR" if auth else "REMOTE_ERROR", f"{what} failed: {text}",
                          suggestion="Check EXPECTED_PARROT_API_KEY and the network connection, then retry. "
                                     "Nothing was changed locally.",
                          exit_code=EXIT_AUTH if auth else EXIT_REMOTE)

def deploy(survey_dict, agent_list_dict, name):
    edsl = _edsl()
    from edsl.coop import Coop
    survey = edsl.Survey.from_dict(survey_dict)
    agents = edsl.AgentList.from_dict(agent_list_dict) if agent_list_dict is not None else None
    details = _remote(lambda: Coop().create_human_survey(survey=survey, agent_list=agents, human_survey_name=name),
                      "creating the Humanize survey on Expected Parrot")
    details = dict(details) if isinstance(details, dict) else {"raw": str(details)}
    uuid = details.get("uuid") or details.get("human_survey_uuid")
    if not uuid:
        raise InkoError("REMOTE_ERROR", "the upload survey was created but no uuid came back",
                          details=[details], suggestion="Run: edsl humanize list   and pass the uuid to "
                                                        "inko deploy --uuid", exit_code=EXIT_REMOTE)
    return uuid, details

def export_links(uuid, csv_path):
    """Writes one personal link per student to csv_path. The links are credentials: never print them."""
    from edsl.coop import Coop
    Path(csv_path).parent.mkdir(parents=True, exist_ok=True)
    _remote(lambda: Coop().get_human_survey_respondent_links(uuid, save_path=str(csv_path)),
            "exporting the personal survey links")
    return str(csv_path)

def enable_resubmission(uuid):
    """Notebook owners return to the same personal upload link across sessions."""
    from edsl.coop import Coop
    result = _remote(lambda: Coop().patch_human_survey_agent_list(uuid, allow_resubmit=True),
                     "enabling repeat notebook uploads")
    if result.get("allow_resubmit") is not True:
        raise InkoError("REMOTE_ERROR", "Humanize did not confirm repeat notebook uploads.", exit_code=EXIT_REMOTE)
    return result

OWNER_ALERT_NAME = "Inko: new notebook pages"
OWNER_ALERT_EVENT = "human_survey.response_submitted"


def enable_owner_notifications(uuid):
    """Ensure one owner email callback, including when deployment is resumed."""
    from edsl.coop import Coop, HumanSurveyNotificationHandler
    from edsl.coop.coop_humanize_notifications import InlineDeliveryTemplate, OwnerEmailRouteConfig
    if not _remote(lambda: Coop().get_humanize_email_access(), "checking owner email access"):
        raise InkoError("EMAIL_NOT_APPROVED", "Expected Parrot has not approved this account for survey email.",
                        exit_code=EXIT_AUTH)
    handler = HumanSurveyNotificationHandler(uuid)
    page, callback = 1, None
    while True:
        listing = _remote(lambda: handler.list_callbacks(page=page), "checking notebook email alerts")
        matches = [item for item in listing.get("callbacks", []) if item.get("name") == OWNER_ALERT_NAME]
        if matches:
            callback = matches[0]
            if len(matches) != 1 or callback.get("callback_type") != OWNER_ALERT_EVENT:
                raise InkoError("VALIDATION_ERROR", "The Inko email callback needs review.", exit_code=EXIT_VALIDATION)
            break
        if page >= (listing.get("total_pages") or 1):
            break
        page += 1
    if callback is None:
        route = OwnerEmailRouteConfig(
            subject="Inko: new pages uploaded - return to your agent",
            delivery_template=InlineDeliveryTemplate(html=
                "<p>New pages were submitted to {{ survey_name }}.</p>"
                "<p>Return to the coding-agent conversation that created your notebook and say:</p>"
                "<blockquote>I've uploaded my pages. Please process them.</blockquote>"
                "<p>Your agent will fetch the uploads, digitize the notes, answer your boxed AI: requests, "
                "and show you the finished notebook there. Uploading does not start processing automatically.</p>"))
        callback = _remote(lambda: handler.create_callback(
            name=OWNER_ALERT_NAME, callback_type=OWNER_ALERT_EVENT, routes=[route]), "enabling owner email alerts")
    callback_uuid = callback.get("callback_uuid")
    if not callback_uuid:
        raise InkoError("REMOTE_ERROR", "EP did not return an email callback identifier.", exit_code=EXIT_REMOTE)
    if callback.get("is_active") is not True:
        callback = _remote(lambda: handler.activate_callback(callback_uuid), "activating owner email alerts")
    if callback.get("is_active") is not True:
        raise InkoError("REMOTE_ERROR", "EP did not confirm that owner email alerts are active.", exit_code=EXIT_REMOTE)
    return {"status": "enabled", "callback_uuid": callback_uuid}

def fetch(uuid):
    from edsl.coop import Coop
    rows = _remote(lambda: Coop().get_human_survey_responses(uuid), "fetching Humanize responses")
    return rows or []

def _responses(rows):
    """Use the same response numbers for photo manifests and follow-up answers."""
    for i, row in enumerate(rows, 1):
        try:
            answers = dict(row["answer"])
        except Exception:
            answers = dict(row) if hasattr(row, "keys") else {}
        try:
            traits = dict(row["agent"].traits)
        except Exception:
            agent = row.get("agent", {}) if hasattr(row, "get") else {}
            traits = agent.get("traits", agent) if isinstance(agent, dict) else {}
        yield i, str(traits.get("student_id", "")) or None, answers

def save_uploads(rows, uploads_dir):
    """Save answer page photos and return the file manifest and download warnings."""
    uploads = Path(uploads_dir)
    uploads.mkdir(parents=True, exist_ok=True)
    manifest, warnings = {}, []
    for i, sid, answers in _responses(rows):
        for qname, value in answers.items():
            if not re.fullmatch(r"page_[1-9]\d*", str(qname)) or value is None:
                continue
            files = value if isinstance(value, list) else [value]
            for j, file in enumerate(files, 1):
                try:
                    if isinstance(file, dict) and file.get("gcs_path"):
                        file = _edsl().FileStore.from_file_upload_answer(file)
                    suffix = str(getattr(file, "suffix", "") or "jpg").lstrip(".").lower()
                    if not re.fullmatch("[a-z0-9]+", suffix):
                        raise ValueError("invalid extension")
                    label = re.sub(r"[^\w.-]", "_", sid or "unknown")
                    part = f"_{j:03d}" if len(files) > 1 else ""
                    name = f"{i:04d}_{label}_{qname}{part}.{suffix}"
                    dest = uploads / name
                    if hasattr(file, "write"):
                        file.write(str(dest))
                    elif hasattr(file, "path"):
                        shutil.copy(file.path, dest)
                    else:
                        raise TypeError("unexpected upload type")
                except Exception as e:
                    # Download exceptions can include signed URLs.
                    warnings.append(f"response {i} {qname} file {j}: could not save the upload ({type(e).__name__})")
                    continue
                manifest[name] = {"student_id": sid, "slot_page": int(str(qname).split("_")[1]), "response": i}
    return manifest, warnings
