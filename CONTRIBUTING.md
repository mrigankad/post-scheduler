# Contributing

## Changing a check
1. Edit the check function in `scripts/check_calendar.py`. Each check returns one result with one status: OK, WARN or FAIL.
2. Update the matching rule in `SKILL.md` and the note in `references/calendar-format.md` or `references/voice-and-copy.md`.
3. Run the checker on both samples. The sample must still score 100 and the bad one must still fail.

## Changing the banned list
Edit `DEFAULT_BANNED` in the script, or pass `--banned FILE` for a per-client list. Keep the default list to generic vendor and AI tool names. Do not add a named partner to the default list.

## Testing
```sh
python -I scripts/check_calendar.py scripts/examples/calendar-2027-01.sample.csv
python -I scripts/check_calendar.py scripts/examples/calendar-2027-01.bad.csv
python -I scripts/check_calendar.py scripts/examples/calendar-2027-01.sample.csv --allow "Partner A"
```

## Style
Plain words. No em or en dashes in skill text, examples or the checker's messages. Examples are invented and name no company or person.
