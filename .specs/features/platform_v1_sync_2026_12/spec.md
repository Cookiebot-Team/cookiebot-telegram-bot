# platform_v1_sync_2026_12 — Spec

Bring v2 up to date with the v1 commits that landed after v2's port baseline.

## Baseline

- v2 ports were read against v1 `8e0f923a` (2026-05-07) — the commit the original
  v1 clone sat on when the port started (clone reflog 2026-07-25). No baseline sha
  was recorded anywhere in v2; this spec records it.
- Sync target: v1 `origin/main` `8348cd30` (2026-10-21).
- Delta: 24 non-merge commits, 8 files (`Bot/COOKIEBOT.py`, `Giveaways.py`,
  `GroupShield.py`, `Miscellaneous.py`, `Static/FurBots_functions.txt`,
  `Static/locales/{eng,es,pt}/lib.json`). `git diff 8e0f923a 8348cd30 -- Bot/`.

## Delta triage

| v1 change | Commits | v2 today | Action |
|---|---|---|---|
| Commands case-insensitive (`/Rules`, `/RULES@CookieMWbot`) | f7ec8ed2 | already: `textmatch.parse_command` lowercases | regression tests only (R6) |
| Captcha "ADMINS: Ban" button (`CAPTCHABAN`) + `captcha.adminban`/`button_ban` keys | 714f4de8 | missing | port (R1) |
| Captcha wrong-answer text "Senha incorreta…" → "Código incorreto…" | 7b44e6f8 | old text | port (R2) |
| `check_captcha`/`solve_captcha` early-`continue` refactor + `print(e)` | e845cfdb, f89ab674 | n/a | no observable change — skip |
| Welcome exclusion list gains `-1001468185802` | 9e7c840b | list deliberately not ported (`core_welcome.md`) | contract note only (R7) |
| Giveaway prize capped at 200 chars (was 20), stored by id | 9187117b, 6182590a, a02ef3ca, c4323464, 6d024701 | full prize kept in Valkey, uncapped | cap at 200 (R3) |
| Giveaway end error DMs the owner `GIVEAWAY ERROR\n\n<e>` | same | missing | port (R3) |
| Event countdowns: Patas, BFF 2027, FurSMeet placeholder, BFF CTAs (en) | 6ec5cf9e … 8348cd30 | old data | port (R4) |
| `FurBots_functions.txt` list update | d7b720e5, dc62fe47 | FurBots ignore behaviour never ported (`allow_furbots` stored, unused) | port behaviour with own-command exemption (R5) |

## Requirements

**R1 — Captcha admin ban.** The captcha keyboard gains an admin "Ban" button,
placed directly after the admin Approve button (v1 order: Approve, Ban, Call
Admins, Not a robot). Label from `captcha.button_ban` (en `ADMINS: Ban`, pt
`ADMINS: Banir`, es `ADMINS: Banear`). Only a group admin or the bot owner
may use it; anyone else's press is a no-op (same rule as Approve). On a valid
press: ban the newcomer the captcha belongs to **permanently** (no 30 s
unban, unlike timeout/attempt kicks), send `captcha.kick` with
`reason = captcha.adminban` (en `group admin ban request`, pt `solicitação de
banimento por administrador do grupo`, es `solicitud de baneo por administrador
del grupo`), on a Telegram error send `captcha.error_kick` instead, delete the
captcha message, and clear the challenge row. Scope differs from v1 by
design: v1 bans every pending captcha user in the chat (same whole-chat defect
v2 already fixed for Approve); v2 bans only the newcomer of the pressed captcha.

**R2 — Captcha wrong-answer text.** `WRONG_ANSWER_TEXT` becomes
`"Código incorreto, por favor tente novamente."` (still hardcoded pt, all
languages — v1 shape preserved).

**R3 — Giveaway prize cap + owner error notification.** `/giveaway <prize>`
truncates the prize to its first 200 characters before storing it. When ending
a giveaway raises, besides the existing presser-facing error, the bot DMs the
owner (`CB_OWNER_ID`) `GIVEAWAY ERROR\n\n<exception text>`; a failure of that
DM is swallowed and logged.

**R4 — Event countdown data.** Match v1 HEAD `Miscellaneous.py:264-300` and
`locales/eng/lib.json` `event.bff`:
- Patas: date unchanged (11/12/2026); "when" span `day+2` (was `+3`); site
  `eventopatas.com` (was `patas.site`).
- BFF: date 10/9/2027; caption headline `Brasil FurFest 2027 - Teorias da
  Conspiração` (no trailing `!`), when-line literal `📆 10 a 12 de Setembro`,
  venue `📍 Hotel Vilage Inn All Inclusive Poços de Caldas`; rest unchanged.
- FurSMeet: date 31/12/2069; caption headline literal `Faltam ?? dias para o
  FurSMeet {year}!` (no computed day count), when-line `📆 Sei la quando`, new
  line `📍 Na casa do hal talvez n sei`; rest unchanged. Strings verbatim,
  including v1's typos ("Vilage").
- en `event.bff.cta` list replaced with v1 HEAD's list verbatim. pt/es only if
  v1 pt/es differ from v2's copies.

**R5 — FurBots command ignore.** Ship v1 HEAD's `FurBots_functions.txt` as a
`cb_core` data file. When a group's `allow_furbots` is true and a group
message is a command whose key (`text.lower().split()[0].split('@')[0]`, v1's
exact key) is in the lowercased list, v2 sends nothing for it — no custom
command, no image-search catch-all. **Exemption (deliberate v1-defect fix):**
any command that resolves through `textmatch.COMMAND_ALIASES` (today
`/random`, `/commands`, `/ship`, `/roll` collide) is still handled by v2. List
entries containing `@` (e.g. `/grow@growlegbot`) never match under v1's key,
and stay dead in v2 — commands addressed to another bot are already ignored by
v2's own @-target check. `allow_furbots` false → no change from today.

**R6 — Case-insensitivity regression tests.** Tests prove `/Rules`,
`/RULES@CookieMWbot` route to the rules handler and do not hit the image-search
catch-all, and that custom commands and the FurBots list match
case-insensitively.

**R7 — Records.** `core_welcome.md` notes v1's sixth excluded id
(`-1001468185802`) — still not ported, same rationale. Contracts updated for
R1–R5 (`core_groupguardian.md`, `x_giveaways.md`, `fun_partneredcons.md`,
`group-config.md` for FurBots). `AGENTS.md` reference-repo section records the
last-synced v1 sha `8348cd30`.

## Out of scope

- Re-adding v1's "Call Admins" captcha button (v2 dropped it, delegated to
  `util_calladms`).
- Welcome exclusion ids (deliberately not ported).
- Any v1 change after `8348cd30`.
