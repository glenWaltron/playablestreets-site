# Vendored skills

Copied from these repositories on 2026-12-21. To update one, copy the folder again from the newer commit and keep the local changes listed below.

| Folder | Source | Commit | Licence |
| --- | --- | --- | --- |
| `hallmark/` | https://github.com/nutlope/hallmark (`skills/hallmark`) | 04977e1 | MIT |
| `humanizer/` | https://github.com/blader/humanizer (`skills/humanizer`) | 772ddef | MIT |
| `impeccable/` and `../agents/impeccable-*.md` | https://github.com/pbakaus/impeccable (`.claude/`) | 509ebf4 | Apache 2.0 (see `impeccable/LICENSE`, `impeccable/NOTICE.md`) |
| `taste/` | https://github.com/senlindesign/taste-skill | 6dce223 | MIT (stated in its README; the repo has no licence file) |
| `scrapling/` | https://github.com/D4Vinci/Scrapling (`agent-skill/Scrapling-Skill`) | dc33a21 | BSD 3 clause |

## Local changes

- `humanizer/SKILL.md`: added `disable-model-invocation: true` (runs only via `/humanizer`) and a house rules note at the top.
- `hallmark/scripts/`: test files and fixtures left out.
- `impeccable`: its `.claude/settings.json` hooks (run the engine after every edit and at the end of every turn) left out on purpose. Add them back only if Glen asks.
