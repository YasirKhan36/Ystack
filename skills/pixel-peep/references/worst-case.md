# Worst-case data

Demo data is picked to make a design look good. Replace it, one field at a time, with the worst values a real user could produce.

- **Plausible or schema-backed.** Use a realistic value from the tables below, or the longest value the validation schema, database column, or API contract accepts. Never a random string like `aaaa…`. If you find no limit, say so as a finding.
- **Through the data entry point.** Change the story, mock, fixture, dev seed, or test-page props the project already uses. Never edit markup or CSS to cause a break.
- **Spread the failures.** Mix them across the first visible rows, as real data does. Also render empty (0 items), one (1 item, every count at 1), and huge (1,000+ rows when unpaginated).
- **Temporary.** Revert it before finishing. Add no toggle. Keep a fixture only if the user asks.

## Values

| Field | Values |
|---|---|
| Names | `Aleksandra Wiśniewska-Kowalczyk`, `Christopher Alexander Montgomery III`, `Jo`, `J`, `Đặng Thị Ngọc Hân`, `王秀英`, `نور الهدى عبد الرحمن`, `🦊 Fox`, `👩🏽‍💻 Priya`, `  Sam   Lee `, missing |
| Emails, URLs, IDs | `bartholomew.fitzgerald@northwind-industries-holdings.example.com`, `a@b.test`, `first.last+billing@example.com`, a 100-character URL with a query string, a UUID, `Q3 Board Deck — FINAL (revised) v12 [approved].pdf` |
| Labels and copy | `Senior Product Design Engineer, Platform Infrastructure`, `Benachrichtigungseinstellungen`, French or German copy about 30% longer, twelve tags, empty or whitespace title, `<script>alert(1)</script>`, `&amp;`, a newline in a one-line field, a 2,000-character paste |
| Numbers | `0`, `1`, `1284`, `1000000`, `12345678.9` as currency, `-42.5`, `0.1 + 0.2`, `142%`, `null`, `NaN`, a live value going from `99` to `100`, another locale's separators |
| Collections | 0, 1, exactly the page size, page size + 1, 1,000+, one item ten times larger than the rest, items with identical names |
| Time | now, 12 days ago, 3 years ago, a future date, `1970-01-01`, a time that falls on a different day in UTC |
| Media | an avatar URL that 404s, no avatar, a 4000×200 image, a 200×4000 image, a dark transparent logo on a dark theme, a slow image |
| States | loading, an API error, partial optional fields, every enum value at once, no permission, the current user in the list |

## What breaks, and the usual fix

| What you see | Cause | Fix |
|---|---|---|
| Avatar or icon squished into an oval | Flex child shrinking | `flex-shrink: 0` |
| Text overflows instead of wrapping or truncating | Flex or grid child at `min-width: auto` | `min-width: 0`, or `minmax(0, 1fr)` |
| Email or URL runs past the edge | No break opportunities | `overflow-wrap: anywhere` |
| Trailing action pushed off-screen | Middle content took the space | `min-width: 0` on the middle, `flex-shrink: 0` on the action |
| Badge wraps onto two lines | Badge allowed to shrink | `white-space: nowrap; flex-shrink: 0` |
| Wrong initials (`CI`, `�`) | `split(' ')[0][0]` | Grapheme-aware initials (`Intl.Segmenter`), skip suffixes, fall back to an icon |
| "1 members" | Hardcoded plural | `Intl.PluralRules` |
| Numbers jitter as they update | Proportional digits | `tabular-nums` |
| `NaN`, `undefined`, `0.30000000000000004` | Raw value rendered | Guard null, `Intl.NumberFormat` |
| Diacritics clipped | Tight `line-height` with `overflow: hidden` | Looser line height, no clipping |
| Broken-image icon | No error fallback | Fall back to initials; `object-fit: cover` |
| Truncated text can't be read | Ellipsis only | `title` or tooltip, and the full value in a detail view |
| Raw `<b>`, `&amp;`, or `**text**` | Wrong escaping layer | Escape once, at render |
| 1,000 rows stutter | Every row rendered | Virtualize or paginate |
