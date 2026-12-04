# platform_v1_sync_2026_12 — Tasks

Grammar: `tlc-spec-driven`. Read `spec.md` first; decisions there are settled
(user-approved 2026-12-04: FurBots ported with own-command exemption, prize
capped at 200, branch `feat/v1-sync-2026-10` off `origin/main`).

v1 reference: `../COOKIEBOT-Telegram-Group-Bot`, read at `origin/main`
(`8348cd30`). Baseline diff: `git -C ../COOKIEBOT-Telegram-Group-Bot diff
8e0f923a 8348cd30 -- Bot/`.

Infra for integration/acceptance tests: `docker compose up -d citus valkey`
(already running).

Tasks are sequential (T1 and T3 both touch `locale_data/en/lib.json`).

## Status

| Task | Status | Notes |
|------|--------|-------|
| T1 — Captcha admin ban + wrong-answer text | ✅ done | R1, R2; en lib.json now byte-identical to v1 HEAD (covers T3 BFF CTAs) |
| T2 — Giveaway prize cap + owner error DM | ✅ done | R3 |
| T3 — Event countdown data | ✅ done | R4 |
| T4 — FurBots command ignore | ✅ done | R5 |
| T5 — Case-insensitivity regression tests + records | ✅ done | R6, R7 |
| T-final — Gate | ✅ done — cb.py check exit 0, test-all 3867 passed | |

## Tasks

---

### T1: Captcha admin ban + wrong-answer text

**Skills**: /migrate-feature
**What**: spec R1 + R2. Add `button_ban` and `adminban` to the `captcha`
object in `locale_data/{en,pt,es}/lib.json` (values from v1 HEAD
`Bot/Static/locales/{eng,pt,es}/lib.json`). Add a `_BAN_OPTION` sentinel
next to `_APPROVE_OPTION`, a Ban button right after Approve in the captcha
keyboard, and a branch in `on_captcha_callback` that, for an admin/owner
press, bans the row's newcomer without scheduling an unban, posts
`captcha.kick` (reason `captcha.adminban`) or `captcha.error_kick` on
`TelegramAPIError`, deletes the captcha message and removes the challenge
row. Non-admin press: no-op, answered once. Change `WRONG_ANSWER_TEXT`.
Update the module docstring's v1 references.
**Where**: `packages/cb-gateway/src/cb_gateway/handlers/groupguardian.py`,
`packages/cb-core/src/cb_core/locale_data/{en,pt,es}/lib.json`,
`packages/cb-gateway/tests/test_groupguardian.py`,
`docs/contracts/core_groupguardian.md`
**Depends on**: none
**Reuses**: the Approve branch and `_kick` in `groupguardian.py` (factor a
shared ban helper with an `unban: bool` rather than duplicating);
`_captcha_strings` for the new keys.
**Done when**:

- [ ] unit tests cover: keyboard contains Ban after Approve with the localized label
- [ ] admin Ban → `ban_chat_member` called, no unban scheduled, kick text with adminban reason, captcha deleted, row cleared
- [ ] Telegram error → error_kick text
- [ ] non-admin/newcomer Ban press → nothing
- [ ] wrong answer reply is the new text.
- [ ] Contract updated (button table, ban row, wrong-answer string, v1 whole-chat-ban scope note).

**Gate**: `uv run pytest packages/cb-gateway/tests/test_groupguardian.py packages/cb-core/tests -q`
and `uv run python scripts/cb.py lint`

---

### T2: Giveaway prize cap + owner error DM

**Skills**: /migrate-feature
**What**: spec R3. In the `/giveaway` handler truncate `prize` to 200 chars
before `pending_giveaways.put`. In `_end`, wrap the end flow so an unexpected
exception (beyond what is handled today) still gives the presser the
existing error answer and DMs the bot owner `f"GIVEAWAY ERROR\n\n{e}"`
(owner id from the same setting other owner DMs use — find it, e.g.
`CB_OWNER_ID` in `cb_core` settings/`owner.py`); DM failure is logged, never
raised. Read v1 HEAD `Bot/Giveaways.py:110-182` for the exact shape.
**Where**: `packages/cb-gateway/src/cb_gateway/handlers/giveaway.py`,
`packages/cb-gateway/tests/test_giveaway.py`, `docs/contracts/x_giveaways.md`
**Depends on**: T1
**Reuses**: existing owner-DM helper if one exists (search `owner_id`/`CB_OWNER_ID`
usages in `cb-gateway`).
**Done when**:

- [ ] tests: a 250-char prize is stored/rendered as its first 200 chars
- [ ] a 200-char prize unchanged
- [ ] an exception during end → presser error answer + owner DM with that text
- [ ] owner DM failure does not propagate.
- [ ] Contract updated.

**Gate**: `uv run pytest packages/cb-gateway/tests/test_giveaway.py qa/test_x_giveaways.py qa/integration/test_giveaways.py -q`

---

### T3: Event countdown data

**Skills**: /migrate-feature
**What**: spec R4. Update `_EVENTS` entries for `con_patas`, `con_bff`,
`con_fursmeet` to v1 HEAD `Bot/Miscellaneous.py:264-300` verbatim. The BFF
when-line and the FurSMeet headline/when/where lines become literals (no
`{day}`/`{day_end}`/`{days}` placeholders) — make sure the `str.format`
call still works with unused kwargs. Replace en `event.bff.cta` with v1 HEAD
`locales/eng/lib.json` list verbatim; diff v1 pt/es `event.*` against v2's
and sync only real differences. Fix the `_EVENTS` comment listing past dates.
**Where**: `packages/cb-gateway/src/cb_gateway/handlers/partneredcons.py`,
`packages/cb-core/src/cb_core/locale_data/{en,pt,es}/lib.json`,
`packages/cb-gateway/tests/test_partneredcons.py`,
`qa/test_fun_partneredcons.py` (+ its feature file if it pins old strings),
`docs/contracts/fun_partneredcons.md`
**Depends on**: T1
**Done when**:

- [ ] tests render each of the three captions with a frozen "now" and assert v1 HEAD's exact text (Patas `11 a 13/12`, `eventopatas.com`
- [ ] BFF 2027 literal lines
- [ ] FurSMeet `??` headline)
- [ ] en BFF CTA list equals v1's.
- [ ] Contract updated.

**Gate**: `uv run pytest packages/cb-gateway/tests/test_partneredcons.py qa/test_fun_partneredcons.py -q`

---

### T4: FurBots command ignore

**Skills**: /migrate-feature
**What**: spec R5. Copy v1 HEAD `Bot/Static/FurBots_functions.txt` into
`cb_core` data (next to `locale_data`/`asset_data`, packaged like them) and
add a loader returning a frozenset of lowercased lines (cached). Add
`is_furbots_command(text) -> bool` using v1's key
`text.lower().split()[0].split('@')[0]`. Wire it so that, in a group with
`allow_furbots` true, a command in the list that does **not** resolve via
`textmatch.COMMAND_ALIASES` is dropped before `custom_command` and the
`image_search` catch-all (e.g. an aiogram filter/negated check on both
handlers, or a small router registered before them that consumes the update
silently — pick whichever matches existing gateway patterns; keep the
gateway free of business logic beyond routing).
**Where**: `packages/cb-core/src/cb_core/` (new data file + loader, e.g.
`furbots.py`), `packages/cb-gateway/src/cb_gateway/handlers/{custom_command,image_search}.py`
or `filters.py`/`handlers/__init__.py`, tests in `packages/cb-core/tests/`
and `packages/cb-gateway/tests/`, `docs/contracts/group-config.md` (FurBots
row + behaviour section).
**Depends on**: T3
**Done when**:

- [ ] tests: allow_furbots true + `/FFPost` → no reply, no image search
- [ ] `/FFPOST` same (case-insensitive)
- [ ] `/pelucia` ignored
- [ ] `/random`, `/commands`, `/ship`, `/roll` still handled
- [ ] `/grow@growlegbot` not matched by the list (and still ignored by the @-target rule)
- [ ] allow_furbots false + `/FFPost` → today's behaviour (image search).
- [ ] Packaging includes the data file (check `pyproject.toml` package-data like `locale_data`).

**Gate**: `uv run pytest packages/cb-core/tests packages/cb-gateway/tests -q`

---

### T5: Case-insensitivity regression tests + records

**What**: spec R6 + R7. Add tests for `/Rules` and `/RULES@CookieMWbot`
reaching the rules handler and not the catch-all, and a capitalized custom
command matching. Add the `-1001468185802` note to `core_welcome.md`. Add the
last-synced v1 sha (`8348cd30`, 2026-10-21) to `AGENTS.md`'s reference-repo
list.
**Where**: `packages/cb-gateway/tests/test_rules.py`,
`packages/cb-gateway/tests/test_custom_command.py` /
`test_image_search_handler.py`, `docs/contracts/core_welcome.md`, `AGENTS.md`
**Depends on**: T4
**Done when**:

- [ ] new tests pass without production changes (if one fails, that is a real v2 gap — fix it and say so).

**Gate**: `uv run pytest packages/cb-gateway/tests -q`

---

### T-final: Gate

**What**: `uv run python scripts/cb.py check` (lint, types, tests, bench,
spec consistency) plus `uv run python scripts/cb.py test-all` with infra up.
Pre-existing failures on `origin/main` are reported, not fixed.
- **Done when:** both green or every failure shown to predate this branch.
