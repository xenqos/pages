Compile a balanced list of 50 high-utility Chinese characters (hanzi) for studying modern Mandarin, prioritizing core grammar/particles, high-frequency verbs, everyday nouns/modifiers, and productive compound morphemes over niche scenery or rare terms.

Follow these formatting rules:
1. Output one entry per line in this pipe-delimited structure (with no trailing pipe at the end of the line):
   |£X[TRAD]   £X[SIMP]|pinyin|english|russian
   where X = tone number (1–5, with 5 for neutral tone).
2. Traditional vs. simplified rule:
   - If a character has distinct traditional and simplified forms, put the traditional form first, followed by `   ` and the simplified form (with its tone tag `£X[...]`), as in `|£2[國]   £2[国]|guó|country|страна`.
   - If the traditional and simplified forms are identical, include only the single `£X[CHAR]` form.
3. Keep the English gloss concise (1–3 words or short semicolon-separated senses) and provide a concise, BKRS-aligned Russian translation.
4. Group entries logically and insert `---` on its own line after every 10 hanzi.


