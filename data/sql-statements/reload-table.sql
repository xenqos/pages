CREATE TABLE hanzi_tmp (
    rank                INTEGER NOT NULL UNIQUE,
    zi                  TEXT PRIMARY KEY,
    zi_type             TEXT CHECK (zi_type IN ('T', 'S')),
    zi_alternative      TEXT,
    zi_variant          TEXT,
    tone                TEXT NOT NULL CHECK("tone" IN ('1', '2', '3', '4', '5')),
    pinyin              TEXT,
    radical             TEXT,
    decomposition       TEXT,
    translation_en      TEXT,
    translation_ru      TEXT,
    etymology_type      TEXT,
    etymology_semantic  TEXT,
    etymology_phonetic  TEXT,
    etymology_hint_en   TEXT,
    etymology_hint_ru   TEXT,
    matches             TEXT,
    strokes             TEXT,
    medians             TEXT,
    radStrokes          TEXT
);

CREATE INDEX idx_hanzi_tmp_rank ON hanzi_tmp (rank);
CREATE INDEX idx_hanzi_tmp_zi ON hanzi_tmp (zi);

BEGIN TRANSACTION;

INSERT INTO hanzi_tmp (
    rank,
    zi,
    zi_type,
    zi_alternative,
    zi_variant,
    tone,
    pinyin,
    radical,
    decomposition,
    translation_en,
    translation_ru,
    etymology_type,
    etymology_semantic,
    etymology_phonetic,
    etymology_hint_en,
    etymology_hint_ru,
    matches
)
SELECT
    rank,
    zi,
    zi_type,
    zi_alternative,
    zi_variant,
    tone,
    pinyin,
    radical,
    decomposition,
    translation_en,
    translation_ru,
    etymology_type,
    etymology_semantic,
    etymology_phonetic,
    etymology_hint_en,
    etymology_hint_ru,
    matches
FROM hanzi;

COMMIT;


-- 3. Drop the old table and rename the new one
DROP TABLE hanzi;
ALTER TABLE hanzi_tmp RENAME TO hanzi;


