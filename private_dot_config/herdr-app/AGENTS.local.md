# Herdr App Local Setup Notes

## Chezmoi Source of Truth (CRITICAL)

User-owned configuration files in `~/.config/herdr-app/` are managed by `chezmoi` in `~/.local/share/chezmoi/private_dot_config/herdr-app/`.

- **Never** edit live files under `~/.config/herdr-app/` directly (except when `herdr-app` itself updates state/shipped files).
- **Always** edit the source file in `~/.local/share/chezmoi/private_dot_config/herdr-app/`, preview with:
  ```sh
  chezmoi diff ~/.config/herdr-app/<file>
  ```
  and apply with:
  ```sh
  chezmoi apply --source-path "private_dot_config/herdr-app/<file>"
  ```
- **Never** run bare `chezmoi diff` or `chezmoi apply` without a target/source path (evaluating all templates hangs on Bitwarden prompts).

## Machine & Agent Environment

- **OS / Compositor / Shell**: CachyOS (Arch Linux), Niri (Wayland), `fish` shell.
- **Primary Agent**: Antigravity CLI (`agy`), located at `~/.local/bin/agy`.
  - Built into `herdr-app`'s program table (`"antigravity"` key, `run: ["agy"]`, `match: ["agy"]`, `icons/antigravity.svg`).
  - Natively reports OSC 7501 status (`working`, `blocked`, `done`, `idle`) to `herdr-core` / `herdr-app`.
  - Does not emit OSC 7577 resume sequences; if `herdr-core` recovers a kept terminal after a crash/reboot, it drops back to `fish` where `agy --continue` or `agy --conversation <id>` resumes the session.
  - Has `herdr-app` and `herdr-core` skills installed in `~/.gemini/config/skills/` (managed via `~/.local/share/chezmoi/dot_gemini/config/skills/`), and an `hc` template `agy` in `~/.config/herdr-core/templates/agy.md`.

## Current Configuration

- **Layout**: `main` ("Herdr")
- **Theme**: `noctalia` (`themes/noctalia.json` — dark `#0c0c0c` background, `#ffc799` accent)
- **Worktrees**: `~/projects/worktrees` (`settings.json`)
- **Keybindings (`keys.json`)**:
  - `alt-1..9`: `space.select:1..9`; `ctrl-alt-j/k` & `ctrl-shift-pageup/pagedown`: next/prev space
  - `ctrl-1..9`: `tab.select:1..9`; `ctrl-tab`/`ctrl-alt-[/]`/`alt-[/]`: next/prev tab
  - `alt-h/j/k/l` & `alt-left/right`: `pane.go`; `alt-shift-h/j/k/l`: `pane.swap`
  - `alt-down/up` & `ctrl-alt-./,`: `agent.next`/`agent.prev`
  - `alt-g`: `lazygit`, `alt-d`: `lazydocker`, `alt-y`: `yazi` (via `terminal.open`)
