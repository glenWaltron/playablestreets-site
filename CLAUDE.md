# playablestreets.com

Plain HTML and CSS site for Playable Streets (participatory arts company, Dr Glen Walton, Founder and Artistic Director). No build step.

## Copy and voice (always)

These rules win over any skill in `.claude/skills/`.

- Stay close to Glen's existing wording. Targeted edits only, no wholesale rewrites, no creative flourishes.
- Plain spoken and direct. Short sentences. Simple punctuation.
- No em dashes, en dashes or hyphens in copy.
- Sentence case for headings and descriptive text, never all caps.
- Avoid contrastive framing ("we don't do X, we do Y").
- Name "Playable Streets" where it helps, rather than "we".
- Don't repeat the same word in a short passage.
- Offer Glen a couple of options for any new or changed copy.
- Spell "ColdVoice" as one word everywhere.

## Design

- The brand is the "PS STYLE KIT 2027" Canva kit: Forest #1F3D2B, Leaf #2E7D4F, Sage #E3EDE4, Paper #FAF8F3, Ink #17201B, Coral #E8743B (buttons only, dark text), Sun #F2C14E (rare, on Forest). Archivo for headings, DM Sans for body, no other fonts.
- Photos untinted, text below them (never over them). Left aligned. Underlined links. One coral button per story.
- The site is organised by works. Work pages and listings lead with a big image, then a "Presented at" band for the most impressive places the work has shown.
- When a design skill's taste conflicts with the brand kit, the brand kit wins. Treat skill work on existing pages as refinement, not redesign, unless Glen asks for a redesign.

## Tools in `.claude/skills/`

| Skill | Use it for | How it runs |
| --- | --- | --- |
| `impeccable` | Critique, audit and polish of pages (`/impeccable audit index.html`, `/impeccable polish ...`) | Claude picks it up for design work. Its helper engine downloads a checked binary from GitHub releases the first time; if that fails it reads the project directly. Its auto hooks (checks after every edit) are not installed. |
| `hallmark` | Designing a brand new page or section that should look made, not generated | Only for new work, or `/hallmark audit <path>`. Image generation needs a `TOGETHER_API_KEY`, which this project doesn't set, so it uses our own photos. Don't run `install-hook.mjs`. |
| `taste` | Studying a reference site's design (`/taste https://...`) and explaining why it works | Wants the Playwright MCP. In a cloud session, run `references/extract.js` with the preinstalled Playwright instead. The cloud environment only reaches allowed hosts, so most reference sites need the built in browser on Glen's computer. |
| `humanizer` | Taking AI tells out of a draft | Opt in only: type `/humanizer`. House rules above override it. |
| `scrapling` | Pulling content out of web pages (for example the old Squarespace site) | Needs `pip install "scrapling[fetchers]"` then `scrapling install` for browsers. Reaches only hosts the cloud environment allows. Use it only on Playable Streets' own pages or pages Glen has a right to copy. |

Sources, versions and licences: `.claude/skills/SOURCES.md`.
