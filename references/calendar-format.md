# Calendar format

## File
- Name: `calendar-YYYY-MM.csv`.
- Encoding: UTF-8, with a header row.
- Line endings: any. Commas as the separator.
- One file per month. Do not stack two months in one file.

## Header
```
date,time,theme,type,copy,asset,status
```
The header must match exactly. The checker reads by position, so do not reorder columns.

## Fields

| Field | Rule | Example |
|---|---|---|
| date | ISO `YYYY-MM-DD`, a working day | `2027-01-04` |
| time | 24-hour `HH:MM`, the month's slot | `09:00` |
| theme | the week's theme, two to five words | `Plant floor data` |
| type | one of `insight`, `case`, `how-to`, `hiring`, `event`, `question` | `how-to` |
| copy | 60 to 1000 characters, `\n` for breaks, quoted if it has a comma | see below |
| asset | a real file, a planned asset name, or `text-only` | `carousel-3-slides` |
| status | one of `draft`, `ready`, `scheduled`, `posted` | `draft` |

## Quoting
A field that contains a comma, a quote mark or a line break needs quotes. Double any quote inside the field.

```
2027-01-04,09:00,Plant floor data,insight,"Most plants log shift data three times, by hand, into three places.\n\nThe third copy is the one nobody checks.",text-only,draft
```

## Example rows, one per type

```
2027-01-05,09:00,Plant floor data,case,"A plant with three shifts and one packing line ran its handover on paper for six years.\n\nIn the first month of the pilot, the handover took eleven minutes instead of thirty.\n\nThe numbers are from the pilot notes.",carousel-handover-3-slides,draft
2027-01-06,09:00,Plant floor data,how-to,"Three steps to find where a line stops.\n\n1. Mark each stop with a reason code.\n2. Read the top three codes each morning.\n3. Fix the one that repeats most.",text-only,draft
2027-01-13,09:00,Safety at the edge,hiring,"We are hiring one field data engineer for the western plants.\n\nThe work starts on the floor, not in a ticket queue. Details are on the careers page.",text-only,draft
2027-01-14,09:00,Safety at the edge,event,"On 21 January we walk through the pilot live, line by line.\n\nRegister through the event page. Questions are welcome in the comments.",text-only,draft
2027-01-15,09:00,Safety at the edge,question,"When a machine stops at 2 am, who gets the first message in your plant?",text-only,draft
```

## Notes file (optional)
Keep a short `calendar-YYYY-MM-notes.md` beside the CSV with:
- allow list: names approved for this month and who approved them
- holiday list used
- sources for every number in copy, one line each
- open decisions and the owner of each
- the reason for every WARN the checker raised and was kept

The notes file is a plain list. It is not a report.

## Status meanings
- `draft`: copy is written and has not had review.
- `ready`: copy passed review and the asset exists.
- `scheduled`: loaded into the scheduling tool with the same date and time.
- `posted`: live. Copy is locked.
