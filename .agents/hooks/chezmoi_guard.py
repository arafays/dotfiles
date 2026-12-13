#!/usr/bin/env python3
"""PreToolUse hook for Antigravity in the chezmoi dotfiles workspace.

Grants sensible read-only access to live config locations in $HOME and system
config dirs, enforces AGENTS.md rules (never edit live $HOME configs directly,
never run bare `chezmoi apply` or `chezmoi diff`), and blocks access to secrets.
"""

from __future__ import annotations

import fnmatch
import json
import os
import re
import shlex
import sys
from pathlib import Path

HOME = Path.home().resolve()
CHEZMOI_DIR = (HOME / ".local" / "share" / "chezmoi").resolve()
ARTIFACT_DIR = (HOME / ".gemini").resolve()
TMP_DIR = Path("/tmp").resolve()

# Exact files under $HOME that are safe to read (managed top-level dotfiles).
ALLOWED_READ_FILES = {
    (HOME / ".bashrc").resolve(),
    (HOME / ".bash_profile").resolve(),
    (HOME / ".profile").resolve(),
    (HOME / ".zshrc").resolve(),
    (HOME / ".tmux.conf").resolve(),
    (HOME / ".gitconfig").resolve(),
}

# Directory trees that are safe to read (subject to DENIED_READ_* checks below).
ALLOWED_READ_DIRS = [
    CHEZMOI_DIR,
    (HOME / ".config").resolve(),
    (HOME / ".local" / "bin").resolve(),
    (HOME / ".local" / "share" / "applications").resolve(),
    (HOME / ".agents").resolve(),
    Path("/etc").resolve(),
    Path("/usr/share").resolve(),
]

# Paths that must never be read automatically.
DENIED_READ_DIRS = [
    (HOME / ".ssh").resolve(),
    (HOME / ".gnupg").resolve(),
    (HOME / ".aws").resolve(),
    (HOME / ".config" / "gcloud").resolve(),
    (HOME / ".config" / "Bitwarden").resolve(),
    (HOME / ".config" / "Bitwarden CLI").resolve(),
    Path("/etc/ssl/private").resolve(),
]

DENIED_READ_FILES = {
    (CHEZMOI_DIR / ".chezmoidata" / "secrets.yaml").resolve(),
    (HOME / ".config" / "opencode" / "cli.json").resolve(),
    (HOME / ".config" / "gh" / "hosts.yml").resolve(),
    (HOME / ".netrc").resolve(),
    (HOME / ".git-credentials").resolve(),
    Path("/etc/shadow").resolve(),
    Path("/etc/gshadow").resolve(),
    Path("/etc/sudoers").resolve(),
}

DENIED_BASENAME_PATTERNS = [
    ".env",
    ".env.*",
    "*.pem",
    "*.key",
    "*credentials*",
    "*secret*",
    "id_rsa*",
    "id_ed25519*",
    "id_ecdsa*",
]

ALLOWED_ENV_EXAMPLES = {".env.example", ".env.sample", ".env.template"}

READ_TOOLS = {"read_file", "view_file"}
WRITE_TOOLS = {
    "write_file",
    "edit_file",
    "write_to_file",
    "replace_file_content",
    "multi_replace_file_content",
}

SHELL_META_RE = re.compile(r"[;&|><`$]|\$\(")


def respond(decision: str, reason: str = "") -> None:
    payload: dict[str, str] = {"decision": decision}
    if reason:
        payload["reason"] = reason
    sys.stdout.write(json.dumps(payload) + "\n")


def is_within(path: Path, parent: Path) -> bool:
    try:
        path.relative_to(parent)
        return True
    except ValueError:
        return False


def resolve_path(raw: str, cwd: str) -> Path:
    expanded = os.path.expanduser(raw)
    p = Path(expanded)
    if not p.is_absolute():
        p = Path(cwd or os.getcwd()) / p
    return p.resolve(strict=False)


def is_sensitive_file(path: Path) -> bool:
    if path in DENIED_READ_FILES:
        return True
    if any(is_within(path, d) for d in DENIED_READ_DIRS):
        return True
    if is_within(path, Path("/etc/sudoers.d").resolve()):
        return True

    name = path.name
    if name in ALLOWED_ENV_EXAMPLES:
        return False
    # Allow chezmoi templates (*.tmpl) inside the repo since they don't hold raw secrets.
    if is_within(path, CHEZMOI_DIR) and name.endswith(".tmpl"):
        return False
    # Allow the refresh script in private_dot_local/bin.
    if path == (CHEZMOI_DIR / "private_dot_local" / "bin" / "executable_chezmoi-refresh-secrets").resolve():
        return False

    lower = name.lower()
    return any(fnmatch.fnmatch(lower, pat) for pat in DENIED_BASENAME_PATTERNS)


def handle_read(args: dict, cwd: str) -> None:
    raw_path = args.get("Path") or args.get("AbsolutePath") or args.get("TargetFile") or ""
    if not raw_path:
        respond("ask")
        return

    path = resolve_path(raw_path, cwd)

    if is_sensitive_file(path):
        respond("deny", f"Blocked reading sensitive path: {path}")
        return

    if path in ALLOWED_READ_FILES or any(is_within(path, d) for d in ALLOWED_READ_DIRS):
        respond("allow")
        return

    respond("ask")


def handle_write(args: dict, cwd: str) -> None:
    raw_path = args.get("Path") or args.get("TargetFile") or args.get("AbsolutePath") or ""
    if not raw_path:
        respond("ask")
        return

    path = resolve_path(raw_path, cwd)

    # Protect hook definitions from unprompted self-modification.
    if is_within(path, (CHEZMOI_DIR / ".agents").resolve()):
        respond("force_ask", "Modifying workspace agent hooks/config requires confirmation.")
        return

    if path == (CHEZMOI_DIR / ".chezmoidata" / "secrets.yaml").resolve():
        respond("deny", "Do not edit cached secrets directly; use chezmoi-refresh-secrets.")
        return

    if is_within(path, CHEZMOI_DIR) or is_within(path, TMP_DIR) or is_within(path, ARTIFACT_DIR):
        respond("allow")
        return

    if is_within(path, HOME):
        respond(
            "deny",
            "AGENTS.md rule: never edit live files in $HOME directly. "
            "Edit the source file in ~/.local/share/chezmoi/ and apply via chezmoi.",
        )
        return

    respond("ask")


def handle_command(args: dict) -> None:
    cmd = (args.get("CommandLine") or "").strip()
    if not cmd:
        respond("ask")
        return

    # Always guard against bare `chezmoi apply` or `chezmoi diff` anywhere in the command.
    # Split on common shell separators to inspect each segment.
    for segment in re.split(r"(?:&&|\|\||;|\n|\|)", cmd):
        try:
            tokens = shlex.split(segment.strip())
        except ValueError:
            continue
        if len(tokens) >= 2 and tokens[0] == "chezmoi":
            subcmd = tokens[1]
            rest = tokens[2:]
            if subcmd == "apply":
                has_source_path = any(
                    t == "--source-path" or t.startswith("--source-path=") for t in rest
                )
                if not has_source_path:
                    respond(
                        "deny",
                        "AGENTS.md rule: never run `chezmoi apply` without `--source-path <relative-path>` "
                        "(global apply evaluates all templates and hangs on Bitwarden).",
                    )
                    return
            elif subcmd == "diff":
                positional = [t for t in rest if not t.startswith("-")]
                if not positional:
                    respond(
                        "deny",
                        "AGENTS.md rule: never run `chezmoi diff` without a specific target path "
                        "(global diff evaluates all templates and hangs on Bitwarden).",
                    )
                    return

    # Only auto-allow simple, unchained read-only/validation commands.
    if SHELL_META_RE.search(cmd):
        respond("ask")
        return

    try:
        tokens = shlex.split(cmd)
    except ValueError:
        respond("ask")
        return

    if not tokens:
        respond("ask")
        return

    if tokens[:2] == ["niri", "validate"] and len(tokens) == 2:
        respond("allow")
        return

    if tokens[0] == "chezmoi" and len(tokens) >= 2:
        subcmd = tokens[1]
        rest = tokens[2:]
        if subcmd == "source-path" and rest:
            respond("allow")
            return
        if subcmd == "diff" and any(not t.startswith("-") for t in rest):
            respond("allow")
            return
        if subcmd in {"managed", "status"}:
            respond("allow")
            return

    respond("ask")


def main() -> None:
    try:
        data = json.load(sys.stdin)
    except Exception:
        respond("ask")
        return

    tool_call = data.get("toolCall") or {}
    name = tool_call.get("name", "")
    args = tool_call.get("args") or {}
    cwd = data.get("cwd") or ""

    if name in READ_TOOLS:
        handle_read(args, cwd)
    elif name in WRITE_TOOLS:
        handle_write(args, cwd)
    elif name == "run_command":
        handle_command(args)
    else:
        respond("ask")


if __name__ == "__main__":
    main()
