"""One personal notebook per project folder, with durable page and response history."""
import json
from pathlib import Path
from .envelope import InkoError, EXIT_NOT_FOUND
class Project:
    def __init__(self, root):
        self.root = Path(root)

    def path(self, *parts):
        return self.root.joinpath(*parts)

    def load(self, *parts, default=None, required=None):
        p = self.path(*parts)
        if not p.exists():
            if required:
                raise InkoError("NOT_READY", f"{p} does not exist yet", suggestion=required, exit_code=EXIT_NOT_FOUND)
            return default
        return json.loads(p.read_text(encoding="utf-8"))

    def save(self, data, *parts):
        p = self.path(*parts)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(data, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
        return str(p)

    @property
    def meta(self):
        return self.load("project.json", default={})

    def update_meta(self, **kw):
        meta = self.meta
        meta.update(kw)
        self.save(meta, "project.json")
        return meta

    def layout(self):
        return self.load("sheets", "layout.json", required="Run: inko create --project NEW_DIR")

    def status(self):
        from .notebook import status
        layout = self.load("sheets", "layout.json")
        if not layout:
            return {"project": str(self.root), "next_steps": ["inko create --project NEW_DIR"]}
        return status(self, layout)
