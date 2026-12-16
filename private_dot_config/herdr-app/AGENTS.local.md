# Herdr App Local Setup Notes

## Chezmoi Source of Truth (CRITICAL)

User-owned configuration files are managed by `chezmoi` in `~/.local/share/chezmoi/`.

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

## Current Configuration

- **Worktrees**: `~/projects/worktrees` (`settings.json`)
