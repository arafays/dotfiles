---
name: herdr-core
description: >-
  Run persistent terminals, background builds/tests/servers, remote machine
  commands and file edits, and interactive coding sub-agents using `hc`
  (herdr-core). Use this skill when delegating tasks to `hc` terminals,
  checking/reading/messaging/waiting on child agents, or running slow commands
  in the background via `hc`.
---

# Herdr Core (`hc`)

`hc` runs persistent terminals and coding agents in `herdr-core` without changing your window layout (use the `herdr-app` skill to change what the person sees). `$HC_TERMINAL_ID` is your own terminal address; terminals you start are your children and end when you end unless started with `--outlive-parent`.

## Delegating to Interactive Agents

1. Check `hc templates` first (e.g. `agy`, `reviewer`, etc. in `~/.config/herdr-core/templates/`).
2. Always start agents with `--bg` and interactively (never one-shot print modes like `-p`), giving a clear name and exact scope:
   ```sh
   hc run --bg --name review --cwd /path/to/repo agy "Review only src/x.rs. Read-only; no subagents. Report findings with hc send $HC_TERMINAL_ID when done or stuck."
   ```
3. Put the initial task in `hc run` (or `hc wait <t>` before `hc send <t> ...` for plain launches). Check `first_message.sent` in `hc run --json` / `hc get <t>`: if `false`, run `hc read <t>` to resolve readiness (such as a trust prompt) before sending.

## Talking, Waiting, and Collecting Results

```sh
hc ls                              # all live terminals
hc get <t>                         # terminal state, OSC 7501 status, cwd
hc send <t> "Follow-up instruction"
hc read --lines 100 <t>            # screen + scrollback (--lines 0 for visible screen)
hc interrupt <t>                   # stop current turn, not the process
hc wait --children all             # wait until all children stop working or message you
hc wait --children any             # wait for next child news or message
```

- Never `sleep` or poll in loops: use `hc wait <t>`, `hc wait <t> --output X`, or `hc wait --children`.
- Run **one** `hc wait` per tool call (no shell loops or `seq`), then end the tool call so incoming `hc send` messages arrive in your next turn.
- `blocked` status means the agent needs a human decision—read its screen and ask the user; do not use `send --force` to bypass permissions.

## Slow Commands & Remote Machines

- Offload slow builds, test suites, or dev servers to `hc` so you stay reachable:
  ```sh
  hc run --bg --rm --no-notify --name build cargo build --release
  hc wait build
  ```
- For remote machines listed in `hc machine ls`:
  ```sh
  hc run --on vps --cwd /srv/app cargo test
  hc exec --on vps --cwd /srv/app git diff
  hc file read --on vps /srv/app/src/x.rs
  hc file edit --on vps /srv/app/src/x.rs --old 'exact' --new 'replacement'
  ```

## Safety & Sandbox

- Never run `hc server stop` or `hc server restart` on the user's core unless explicitly asked (it affects every live terminal).
- Clean up helper terminals you started once finished: `hc kill <t>; hc rm <t>`.
- Live `hc` commands talk to `/run/user/$UID/herdr-core/default.sock` outside the standard sandbox—run them with `BypassSandbox: true`. Isolated tests can run sandboxed with a custom `HC_SESSION` and scratch XDG directories in `/tmp`.

## Full Reference

For the complete `hc --skill` manual (OSC 7501/7577 details, recovery, lingering, `draft_wait`, remote auth, and error codes), read [references/manual.md](./references/manual.md).
