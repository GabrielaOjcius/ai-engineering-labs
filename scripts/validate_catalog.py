"""Validate the machine-readable portfolio catalog using only the standard library."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

REQUIRED_FIELDS = {
    "order",
    "slug",
    "title",
    "category",
    "status",
    "featured",
    "local_path",
    "target_repository",
    "repository_url",
    "demo_url",
    "roles",
    "evidence",
    "teaching_topic",
}
ALLOWED_STATUSES = {"prototype", "local-mvp", "published", "deployed"}


def load_projects(path: Path) -> list[dict[str, Any]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, list) or not payload:
        raise ValueError("catalog must be a non-empty JSON list")
    return payload


def validate(projects: list[dict[str, Any]], *, check_local: bool, repo_root: Path) -> None:
    orders: list[int] = []
    slugs: set[str] = set()
    repositories: set[str] = set()

    for project in projects:
        missing = REQUIRED_FIELDS - project.keys()
        if missing:
            raise ValueError(f"{project.get('slug', '<unknown>')}: missing {sorted(missing)}")

        order = project["order"]
        slug = project["slug"]
        repository = project["target_repository"]
        if not isinstance(order, int) or order < 1:
            raise ValueError(f"{slug}: order must be a positive integer")
        if project["status"] not in ALLOWED_STATUSES:
            raise ValueError(f"{slug}: invalid status {project['status']!r}")
        if not project["roles"] or not project["evidence"]:
            raise ValueError(f"{slug}: roles and evidence cannot be empty")
        if slug in slugs or repository in repositories:
            raise ValueError(f"{slug}: duplicate slug or target repository")

        repository_url = project["repository_url"]
        if repository_url is not None and not repository_url.startswith("https://github.com/"):
            raise ValueError(f"{slug}: repository_url must be a GitHub HTTPS URL")

        if check_local:
            local_path = (repo_root / project["local_path"]).resolve()
            workspace_root = repo_root.parent.resolve()
            if local_path.parent != workspace_root or not local_path.is_dir():
                raise ValueError(f"{slug}: local project not found at {local_path}")

        orders.append(order)
        slugs.add(slug)
        repositories.add(repository)

    if sorted(orders) != list(range(1, len(projects) + 1)):
        raise ValueError("orders must be unique and contiguous starting at 1")
    if sum(bool(project["featured"]) for project in projects) > 6:
        raise ValueError("at most six projects may be featured")


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate AI Engineering Labs metadata")
    parser.add_argument("--check-local", action="store_true")
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parents[1]
    projects = load_projects(repo_root / "data" / "projects.json")
    validate(projects, check_local=args.check_local, repo_root=repo_root)
    print(f"catalog valid: {len(projects)} projects")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
