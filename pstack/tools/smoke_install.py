#!/usr/bin/env python3
"""Exercise discovery, installation, and local runners with a clean client profile."""

import argparse
import csv
import json
import os
from pathlib import Path
from queue import Empty, Queue
import shutil
import subprocess
import sys
import tempfile
from threading import Thread

sys.dont_write_bytecode = True
from check_package import CONTRACT, MARKETPLACE, validate

TIMEOUT = 30
PLUGIN_ID = "pstack@pstack-local"
MODEL = r"""---- MODULE Door ----
VARIABLE opened
Init == opened = FALSE
Open == /\ opened = FALSE /\ opened' = TRUE
Close == /\ opened = TRUE /\ opened' = FALSE
Next == Open \/ Close
HasBooleanState == opened \in BOOLEAN
NeverOpen == ~opened
====
"""


def check(condition, message):
    if not condition:
        raise RuntimeError(message)


def run(args, cwd, env, expected=0):
    result = subprocess.run(args, cwd=cwd, env=env, text=True, capture_output=True, timeout=TIMEOUT)
    if result.returncode != expected:
        raise RuntimeError(
            f"{args[0]} returned {result.returncode}, expected {expected}\n"
            f"{result.stdout}{result.stderr}"
        )
    return result.stdout


class Client:
    def __init__(self, cwd, env, errors):
        self.proc = subprocess.Popen(
            ["codex", "app-server", "--stdio"], cwd=cwd, env=env, text=True,
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=errors,
        )
        self.messages = Queue()
        self.next_id = 0
        self.reader = Thread(target=self.read_messages, daemon=True)
        self.reader.start()

    def read_messages(self):
        for line in self.proc.stdout:
            self.messages.put(line)
        self.messages.put(None)

    def send(self, message):
        self.proc.stdin.write(json.dumps(message) + "\n")
        self.proc.stdin.flush()

    def request(self, method, params):
        self.next_id += 1
        self.send({"id": self.next_id, "method": method, "params": params})
        try:
            while (line := self.messages.get(timeout=TIMEOUT)) is not None:
                message = json.loads(line)
                if message.get("id") == self.next_id:
                    if "error" in message:
                        raise RuntimeError(f"{method}: {message['error']}")
                    return message["result"]
        except Empty as error:
            raise RuntimeError(f"{method}: desktop protocol timed out") from error
        raise RuntimeError(f"{method}: app-server exited before responding")

    def close(self):
        self.proc.terminate()
        try:
            self.proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            self.proc.kill()
            self.proc.wait()
        self.reader.join()
        self.proc.stdin.close()
        self.proc.stdout.close()


def install(package, folder, env, version, inventory, replacing=False):
    codex_home = Path(env["CODEX_HOME"]).resolve()
    with tempfile.TemporaryFile(mode="w+", encoding="utf-8") as errors:
        client = Client(folder, env, errors)
        try:
            initialized = client.request("initialize", {
                "clientInfo": {"name": "pstack_smoke", "title": "pstack smoke", "version": "1.0.0"},
            })
            check(Path(initialized["codexHome"]).resolve() == codex_home, "Client escaped test profile")
            client.send({"method": "initialized"})
            params = {"pluginName": "pstack", "marketplacePath": str(package / MARKETPLACE)}
            if replacing:
                client.request("plugin/install", params)
            listing = client.request("plugin/list", {"cwds": [str(package)], "marketplaceKinds": ["local"]})
            entries = [
                plugin for market in listing["marketplaces"] if market["name"] == "pstack-local"
                for plugin in market["plugins"] if plugin["id"] == PLUGIN_ID
            ]
            check(len(entries) == 1 and entries[0]["localVersion"] == version
                  and entries[0]["installed"] == replacing,
                  "Unexpected version or installation status for the local package")
            if not replacing:
                result = client.request("plugin/install", params)
                check(result["appsNeedingAuth"] == [], "Plugin unexpectedly requires app authentication")
            info = client.request("plugin/read", params)["plugin"]
            check(info["summary"]["installed"] and info["summary"]["enabled"], "Plugin is not enabled")
            check(info["onboardingSkill"] and info["onboardingSkill"]["name"].split(":")[-1] == "setup-pstack",
                  "Onboarding skill was not resolved")
            response = client.request("skills/list", {"cwds": [str(package)], "forceReload": True})
            skills = [s for entry in response["data"] for s in entry["skills"] if s.get("pluginId") == PLUGIN_ID]
            actual = {s["name"]: s["description"] for s in skills if s["enabled"]}
            expected = {"pstack:" + name: description for name, (description, _) in inventory.items()}
            check(actual == expected and len(skills) == len(expected), "Installed skills differ from the manifest package")
            installed_roots = set()
            for skill in skills:
                path = Path(skill["path"]).resolve()
                check(path.is_relative_to(codex_home) and path.is_file(), f"Invalid cached skill path: {path}")
                installed_roots.add(path.parents[2])
            check(len(installed_roots) == 1, "Skills do not share one installed package")
            installed = installed_roots.pop()
            cached_manifest = json.loads((installed / "plugin.json").read_text())
            check(cached_manifest["version"] == version, "Client did not load the expected package version")
            interface = info["summary"]["interface"]
            for key in ("logo", "composerIcon"):
                icon = Path(interface[key]).resolve()
                expected_icons = {root / "assets/logo.png" for root in (installed, package)}
                check(icon in expected_icons and icon.is_file(), f"Client did not resolve the packaged {key}")
            check((installed / "assets/logo.png").read_bytes() == (package / "assets/logo.png").read_bytes(),
                  "The installed package did not preserve the logo")
            return installed
        except (KeyError, OSError, RuntimeError) as error:
            errors.seek(0)
            raise RuntimeError(f"{error}\n{errors.read()[-2000:]}") from error
        finally:
            client.close()


def check_log(installed, folder, env):
    script = installed / "skills/show-me-your-work/scripts/log.py"
    log = folder / "decision trail.tsv"
    for evidence in ("old result", "new result"):
        run([sys.executable, str(script), str(log), "--decision", "Compare",
             "--why", "Evidence", "--evidence", evidence, "--result", "Observed"], folder, env)
    with log.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream, delimiter="\t"))
    check([row["evidence"] for row in rows] == ["old result", "new result"],
          "Decision trail lost or corrupted a record")


def check_statechart(installed, folder, env):
    jar = env.get("TLA2TOOLS")
    check(jar and Path(jar).is_file(), "--statechart requires TLA2TOOLS pointing to a local TLC jar")
    launcher = installed / "skills/statechart/scripts/statechart"
    spec = folder / "Door.tla"
    spec.write_text(MODEL)
    view = folder / "door-view.mjs"
    view.write_text(
        'export const state = (v) => v.opened ? "Door open" : "Door closed";\n'
        'export const step = (action) => action === "Open" ? "open it" : "close it";\n'
    )
    config = folder / "Door.cfg"
    config.write_text("INIT Init\nNEXT Next\nINVARIANT HasBooleanState\n")
    run([str(launcher), str(spec), "--view", str(view), "--out", "passing"], folder, env)
    chart = (folder / "passing/chart.mmd").read_text()
    check(all(name in chart for name in ("Door open", "Door closed")), "Passing model did not produce readable states")
    config.write_text("INIT Init\nNEXT Next\nINVARIANT NeverOpen\n")
    run([str(launcher), str(spec), "--view", str(view), "--out", "violation"], folder, env, expected=1)
    report = (folder / "violation/report.md").read_text()
    check("NeverOpen" in report and "Door open" in report and "open it" in report,
          "The failing model did not report its violated invariant and path")
    renderer = launcher.with_name("render.mjs")
    chart_path = folder / "violation/chart.mmd"
    run(["node", str(renderer), str(chart_path)], folder, env)
    svg = chart_path.with_suffix(".svg").read_text()
    check(svg.startswith("<svg ") and "Door open" in svg and "breaks" in svg,
          "Renderer did not preserve the counterexample in the SVG")

    without_jar = {key: value for key, value in env.items() if key != "TLA2TOOLS"}
    run([str(launcher), str(spec), "--out", "missing-jar"], folder, without_jar, expected=2)
    check(not (folder / "missing-jar").exists(), "A failed run published a result")


def check_lean(installed, folder, env):
    launcher = installed / "skills/statechart/scripts/statechart"
    proof = folder / "Example.lean"
    proof.write_text(
        "namespace Demo\n"
        "theorem complete : True := by exact True.intro\n"
        "theorem incomplete : True := by sorry\n"
        "end Demo\n"
    )
    env = {key: value for key, value in env.items()
           if key not in ("STATECHART_LEAN_REPLAY", "STATECHART_LEAN_EXTRACT_CMD")}
    for theorem, status in (("complete", 0), ("incomplete", 1)):
        output = folder / theorem
        run([str(launcher), str(proof), f"Demo.{theorem}", "--tactics", "--out", str(output)],
            folder, env, expected=status)
        facts = json.loads((output / "facts.json").read_text())
        check(facts["target"] == f"Demo.{theorem}", "Lean returned facts for the wrong theorem")
        report = (output / "report.md").read_text()
        check(("Doubt paths" if status else "Closed proof") in report,
              "Lean did not report the expected proof result")
        check((output / "proof.mmd").is_file(), "Lean did not draw the tactic proof")
    chart = folder / "incomplete/lemmas.mmd"
    run(["node", str(launcher.with_name("render.mjs")), str(chart)], folder, env)
    svg = chart.with_suffix(".svg").read_text()
    check(svg.startswith("<svg ") and "sorry" in svg, "SVG did not preserve the Lean proof gap")


def check_upgrade(package, folder, env, version):
    manifest_path = package / "plugin.json"
    manifest = json.loads(manifest_path.read_text())
    major, minor, patch = map(int, version.split("."))
    manifest["version"] = f"{major}.{minor}.{patch + 1}"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")
    example = package / "skills/package-update-example"
    example.mkdir()
    (example / "SKILL.md").write_text(
        '---\nname: package-update-example\ndescription: "Check that the package update is visible."'
        '\n---\n\n# Package update example\n\nReport the loaded package version.\n'
    )
    contract_path = package / CONTRACT
    contract = json.loads(contract_path.read_text())
    contract["required_skills"] = sorted([*contract["required_skills"], example.name])
    contract_path.write_text(json.dumps(contract, indent=2) + "\n")
    next_version, inventory = validate(package, write_catalog=True)
    install(package, folder, env, next_version, inventory, replacing=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--statechart", action="store_true", help="also run TLC with a local jar")
    parser.add_argument("--lean", action="store_true", help="also run proofs with local Lean 4.34.1")
    args = parser.parse_args()
    source = Path(__file__).resolve().parents[1]
    try:
        with tempfile.TemporaryDirectory(prefix="pstack-smoke-") as temporary:
            folder = Path(temporary).resolve()
            package = folder / "package"
            shutil.copytree(source, package, symlinks=True)
            version, inventory = validate(package)
            env = dict(os.environ, HOME=str(folder / "home"), CODEX_HOME=str(folder / "codex"))
            for name in ("HOME", "CODEX_HOME"):
                Path(env[name]).mkdir()
            for name in ("JAVA", "TLA2TOOLS", "LEAN_SYSROOT"):
                if env.get(name) and (name != "JAVA" or os.sep in env[name]):
                    env[name] = str(Path(env[name]).resolve())
            installed = install(package, folder, env, version, inventory)
            check_log(installed, folder, env)
            if args.statechart:
                check_statechart(installed, folder, env)
            if args.lean:
                check_lean(installed, folder, env)
            check_upgrade(package, folder, env, version)
    except (OSError, RuntimeError, ValueError, subprocess.TimeoutExpired) as error:
        parser.exit(1, f"Install smoke failed: {error}\n")
    print(f"pstack {version}: local discovery, install, onboarding, {len(inventory)} skills and decision log passed")
    print("Package update: a new version and new skill loaded through the same marketplace entry")
    if args.statechart:
        print("Statechart: passing model, counterexample, SVG rendering, and missing local dependency passed")
    if args.lean:
        print("Statechart: complete Lean proof, proof gap, and SVG rendering passed")


if __name__ == "__main__":
    main()
