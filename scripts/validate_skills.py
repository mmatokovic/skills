"""Validate the repository's Agent Skills and Claude marketplace wiring."""

import json
import re
from collections import Counter
from pathlib import Path

import yaml


NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
FRONTMATTER = re.compile(r"\A---\s*\n(.*?)\n---[ \t]*(?:\n|\Z)", re.DOTALL)


def skill_errors(skill_dir: Path) -> list[str]:
    path = skill_dir / "SKILL.md"
    if not path.is_file():
        return ["missing SKILL.md"]

    match = FRONTMATTER.match(path.read_text(encoding="utf-8"))
    if not match:
        return ["missing YAML front matter"]
    try:
        metadata = yaml.safe_load(match[1])
    except yaml.YAMLError:
        return ["invalid YAML front matter"]
    if not isinstance(metadata, dict):
        return ["front matter must be a mapping"]

    name = metadata.get("name")
    description = metadata.get("description")
    errors = []
    if not isinstance(name, str) or len(name) > 64 or not NAME.fullmatch(name):
        errors.append("name must be 1–64 lowercase letters, digits or single hyphens")
    elif name != skill_dir.name:
        errors.append("name must match its directory")
    if not isinstance(description, str) or not description.strip() or len(description) > 1024:
        errors.append("description must be a non-empty string of at most 1024 characters")
    return errors


def manifest_path(root: Path, value: object) -> Path | None:
    if not isinstance(value, str) or not value.startswith("./") or "\\" in value:
        return None
    absolute = (root / value).resolve()
    return absolute if absolute.is_relative_to(root) else None


def marketplace_errors(root: Path, skill_dirs: set[Path]) -> list[str]:
    catalog_path = root / ".claude-plugin/marketplace.json"
    try:
        catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return ["marketplace: missing or invalid marketplace.json"]
    plugins = catalog.get("plugins") if isinstance(catalog, dict) else None
    if not isinstance(plugins, list) or not plugins:
        return ["marketplace: expected a non-empty plugins array"]

    errors = []
    plugin_names: set[str] = set()
    skill_counts: Counter[Path] = Counter()
    for plugin in plugins:
        name = plugin.get("name") if isinstance(plugin, dict) else None
        if not isinstance(name, str) or not NAME.fullmatch(name):
            errors.append("marketplace: invalid plugin name")
            continue
        if name in plugin_names:
            errors.append(f"{name}: duplicate plugin name")
        plugin_names.add(name)

        source = manifest_path(root, plugin.get("source"))
        if source is None or not source.is_dir():
            errors.append(f"{name}: source must be an existing repository directory")
            continue
        if source != root and not (source / ".claude-plugin/plugin.json").is_file():
            errors.append(f"{name}: missing .claude-plugin/plugin.json in source")
        skills = plugin.get("skills", [])
        if not isinstance(skills, list) or (source == root and not skills):
            errors.append(f"{name}: root plugins must explicitly list their skills")
            continue
        for value in skills:
            path = manifest_path(source, value)
            if path not in skill_dirs:
                errors.append(f"{name}: skill path does not match a skill directory: {value!r}")
            else:
                skill_counts[path] += 1

    for skill in sorted(skill_dirs):
        if not skill_counts[skill]:
            errors.append(f"{skill.name}: not listed in marketplace")
        elif skill_counts[skill] > 1:
            errors.append(f"{skill.name}: listed more than once in marketplace")
    return errors


def validate(root: Path) -> list[str]:
    root = root.resolve()
    skill_dirs = {path for path in (root / "skills").glob("*") if path.is_dir()}
    if not skill_dirs:
        return ["no skill directories found"]
    errors = [
        f"{directory.name}: {error}"
        for directory in sorted(skill_dirs)
        for error in skill_errors(directory)
    ]
    return errors + marketplace_errors(root, skill_dirs)


def main() -> int:
    errors = validate(Path(__file__).resolve().parents[1])
    for error in errors:
        print(error)
    if errors:
        return 1
    print("Agent Skills and marketplace wiring validated.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
