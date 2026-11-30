"""Build a machine-local isolation file without publishing installed-skill paths."""

import argparse
import json
import subprocess
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("skill_roots", nargs="+", type=Path)
    args = parser.parse_args()
    paths = sorted(
        {
            str(path.absolute())
            for root in args.skill_roots
            for path in root.expanduser().rglob("SKILL.md")
            if path.is_file()
        }
    )
    if not paths:
        raise ValueError("No installed skills discovered; verify the supplied roots")
    target = Path(__file__).resolve().parent / "primary-context.json"
    ignored = subprocess.run(
        ["git", "check-ignore", "--quiet", str(target)],
        cwd=target.parents[2],
        check=False,
    )
    if ignored.returncode:
        raise ValueError(
            "Add experiments/witness-review-v2/primary-context.json to your local "
            ".git/info/exclude before creating a private context"
        )
    context = {
        "model": "gpt-6-astra",
        "reasoning": "medium",
        "disabled_skill_paths": paths,
        "config_overrides": [
            "skills.include_instructions=false",
            "skills.bundled.enabled=false",
            "project_doc_max_bytes=0",
            'web_search="disabled"',
        ],
        "skills_config_toml": "["
        + ",".join("{path=" + json.dumps(path) + ",enabled=false}" for path in paths)
        + "]",
    }
    with target.open("x") as stream:
        stream.write(json.dumps(context, indent=2) + "\n")
    print(f"Created private context for {len(paths)} discovered skills; no inference performed")


if __name__ == "__main__":
    main()
