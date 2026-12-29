------------------------------------------------------------------------

shelter 盾; 盾 

Both spaces in that string are No-Break Space (U+00A0, NBSP):

Quick details
Unicode: U+00A0 (NO-BREAK SPACE)
UTF-8 bytes: C2 A0
Python / regex escape: \u00a0 (or \xa0)
HTML entity: &nbsp;

------------------------------------------------------------------------

SELECT zi FROM hanzi WHERE etymology_hint_en LIKE '%"%';
SELECT zi FROM hanzi WHERE translation_en LIKE '%"%';

UPDATE hanzi SET etymology_hint_en = etymology_hint_ru;
UPDATE hanzi SET translation_en = translation_ru;

------------------------------------------------------------------------

Translate from English to Russian the attached csv file.
If there are the Chinese characters in the cell, do not translate them.
Output the result in the same csv format as the source file: 
Mandatory enclose the 2nd and the 3rd fields in double quotes. Regardless if the fields are empty.
Do not output the result on the screen. Prepare the csv file and present the download link.

------------------------------------------------------------------------

Write a python script that reads a csv file 0001-0500-ru.csv. The schema of the file is:

"rank"              INTEGER NOT NULL UNIQUE
"translation_ru"    TEXT
"etymology_hint_ru" TEXT

It UPDATES 'hanzi.sqlite' database WHERE 'rank' is equal the 1st field in the csv file. 
The database fields are:
The 2nd field in the csv file is "translation_ru".
The 3nd field in the csv file is "etymology_hint_ru".

------------------------------------------------------------------------
