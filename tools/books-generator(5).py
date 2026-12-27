#!/usr/bin/env python
# ------------------------------------------------------------------------------

import os
import re
import sys

# ------------------------------------------------------------------------------

DIR_PREFIX = "../../zones"
DIR_TEMPLATES = "../../templates"
DIR_NAME_PAGES = "pages"
DIR_NAME_SOURCES = "sources"
DIR_NAME_SOUNDS = "sounds"
FILE_NAME_INDEX = "index.html"
FILE_NAME_PAGE = "page.html"

FILE_BOOKS_INDEX = "./books.txt"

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


template_cache = {}


def get_template(template_name):
    if template_name in template_cache:
        return template_cache[template_name]

    file_name = f"{DIR_TEMPLATES}/{template_name}"
    with open(file_name, encoding="utf-8", newline="") as file:
        file_content = file.read().replace('"', "'")

    template_cache[template_name] = file_content
    return file_content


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


# ------------------------------------------------------------------------------

if __name__ == "__main__":
    main()
