#!/usr/bin/env python3
"""Check a pstack package and maintain its skill catalog."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
from urllib.parse import unquote

SCHEMA = "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
MARKETPLACE = Path(".agents/plugins/marketplace.json")
CATALOG = Path("docs/skills.md")
CONTRACT = Path("tools/compatibility.json")
POLICY = "policy:\n  allow_implicit_invocation: false\n"
SKILL = re.compile(r'\A---\nname: ([a-z0-9][a-z0-9-]*)\ndescription: ("[^\n]+")\n---\n\n')
MD_LINK = re.compile(r"\]\(([^\s)]+)\)")
MD_PARENT_PATH = re.compile(r"(?<![\w./])((?:\.\./)+[a-zA-Z0-9_./-]+)")
TS_IMPORT = re.compile(r"""(?:\bfrom\s+|\bimport\s+|\bimport\(\s*)["']([^"']+)["']""")
VERSION = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")
IGNORED = {".git", ".DS_Store", "__pycache__"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def local_target(root, owner, value):
    path, _, fragment = value.partition("#")
    path = unquote(path)
    require(not Path(path).is_absolute() and ":" not in path and "\\" not in path, f"{owner}: external path {value}")
    target = (owner.parent / path).resolve() if path else owner
    require(target.is_relative_to(root) and target.exists(), f"{owner}: missing local target {value}")
    if fragment and target.suffix == ".md":
        headings = re.findall(r"^#{1,6} (.+)$", target.read_text(), re.MULTILINE)
        anchors = {re.sub(r"[^\w -]", "", heading.lower()).replace(" ", "-") for heading in headings}
        require(fragment in anchors, f"{owner}: missing anchor {value}")
    return target


def skill_inventory(root):
    inventory = {}
    for skill in sorted((root / "skills").glob("*/SKILL.md")):
        match = SKILL.match(skill.read_text())
        require(match is not None, f"{skill}: expected name and quoted description in frontmatter")
        name, description = match.groups()
        require(name == skill.parent.name, f"{skill}: name must match its directory")
        description = json.loads(description)
        require(0 < len(description) <= 256, f"{skill}: description is empty or too long")
        policy = skill.parent / "agents/openai.yaml"
        if policy.exists():
            require(policy.read_text() == POLICY, f"{policy}: expected explicit-invocation policy")
        inventory[name] = (description, policy.exists())
    require(inventory, "No skills found")
    return inventory


def catalog_text(inventory):
    lines = [
        "# Skill catalog",
        "",
        "Choose a skill in the picker. Skills marked Explicit require a direct selection.",
        "",
        "| Skill | Use it to | Invocation |",
        "| --- | --- | --- |",
    ]
    for name, (description, explicit) in inventory.items():
        description = description.replace("|", r"\|")
        mode = "Explicit" if explicit else "Explicit or suggested"
        lines.append(f"| [{name}](../skills/{name}/SKILL.md) | {description} | {mode} |")
    return "\n".join(lines) + "\n"


def validate(root, write_catalog=False):
    root = root.resolve()
    for path in root.rglob("*"):
        require(not path.is_symlink() and path.name not in IGNORED, f"Unexpected package item: {path}")
    manifest_path = root / "plugin.json"
    manifest = json.loads(manifest_path.read_text())
    require(manifest["$schema"] == SCHEMA, "Unexpected manifest schema")
    require(manifest["name"] == "pstack" and VERSION.fullmatch(manifest["version"]), "Invalid package identity")
    require(manifest["license"] == "MIT", "Manifest must declare MIT")
    contract = json.loads((root / CONTRACT).read_text())
    require(contract["schema_version"] == 1, "Unexpected compatibility baseline")
    checksum = hashlib.sha256((root / "LICENSE").read_bytes()).hexdigest()
    require(checksum == contract["license_sha256"], "The complete MIT license and copyright text must be preserved")
    require(not (root / ".codex-plugin").exists(), "Keep one canonical manifest")
    extension = manifest["extensions"]["com.openai"]
    onboarding = extension["onboardingSkill"]
    expected_onboarding = root / "skills/setup-pstack/SKILL.md"
    require(local_target(root, manifest_path, onboarding) == expected_onboarding,
            "Unexpected onboarding skill")
    require(set(extension) == {"onboardingSkill", "interface"}, "Unexpected runtime declarations")
    for key in ("logo", "composerIcon"):
        icon = local_target(root, manifest_path, extension["interface"][key])
        require(icon.is_file(), f"Plugin interface {key} must be a local file")

    marketplace = json.loads((root / MARKETPLACE).read_text())
    entries = marketplace["plugins"]
    require(marketplace["name"] == "pstack-local" and len(entries) == 1, "Unexpected marketplace identity")
    require(entries[0]["name"] == manifest["name"] and entries[0]["source"] == {"source": "local", "path": "./"},
            "Marketplace must resolve this package root")

    inventory = skill_inventory(root)
    stable = contract["required_skills"]
    require(isinstance(stable, list) and all(isinstance(name, str) for name in stable), "Invalid skill baseline")
    require(len(stable) == len(set(stable)) and set(stable) == set(inventory),
            f"Skill baseline differs: missing {sorted(set(stable) - set(inventory))}, "
            f"undeclared {sorted(set(inventory) - set(stable))}")
    for capability, assets in contract["required_assets"].items():
        for asset in assets:
            file = (root / asset).resolve()
            require(file.is_relative_to(root) and file.is_file(), f"{capability}: missing artifact {asset}")
    for skill in root.rglob("SKILL.md"):
        require(skill.parent.parent == root / "skills", f"Skill is outside the discovery directory: {skill}")
    text = catalog_text(inventory)
    if write_catalog:
        (root / CATALOG).write_text(text)
    require((root / CATALOG).read_text() == text, "Skill catalog is stale. Run with --write-catalog.")

    references = root / "skills/poteto-mode/references"
    for playbook, sections in contract["playbooks"].items():
        path = references / f"{playbook}.md"
        headings = re.findall(r"^## (.+)$", path.read_text(), re.MULTILINE)
        require(len(headings) == len(set(headings)), f"{path}: duplicate playbook heading")
        missing = set(sections) - set(headings)
        require(not missing, f"{path}: missing playbook sections {sorted(missing)}")
    index = references / "principles.md"
    principle_paths = {local_target(root, index, link) for link in MD_LINK.findall(index.read_text())}
    expected_principles = {root / "skills" / name / "SKILL.md" for name in inventory
                           if name.startswith("principle-")}
    require(principle_paths == expected_principles, "Poteto Mode principle index differs from the skill inventory")

    for path in root.rglob("*.md"):
        if {"test", "vendor"}.intersection(path.relative_to(root).parts):
            continue
        content = path.read_text()
        for destination in MD_LINK.findall(content):
            local_target(root, path, destination)
        # Catch relative instructions in prose and code spans as well as literal Markdown links.
        prose = MD_LINK.sub("", content)
        for destination in MD_PARENT_PATH.findall(prose):
            local_target(root, path, destination.rstrip("."))
    for path in (root / "skills").rglob("*"):
        if path.suffix not in {".ts", ".mjs"}:
            continue
        test_only = path.name.endswith(".test.ts")
        for specifier in TS_IMPORT.findall(path.read_text()):
            if specifier.startswith("node:") or (test_only and specifier in {"bun:test", "fast-check"}):
                continue
            require(specifier.startswith("."), f"{path}: non-local module {specifier}")
            local_target(root, path, specifier)
    for launch in ("statechart", "watch-pr"):
        matches = list((root / "skills").rglob(launch))
        require(any(path.is_file() and os.access(path, os.X_OK) for path in matches),
                f"{launch} launcher must be executable")
    return manifest["version"], inventory


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-catalog", action="store_true")
    args = parser.parse_args()
    try:
        version, inventory = validate(Path(__file__).resolve().parents[1], args.write_catalog)
    except (KeyError, OSError, ValueError) as error:
        parser.exit(1, f"Package check failed: {error}\n")
    print(f"pstack {version}: {len(inventory)} skills, local package paths and MIT declaration verified")


if __name__ == "__main__":
    main()
