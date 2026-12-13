---
name: herdr-app
description: >-
  Drive and customize the Herdr desktop app window (`herdr-app`): inspect spaces,
  tabs, panes, focus, overlays, and errors; create or rearrange spaces, tabs,
  and split panes; focus agents; or edit layouts, keybindings, themes, settings,
  and GPUI mods. Use this skill whenever managing what the user sees in Herdr
  or customizing `~/.config/herdr-app/`.
---

# Herdr App (`herdr-app`)

`herdr-app` controls the Herdr desktop window (spaces, tabs, panes, layouts, mods, keybindings, themes, settings). For starting, reading, messaging, waiting on, or cleaning up background terminals and sub-agents without altering the window layout, use the `herdr-core` (`hc`) skill instead.

## Inspect Before Acting

Always inspect live state first rather than guessing IDs:

```sh
herdr-app ls          # spaces > tabs > terminals, including pane IDs
herdr-app status      # current layout, focus, overlays, zoom, and file/mod errors
herdr-app commands    # every built-in command, required arguments, and descriptions
```

- Never launch bare `herdr-app` to inspect it (that opens or raises the window).
- Never stop, signal, or restart the user's running `herdr-app` or `herdr-core` unless asked.
- On this machine, `herdr-app` is at `~/.local/share/herdr-app/herdr-app` (`~/.local/bin/herdr-app` symlink) and talks to the live window/core outside the sandbox—run `herdr-app` commands with `BypassSandbox: true`.

## Common Window Commands

Pass `--key value` flags or a single JSON object to `herdr-app do`:

```sh
herdr-app do space.new --name api --folder /path/to/api
herdr-app do space.new --name eng-123 --folder ~/code/eng-123 --argv '["agy"]' --task "Implement ENG-123" --focus false
herdr-app do tab.new --name "fix login" --argv '["agy"]' --task "Look at the login bug"
herdr-app do pane.split --direction right --pane p12
herdr-app do pane.swap '{"pane":"p12","target":"p14"}'
herdr-app do agent.focus --terminal t7
herdr-app do agent.select --index 1
```

- Use `--focus false` on `space.new` or `tab.new` when starting work for the user to inspect later without switching their current view.
- `$HC_TERMINAL_ID` is a terminal address (`t1`), not a pane ID (`p...`).

## Customizing Layouts, Keys, Settings, and Mods

1. Read `~/.config/herdr-app/AGENTS.md` and `~/.config/herdr-app/AGENTS.local.md` first (plus `herdr.d.ts` and `gpui-kit.d.ts` next to them when writing mods). Never edit `AGENTS.md` or `.d.ts` files—Herdr rewrites them on start.
2. Never edit shipped layouts or mods directly; clone them first (`herdr-app do layout.clone '{"name":"main","as":"my-layout"}'`, `herdr-app do mod.clone '{"name":"files","as":"my-files"}'`).
3. **Chezmoi rule on this machine**: User-owned configuration files under `~/.config/herdr-app/` are managed in `~/.local/share/chezmoi/private_dot_config/herdr-app/`. Edit only inside `~/.local/share/chezmoi/`, preview with `chezmoi diff ~/.config/herdr-app/<file>`, and apply with `chezmoi apply --source-path "private_dot_config/herdr-app/<file>"`. Never run bare `chezmoi diff` or `chezmoi apply`.
4. After editing a mod, always verify:
   ```sh
   herdr-app check ~/.config/herdr-app/mods/<name>
   herdr-app status
   herdr-app shot /tmp/mod.png   # inspect visually before calling it done
   ```

## Full Reference

For the complete `herdr-app --skill` manual (selection/copy-mode APIs, WSL, remote spaces, layout options, corners, mod lifecycle, and sandboxing), read [references/manual.md](./references/manual.md).
