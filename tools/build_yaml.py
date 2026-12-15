#!/usr/bin/env python3
"""Generate the ready-to-use ESPHome config(s) from the parts in src/.

    python tools/build_yaml.py            # write esp-alarm-ethernet.yaml
    python tools/build_yaml.py --check    # fail if the committed file is out of date
    python tools/build_yaml.py --out build
                                          # CI build: write to another folder

Settings (repo, version, ref, factory key) live in project.json.
To add a variant later (for example WiFi), add src/network-<variant>.yaml and the name to VARIANTS.
"""
import argparse
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VARIANTS = ["ethernet"]
KEY_RE = re.compile(r"^([A-Za-z_][A-Za-z_0-9]*):")


def split_blocks(text):
    """Split a YAML file into [(key, text)] top-level blocks, keeping comments above a key with it."""
    blocks, pending, current = [], [], None
    for line in text.split("\n"):
        m = KEY_RE.match(line)
        if m:
            if current:
                blocks.append(current)
            current = [m.group(1), "\n".join(pending + [line])]
            pending = []
        elif current is None:
            pending.append(line)
        elif line.startswith("#") or line.strip() == "":
            # comment/blank lines between blocks belong to the next block
            if line.strip() == "" and not pending:
                current[1] += "\n"
            else:
                pending.append(line)
        else:
            if pending:
                current[1] += "\n" + "\n".join(pending)
                pending = []
            current[1] += "\n" + line
    if current:
        blocks.append(current)
    return [(k, t.rstrip() + "\n") for k, t in blocks]


def substitution_lines(blocks):
    for k, t in blocks:
        if k == "substitutions":
            lines = t.split("\n")
            start = next(i for i, l in enumerate(lines) if l.startswith("substitutions:"))
            return [l for l in lines[start + 1:] if l.startswith(" ") and l.strip()]
    return []


def load(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        return f.read()


def generate(variant, cfg):
    common = split_blocks(load("src/common.yaml"))
    network = split_blocks(load("src/network-%s.yaml" % variant))
    version = cfg["version"]
    ref = cfg["ref"] if cfg["ref"] != "auto" else "v" + version

    subs = ["  project_version: \"%s\"" % version,
            "  # Public factory key, only used until you \"Take Control\" in ESPHome Builder.",
            "  factory_api_key: \"%s\"" % cfg["factory_api_key"]]
    subs += substitution_lines(network) + substitution_lines(common)

    dash = ("# Used by ESPHome Builder when a user clicks \"Take Control\": it creates a small personal\n"
            "# config with its own API key that points to this file.\n"
            "dashboard_import:\n  package_import_url: github://%s/esp-alarm-%s.yaml@%s\n"
            "  import_full_config: false\n") % (cfg["repo"], variant, ref)

    seen = {}
    body = []
    for source, blocks in (("network", network), ("common", common)):
        for k, t in blocks:
            if k == "substitutions":
                continue
            if k in seen:
                sys.exit("Top-level key '%s' is defined in both src/%s and src/%s" % (k, seen[k], source))
            seen[k] = source
            body.append(t)

    header = ("# GENERATED FILE - do not edit by hand.\n"
              "# Source: src/common.yaml + src/network-%s.yaml. Rebuild with: python tools/build_yaml.py\n"
              "#\n"
              "# Logi.casa Alarm Controller, %s variant, version %s.\n"
              "# All alarm logic (zones, delays, modes, sirens) is configured in Home Assistant with Alarmo.\n"
              "# Contains no private secrets. Your own API key is created when you take control in ESPHome Builder.\n\n") % (
                  variant, variant, version)
    return header + "substitutions:\n" + "\n".join(subs) + "\n\n" + dash + "\n" + "\n".join(body)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--out", default=".")
    args = ap.parse_args()
    with open(os.path.join(ROOT, "project.json"), encoding="utf-8") as f:
        cfg = json.load(f)
    bad = False
    for v in VARIANTS:
        text = generate(v, cfg)
        path = os.path.join(ROOT, args.out, "esp-alarm-%s.yaml" % v)
        if args.check:
            current = open(path, encoding="utf-8").read() if os.path.exists(path) else ""
            if current != text:
                print("OUT OF DATE: %s (run python tools/build_yaml.py)" % os.path.relpath(path, ROOT))
                bad = True
        else:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
            print("wrote", os.path.relpath(path, ROOT))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
