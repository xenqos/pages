#!/usr/bin/env python
# ------------------------------------------------------------------------------

import functools
import os
import re
import sys

# ------------------------------------------------------------------------------

DIR_PREFIX = "../zones"
DIR_TEMPLATES = "../templates"
DIR_NAME_PAGES = "pages"
DIR_NAME_SOURCES = "sources"
DIR_NAME_SOUNDS = "sounds"
FILE_NAME_INDEX = "index.html"
FILE_NAME_PAGE = "page.html"

FILE_BOOKS_INDEX = "../data/config-files/books-generator.txt"

EXT_HTML = "html"
EXT_SOUND = ""
EXT_CODECS = ("opus", "aac", "m4a", "mp3")

# -----------------------------------------------------------


def parse_line(line):
    fields = line.removesuffix("\n").split(";")

    while fields and fields[-1] == "":
        fields.pop()

    return [field.strip() for field in fields]


def read_books(file_name):
    with open(file_name, encoding="utf-8", newline="\n") as file:
        return [
            parse_line(line)
            for line in file
            if line.strip() and not line.lstrip().startswith("#")
        ]


@functools.cache
def get_template(template_name):
    file_name = f"{DIR_TEMPLATES}/{template_name}"
    with open(file_name, encoding="utf-8", newline="") as file:
        return file.read().replace('"', "'")


def get_index(path, title):
    print(path, title)

    file_index = f"{DIR_PREFIX}/{path}/{FILE_NAME_INDEX}"

    # Keep an existing index that is already a full HTML document
    if os.path.exists(file_index):
        with open(file_index, "rb") as file:
            if b"<!DOCTYPE html>" in file.read():
                return

    dir_sources = f"{DIR_PREFIX}/{path}/{DIR_NAME_SOURCES}"
    content = "<span class='clIndex'>\n"

    for name in sorted(os.listdir(dir_sources)):
        if re.fullmatch(r"\.+", name):
            continue

        file_name = f"{dir_sources}/{name}"
        with open(file_name, encoding="utf-8", newline="") as file:
            file_content = f"\n{file.read()}\n"

        if "#~~#\n" in file_content:
            content += "<br>\n"

        for level in range(1, 7):
            marks = "#" * level
            match = re.search(rf"{marks} (.*?) {marks}\n", file_content)
            if match:
                content += f"<h{level}>{match[1]}</h{level}>\n"

        file_content = re.sub(r"s\[(.*?)\]", r"<small>\1</small>", file_content)

        name_noext = re.sub(r"\.[^.]+$", "", name)
        match = re.search(r"\n# (.*)\n", file_content)
        link_text = match[1] if match else file_name
        content += f"<a href='./pages/{name_noext}.html'>{link_text}</a><br>\n"

    content += "</span>\n"

    variables = {"title": title, "content": content}
    page = re.sub(
        r"\$\{(\w+)\}",
        lambda m: variables.get(m[1], ""),
        get_template(FILE_NAME_INDEX),
    )

    with open(file_index, "w", encoding="utf-8", newline="") as file:
        file.write(page)


def get_markdown(source_content):
    def sub(pattern, repl, flags=0):
        nonlocal source_content
        source_content = re.sub(pattern, repl, source_content, flags=flags)

    # Add LF at ^ and $
    source_content = f"\n{source_content}\n"

    # Quotes
    sub(r'"', "&quot;")

    # Unordered and Ordered Lists
    def make_list(tag):
        def callback(m):
            # Like Perl, do not match the empty position after a trailing LF
            items = re.sub(r"(?:\A|^(?!\Z))(.*?)$", r"<li>\1</li>", m[1], flags=re.M)
            return f"<{tag}>\n{items}\n</{tag}>"

        return callback

    sub(r"\[-\n(.*?)\n-\]", make_list("ul"), re.S)
    sub(r"\[\+\n(.*?)\n\+\]", make_list("ol"), re.S)

    # Pre and Pre Code
    def keep_lines(text):
        return text.replace("\n", "REMOVE_PRECODE\n")

    sub(r"\[\*\n(.*?)\n\*\]", lambda m: f"<pre>{keep_lines(m[1])}</pre>", re.S)
    sub(r"\[\?\n(.*?)\n\?\]", lambda m: f"<pre><code>{keep_lines(m[1])}</code></pre>", re.S)

    # Blockquote
    sub(r"\[!\n(.*?)\n!\]", r"<blockquote>\n\1\n</blockquote>", re.S)

    # Details
    sub(r"\[@ \((.*?)\)\n(.*?)\n@\]", r"<details><summary>\1</summary>\2</details>", re.S)

    # Links
    sub(r"£([1-5])\[(.*?)\]", r"<span class='t\1'><a onclick='fncOnLoad(this);'>\2</a></span>")
    sub(r"!\[(.*?)\|(.*?)\]", r"<a target='_blank' rel='noreferrer' class='clLinkBlue' href='\2'>\1</a>")

    # Styles
    sub(r"&\[(.*?)\|(.*?)\]", r"<q class='\1'>\2</q>")
    sub(r"%\[(.*?)\|(.*?)\]", r"<span class='\1'>\2</span>")
    sub(r"s\[(.*?)\]", r"<small>\1</small>")

    # Images
    sub(r"\^\[(.*?)\|(.*?)\]", r"<a target='_blank' href='../images/\1/\2'><img class='clImageThumb' alt='\1' src='../images/\1/\2'></a>")
    sub(r"\^\[(.*?)\]", r"<a target='_blank' href='../images/\1'><img class='clImageThumb' src='../images/\1'></a>")
    sub(r"@\[(.*?)\]", r"<img class='clImageThumb' src='../images/\1'>")

    # Audio
    sub(r"¢\[(.*?)\]", r"<span class='clHanziSound'><a href='#' data-hanzi-sound='\1'>\1</a></span>", re.S)
    sub(
        r"\*\[(.*?)\]",
        r"<audio id='\1' src='../sounds/\1' preload='auto'></audio>" "\n"
        r"<span class='clAudio'><span class='clNavRewind' onclick='fncRewindTrack(&quot;\1&quot;)'></span>"
        r"<span class='clNavPlay' onclick='fncPlayTrack(&quot;\1&quot;)'></span></span>",
        re.S,
    )

    # Video
    sub(
        r"=\[(.*?),(.*?)\]",
        r"<video id='\1' src='../videos/\1' poster='../images/\2' controls loop preload='auto'></video>" "\n",
        re.S,
    )

    # Table ¦ U00A6
    def make_table(head, attributes):
        h = re.escape(head)

        def callback(m):
            rows = m[1]
            rows = re.sub(rf"^{h}(.*?){h}$", r"<tr><th>\1</th></tr>", rows, flags=re.M)
            rows = re.sub(r"^\|>(.*?)\|$", r"<tr><td class='tar'>\1</td></tr>", rows, flags=re.M)
            rows = re.sub(r"^\|(.*?)\|$", r"<tr><td>\1</td></tr>", rows, flags=re.M)
            rows = rows.replace(head, "</th><th>").replace("|", "</td><td>")
            return f"<div class='clOverflow'><table{attributes}>{rows}</table></div>"

        return callback

    sub(r"\[\|\n(.*?)\n\|\]", make_table("¦", ""), re.S)
    sub(r"\[\|-\n(.*?)\n\|\]", make_table("^", " class='clNoBorder'"), re.S)

    # If Then Elsif Else
    for word in ("if", "then", "elseif", "else"):
        sub(rf"^{word}\n(.*?)\n", rf"<b>{word.upper()}</b>\n&ensp;\1\n", re.M)
    sub(r"^endif\n", "<b>ENDIF</b>\n", re.M)

    # Bold and Italic
    sub(r"\*{2}(.*?)\*{2}", r"<b>\1</b>")
    sub(r"_{2}(.*?)_{2}", r"<i>\1</i>")

    # Horizontal Line
    sub(r"\n-{3,}?\n", "\n<hr class='clHr'>\n")

    # Headers
    for level in range(6, 0, -1):
        marks = "#" * level
        sub(rf"^{marks} (.*?) {marks}\n", "", re.M)

    for level in range(6, 0, -1):
        marks = "#" * level
        sub(rf"^{marks} (.*?)$", rf"<h{level}>\1</h{level}>", re.M)

    # Indentation
    for level in range(3, 0, -1):
        sub(rf"^{'>' * level} (.*)$", "&ensp;" * level + r"\1", re.M)

    # Whitespace
    sub(r"‡", "&emsp;")
    sub(r"†", "&ensp;")

    # Linguistics Styles
    sub(r"^\|(.*?)\|(.*?)\|(.*?)\|(.*?)$", r"<p class='r'>\1</p><p class='z1'>\2</p><p class='z2'>\3</p><p class='z3'>\4</p>\n", re.M)
    sub(r"^\|(.*?)\|(.*?)\|(.*?)$", r"<p class='r'>\1</p><p class='x'>\2</p><p class='y'>\3</p>\n", re.M)
    sub(r"^\|\|(.*?)\|(.*?)\|(.*?)$", r"<p class='r'>\1</p><p class='x'>\2</p><p class='y'>\3</p>\n", re.M)
    sub(r"\|\|(.*?)\n(.*?)\n", r"<p class='r'>\1</p><p class='y'>\2</p>\n", re.M)
    sub(r"^\|(.*?)/(.*?)/(\s*)\|(.*?)\|(.*?)$", r"<p class='r'>\1 <span class='f'>\2</span></p><p class='x'>\4</p><p class='y'>\5</p>\n", re.M)

    # Mathjax
    sub(r"\[\$(.*?)\$\]", r"<div class='clOverflow'>" "\n" r"$$\1$$" "\n" r"</div>", re.S)
    sub(r"\n\$<br>\n<br>", "\n$\n")
    sub(r"\n\$<br>", "\n$")
    sub(r"\n</div><br>\n<br>", "\n</div>\n")
    sub(r"\n</div><br>", "\n</div>\n")

    # Cleaning
    source_content = re.sub(r"^\n(.*?)\n$", r"\1", source_content, count=1, flags=re.S)

    for pattern, repl in (
        (r"\n", "<br>\n"),
        (r"<br>\n<ul>", "\n<ul>"),
        (r"<br>\n<ol>", "\n<ol>"),
        (r"<ul><br>", "<ul>"),
        (r"<ol><br>", "<ol>"),
        (r"</li><br>", "</li>"),
        (r"</ul><br>\n<br>", "</ul>\n"),
        (r"</ul><br>", "</ul>\n"),
        (r"</ol><br>\n<br>", "</ol>\n"),
        (r"</ol><br>", "</ol>\n"),
        (r"</pre><br>", "</pre>\n"),
        (r"<br>\n<div class='clOver", "<br>\n<div class='clOver"),
        (r"</tr><br>", "</tr>"),
        (r"<table><tr>", "\n<table>\n<tr>\n"),
        (r"</table></div><br>", "\n</table>\n</div>\n"),
        (r"<br>\n<h", "\n<h"),
        (r"([1-6])><br>\n<br>", r"\1>\n"),
        (r"([1-6])><br>", r"\1>"),
        (r"clHr'>(\n+)<br>", "clHr'>\n"),
        (r"clHr'><br>", "clHr'>\n"),
        (r"REMOVE_PRECODE<br>", ""),
        (r"REMOVE_BR<br>", ""),
        (r"</details><br>", "</details>\n"),
        (r"</div><br>\n<br>", "</div>\n"),
        (r"</div>\n\n<br>", "</div>\n"),
        (r"</div><br>\n", "</div>\n"),
        (r"</blockquote><br>\n<br>", "</blockquote>\n"),
        (r"</blockquote><br>", "</blockquote>"),
        (r"<br>\n<blockquote>", "\n<blockquote>"),
        (r"<blockquote><br>", "<blockquote>"),
        (r"<br>\n<pre>", "\n<pre>"),
        (r"</pre>\n\n<br>", "</pre>\n"),
        (r"</p><br>\n<br>", "</p>"),
        (r"</p><br>", "</p>"),
        (r"</a><br>\n<br>", "</a><br>\n"),
        (r"--><br>", "-->"),
        (r"-->\n<br>", "-->"),
        (r"\$\$<br>", "$$"),
        (r"<div class='clOverflow'><br>", "<div class='clOverflow'>"),
        # Remove Index Break
        (r"#~~#<br>", ""),
        # Hard Break
        (r"~~", "<br>"),
    ):
        sub(pattern, repl)

    return source_content


def get_pages(path, title):
    dir_sources = f"{DIR_PREFIX}/{path}/{DIR_NAME_SOURCES}"
    files = sorted(
        name for name in os.listdir(dir_sources) if not re.fullmatch(r"\.+", name)
    )
    files_count = len(files)
    width = len(str(files_count)) if files_count <= 999 else 4

    dir_pages = f"{DIR_PREFIX}/{path}/{DIR_NAME_PAGES}"
    if not os.path.isdir(dir_pages):
        os.mkdir(dir_pages)

    dir_sounds = f"{DIR_PREFIX}/{path}/{DIR_NAME_SOUNDS}"

    for name in files:
        name_noext = re.sub(r"\.[^.]+$", "", name)

        with open(f"{dir_sources}/{name}", encoding="utf-8", newline="") as file:
            source_content = file.read()

        ext_sound = next(
            (
                ext
                for ext in EXT_CODECS
                if os.path.exists(f"{dir_sounds}/{name_noext}.{ext}")
            ),
            EXT_SOUND,
        )

        # Leading number of the file name, 0 if there is none (as Perl int())
        number = re.match(r"\s*([+-]?\d+)", name_noext)
        page_curr = int(number[1]) if number else 0

        if page_curr == 1:
            page_prev, page_next = files_count, page_curr + 1
        elif page_curr == files_count:
            page_prev, page_next = files_count - 1, 1
        else:
            page_prev, page_next = page_curr - 1, page_curr + 1

        page_curr, page_prev, page_next = (
            f"{n:0{width}d}" for n in (page_curr, page_prev, page_next)
        )

        math_tag = ""
        if "$" in source_content:
            math_tag = (
                "<script>MathJax={tex: {inlineMath: [['$', '$'], ['((', '))']], "
                "processEscapes: true}};</script>\n"
                "  <script id='MathJax-script' async "
                "src='https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js'></script>"
            )

        audio_tag = ""
        button_audio = ""
        if ext_sound:
            audio_tag = f"<audio id='idTrack' src='../sounds/{page_curr}.{ext_sound}' preload='auto'></audio>"
            button_audio = (
                "<span class='clNavRewind' onpointerdown='fncRewindTrack(&quot;idTrack&quot;, event)'></span>"
                "<span class='clNavPlay' onpointerdown='fncPlayTrack(&quot;idTrack&quot;, event)'></span> "
            )

        variables = {
            "title": title,
            "content": get_markdown(source_content),
            "math_tag": math_tag,
            "audio_tag": audio_tag,
            "button_audio": button_audio,
            "page_prev": page_prev,
            "page_next": page_next,
            "ext_html": EXT_HTML,
        }
        page = re.sub(
            r"\$\{(\w+)\}",
            lambda m: variables.get(m[1], ""),
            get_template(FILE_NAME_PAGE),
        )

        file_page = f"{dir_pages}/{name_noext}.{EXT_HTML}"
        with open(file_page, "w", encoding="utf-8", newline="") as file:
            file.write(page)


def main():
    sys.stdout.reconfigure(encoding="utf-8")

    for book in read_books(FILE_BOOKS_INDEX):
        if len(book) < 3:
            continue

        path, status, title = book[:3]
        if status == "0":
            continue

        # print(f"{path} - {title}")
        get_index(path, title)
        get_pages(path, title)


# ------------------------------------------------------------------------------

if __name__ == "__main__":
    main()
