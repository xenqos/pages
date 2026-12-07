In the attached file 

1. After each line of hanzi add line with pinyin. Enclose the pinyin line in %[clPinYin|PINYIN] PINYIN is the whole line.

1.
For each hanzi on the odd line take its pinyin on even line.

2.
Enclose hanzi into this markdown:

£X[Y]

where X is one of 1,2,3,4,5 tones and Y is hanzi itself.

3.
Check if each hanzi has proper pinyin. Correct, if needed.
Enclose the pinyin in %[clPinYin|Z], where Z is pinyin.

4.
Find the English translation from CC-CEDICT. The translation must be one to max two words.

5.
Output results of #2-#4 in one line enclosed thusly:

The first field is hanzi, the second field is pinyin, the third field is translation.
Fields are divided by pipes - | and pipes are at the beginning and the end.

This is an example:

|£2[人]|rén|person|

6.
After procesing ten hanzi output '---' on a separate line.


==================================================

Check pinyin of each hanzi in the attached file. Add the translation in Russian after the English translation. Pipe is the delimiter.  Keep the Russian translation to one-two words.
If you can use the Russian translation from БКРС (Большой Китайско Русслий Словарь) https://bkrs.info/
Keep the Russian translation to one-two words. Add words only when you deal with quantifiers.

==================================================



