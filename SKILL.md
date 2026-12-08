---
name: post-scheduler
description: |
  Plans one month of company-page posts: a theme per week, a mix of post types, one post per working day, and copy drafted in brand voice.
  Produces a calendar CSV (date, time, theme, type, copy, asset, status) and runs a checker that lints the calendar for date gaps, duplicate dates, weekend posts, copy length, repeated openers and banned brand names.
  Use when someone says "plan the posts for", "content calendar", "post schedule for next month", "company page calendar", "draft the month of posts", or "schedule posts for the page".
metadata:
  version: "1.0.0"
---

# Post scheduler

## Why it exists
A company page that posts when it remembers ends up with three posts in one week and none in the next, the same opening line on every post, and a vendor name in copy that the partner never agreed to. A calendar with fixed slots, a theme per week and a lint pass fixes those problems before anything is scheduled.

Two things make the calendar work:
- **One post per working day, on a fixed slot.** The audience learns when to look. Gaps and weekend posts are the first things a reader notices.
- **Copy that reads like one company talking.** Varied openers, plain words, no hype, no invented numbers, and no partner or vendor names unless the month's allow list says so.

## Working rules
- The calendar is a planning file. It is not a publishing tool. Nothing is posted by this skill.
- Write in plain words. No em or en dashes anywhere in the copy, themes or notes.
- Ask at most three questions before drafting: the month, the slot time, and the allow list of brand names. Otherwise draft with stated assumptions.
- Never invent a statistic, customer name or result. A number in copy needs a source in the notes file or it comes out.
- Keep the column order fixed: `date,time,theme,type,copy,asset,status`. The checker reads by position.
- Never name an AI tool as the maker of content, in copy or in the asset column.
- Keep the theme list short. Four or five themes a month is enough; more spreads the story too thin to repeat.
- Write the reason for any kept WARN in the notes file in one line. A WARN without a reason is a decision nobody made.

## How to work
1. **Fix the frame.** Confirm the month, the posting slot (one HH:MM for the whole month), the holiday list if any, and the allow list of partner or vendor names. Default slot is 09:00 and default allow list is empty.
2. **List the working days.** Every Monday to Friday in the month minus holidays. Count them. That count is the number of rows.
3. **Set the themes.** One theme per ISO week, written in two to five words. Read `references/themes-and-mix.md` for the theme pattern and the post type mix.
4. **Assign types.** Spread the types across the month so that no type takes more than 40 percent of the rows and no two of the same type run back to back.
5. **Draft the copy.** One post per row. Hook in the first 140 characters. Read `references/voice-and-copy.md` before drafting. Write each opener fresh: the first three words of a post must not match any of the four posts before it.
6. **Fill assets and status.** Asset is a real file name, a planned asset name such as `carousel-3-slides`, or `text-only`. Never a stock photo placeholder. Status is `draft` until the copy has passed review.
7. **Write the CSV.** Save as `calendar-YYYY-MM.csv` with the header row. Use `\n` for a line break inside copy. Quote any field that contains a comma.
8. **Check and fix.** Run `python -I scripts/check_calendar.py calendar-YYYY-MM.csv --allow "<name>"` once per allowed name, or with no allow flag. Fix every FAIL. For each WARN, either fix it or write a one-line reason in the notes file. Run again until there are no FAILs and the score is at least 90.
9. **Hand over.** Return the CSV path, the checker output, the list of open decisions, and the notes file if one was written.

## Output spec
- `calendar-YYYY-MM.csv` with the header `date,time,theme,type,copy,asset,status`.
- `date` as ISO `YYYY-MM-DD`. `time` as 24-hour `HH:MM`. `status` one of `draft`, `ready`, `scheduled`, `posted`.
- `copy` between 60 and 1000 characters for most rows. Never above 3000.
- One row per working day. Rows in date order.
- Checker output with score, and every WARN either fixed or explained.
- A notes file, when written, lists the allow list, the holiday list, the source for each number, and the reason for each kept WARN.
- A short count at the top of the handover: rows, working days, types used and themes used.

## 1. One post per working day
Every Monday to Friday that is not a holiday gets exactly one post on the fixed slot. Weekends stay empty. A missing working day is a gap and counts as a FAIL to fix or explain.

A holiday on a working day is not a gap. Put it on the holiday list so the checker skips it, and say so in the notes file.

Before: three posts on Tuesday, none on Thursday, one on Saturday.
After: one post each Monday to Friday, nothing on Saturday or Sunday.

## 2. Fixed posting slot
Use one HH:MM for the whole month. The audience learns the time. Change the slot only at a month boundary and say so in the notes.

If a slot must change mid-month, split the calendar into two files, one per slot, so the checker reads each one on its own.

## 3. A theme per week
Give each ISO week one theme of two to five words. Every row in the week carries that theme. A week with two themes gets a WARN from the checker.

## 4. Mix the post types
Target shares for a company page: insight 35 percent, case or proof 20 percent, how-to 20 percent, hiring or people 10 percent, event or news 10 percent, question 5 percent. No type may pass 40 percent of the month. A type may not appear twice in a row.

Before: insight, insight, insight, case, insight, insight, question.
After: insight, case, how-to, insight, question, case, insight.

## 5. Hook in the first 140 characters
The first line decides whether anyone clicks "see more". Put the claim or the question there. Avoid starting with the company name.

A hook that works on a plant floor names the moment: a stop, a handover, a shift change, a missed permit.

Good: "Most plants still copy shift numbers into a spreadsheet by hand."
Bad: "We are excited to share that our team has been working on something new."

## 6. Vary the openers
The first three words of a post must differ from the first three words of the four posts before it. The checker warns on repeats in any five-row window. Keep a short list of used openers while drafting.

## 7. Plain words, short sentences
Use words a plant manager would say out loud. One idea per sentence. Cut adjectives that only praise. Avoid words that sound like marketing copy: revolutionary, seamless, unlock, elevate, game-changer, leverage.

Before: "We leverage a robust platform to unlock seamless shift visibility."
After: "Shift data reaches the planner before the shift starts."

## 8. Copy length in range
Aim for 300 to 900 characters. The checker warns above 1000 and fails above 3000. Under 60 characters is a FAIL, because it is too thin to carry a claim.

A question can be short. A case or a method needs room for the context and the steps, so those rows usually sit between 400 and 900 characters.

## 9. No dashes in copy
Do not use em or en dashes. Use a full stop, a comma, a colon or a new sentence. The checker fails any dash character in copy, theme or type. A hyphen in a compound word such as "shift-level" is fine.

Before: "Line stops are down 20%, and that matters."
After: "Line stops are down 20 percent. That matters."

## 10. Partner and vendor names need an allow list
Do not name a partner, a vendor, a cloud provider, a chip maker or a software product in copy unless it is on the month's allow list. The built-in banned list covers the common ones. The checker reads `--banned` for a custom list and `--allow` for names approved for this month.

Before: "Our dashboard runs on Azure and pulls data from the plant historian."
After: "Our dashboard pulls data from the plant historian. The cloud region is set at setup."

## 11. Never name AI tools as the maker
Copy may say that a product uses AI. It may not say that a named AI tool wrote, designed or generated the content. The banned list includes the common AI tool names for this reason.

## 12. No invented numbers
Every number in copy must come from the notes file, with a source line that names where it came from. A number without a source is removed or replaced with a plain statement. Round numbers that are estimates say so.

Before: "Downtime cut by 43 percent across all plants."
After: "In one pilot plant, downtime fell over the first quarter. The number is in the case notes."

## 13. Assets that exist or are planned
The asset column is a real file in the asset folder, a planned asset name written in the same form, or `text-only`. Never leave it blank. Do not plan a photo of a person who has not agreed to be shown.

Before: the asset column blank, or "stock-office-photo.jpg" with no file behind it.
After: "carousel-handover-3-slides" with the slide files in the asset folder, or "text-only".

## 14. Status tracks the review
New rows start as `draft`. Move to `ready` when copy passed review, `scheduled` when loaded into the scheduling tool, and `posted` after it went live. A row marked `posted` must not change copy.

When a row moves to ready, the reviewer writes their initials and the date in the notes file, so the status has a person behind it.

## 15. Copy quoting and line breaks
Quote any field with a comma or a quote mark, and double any quote inside. Write a line break as the two characters `\n`. The checker turns them into real breaks before it counts characters.

## 16. Check and fix before handover
Run the checker, fix every FAIL, and decide every WARN in writing. Do not hand over a calendar with a repeated opener or a gap that nobody has explained.

Keep the checker output with the calendar. A reader who sees the score and the open WARNs can pick up the work without rerunning the review.

## When not to act
- The brief names a partner, a regulator or a customer who has not approved being named. Keep them out of the copy, or write the post without the name and flag it.
- The request is to post now or to change a live schedule. This skill plans a calendar only.
- The month has no working-day rules agreed. Ask for the holiday list first.
- The brief asks for posts on a live event date that nobody has confirmed. Leave that row as draft with the gap written in the theme cell.
- The copy would need a result, a number or a quote that nobody has supplied. Leave the row as `draft` with the gap written in the theme cell and tell the owner.

## What to return
- Path of the CSV file.
- The checker output: score, FAIL and WARN lines with row numbers, and how each was handled.
- The allow list used and the holiday list used.
- The row count and the working-day count, so the owner can see a gap at a glance.
- Open decisions, in one line each.

## References
- `references/themes-and-mix.md`: theme pattern, weekly rhythm, post type mix with target shares.
- `references/voice-and-copy.md`: brand voice rules, opener patterns to avoid, copy length, notes on partner names.
- `references/calendar-format.md`: the CSV layout, field rules, and a filled example row for each post type.
