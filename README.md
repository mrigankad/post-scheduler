<p align="center"><img src="assets/logo.png" width="88" alt="post-scheduler logo"></p>
<h1 align="center">post-scheduler</h1>
<p align="center">Plans a month of company-page posts with weekly themes, drafted copy and a calendar CSV you can schedule from.</p>
<p align="center"><a href="https://github.com/mrigankad/post-scheduler/releases"><img src="https://img.shields.io/github/v/release/mrigankad/post-scheduler?color=111111&label=release" alt="release"></a> <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-111111" alt="MIT"></a> <img src="https://img.shields.io/badge/python-3.8%2B-111111?logo=python&logoColor=white" alt="python"> <img src="https://img.shields.io/badge/Claude%20Code-skill-111111?logo=anthropic&logoColor=white" alt="Claude Code skill"></p>
<p align="center"><img src="assets/hero.png" alt="post-scheduler"></p>
## What it does
Plans one month of company-page posts: a theme per week, a mix of post types, one post per working day, and copy drafted in brand voice. Produces a calendar CSV (date, time, theme, type, copy, asset, status) and runs a checker that lints the calendar for date gaps, duplicate dates, weekend posts, copy length, repeated openers and banned brand names. Use when someone says "plan the posts for", "content calendar", "post schedule for next month", "company page calendar", "draft the month of posts", or "schedule posts for the page".

## How it works
1. **Fix the frame.** Confirm the month, the posting slot (one HH:MM for the whole month), the holiday list if any, and the allow list of partner or vendor names. Default slot is 09:00 and default allow list is empty.
2. **List the working days.** Every Monday to Friday in the month minus holidays. Count them. That count is the number of rows.
3. **Set the themes.** One theme per ISO week, written in two to five words. Read `references/themes-and-mix.md` for the theme pattern and the post type mix.
4. **Assign types.** Spread the types across the month so that no type takes more than 40 percent of the rows and no two of the same type run back to back.
5. **Draft the copy.** One post per row. Hook in the first 140 characters. Read `references/voice-and-copy.md` before drafting. Write each opener fresh: the first three words of a post must not match any of the four posts before it.
6. **Fill assets and status.** Asset is a real file name, a planned asset name such as `carousel-3-slides`, or `text-only`. Never a stock photo placeholder. Status is `draft` until the copy has passed review.
7. **Write the CSV.** Save as `calendar-YYYY-MM.csv` with the header row. Use `\n` for a line break inside copy. Quote any field that contains a comma.
8. **Check and fix.** Run `python -I scripts/check_calendar.py calendar-YYYY-MM.csv --allow "<name>"` once per allowed name, or with no allow flag. Fix every FAIL. For each WARN, either fix it or write a one-line reason in the notes file. Run again until there are no FAILs and the score is at least 90.
9. **Hand over.** Return the CSV path, the checker output, the list of open decisions, and the notes file if one was written.

## Install
```sh
git clone https://github.com/mrigankad/post-scheduler ~/.claude/skills/post-scheduler
```
Restart Claude Code, then ask for it by name or run `/post-scheduler`.

## Check the output
Every run ends with a checker pass. You can also run it yourself, no dependencies:
```sh
python scripts/check_calendar.py scripts/examples/calendar-2027-01.bad.csv
```

## The rules (16)
| # | Rule |
|---|---|
| 1 | One post per working day |
| 2 | Fixed posting slot |
| 3 | A theme per week |
| 4 | Mix the post types |
| 5 | Hook in the first 140 characters |
| 6 | Vary the openers |
| 7 | Plain words, short sentences |
| 8 | Copy length in range |
| 9 | No dashes in copy |
| 10 | Partner and vendor names need an allow list |
| 11 | Never name AI tools as the maker |
| 12 | No invented numbers |
| 13 | Assets that exist or are planned |
| 14 | Status tracks the review |
| 15 | Copy quoting and line breaks |
| 16 | Check and fix before handover |

Full rules with examples are in [SKILL.md](SKILL.md).

## Repo layout
| Path | What |
|---|---|
| `SKILL.md` | the skill Claude loads |
| `references/calendar-format.md` | calendar format |
| `references/themes-and-mix.md` | themes and mix |
| `references/voice-and-copy.md` | voice and copy |
| `scripts/check_calendar.py` | output checker |

## Part of a set
One of a family of Claude Code skills that ship with a checker and a designed README. See also [humanize](https://github.com/mrigankad/humanize).

## Contributing
See [CONTRIBUTING.md](CONTRIBUTING.md).

## License
[MIT](LICENSE)
