"""Reproduce nbconvert #1627 and compare the exporter with Pandoc alone.

Install nbconvert and docutils, put pandoc on PATH, then run this file.
"""
from html.parser import HTMLParser

from docutils.core import publish_parts
from nbformat.v4 import new_markdown_cell, new_notebook

from nbconvert.exporters.rst import RSTExporter
from nbconvert.utils.pandoc import pandoc


class Targets(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.fragments = set()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if tag == "a" and attrs.get("href", "").startswith("#"):
            self.fragments.add(attrs["href"][1:])


def inspect(rst):
    targets = Targets()
    targets.feed(publish_parts(rst, writer_name="html5")["html_body"])
    return targets.fragments, targets.ids


if __name__ == "__main__":
    cells = ["[A1](#A1) and [lowercase control](#a1)", "### A1"]
    notebook = new_notebook(cells=[new_markdown_cell(source) for source in cells])
    exported, _ = RSTExporter().from_notebook_node(notebook)
    direct = "\n\n".join(pandoc(source, "markdown", "rst") for source in cells)
    for name, result in [("nbconvert", exported), ("Pandoc alone", direct)]:
        fragments, ids = inspect(result)
        print(f"{name}: fragments={sorted(fragments)}, heading IDs={sorted(ids)}")
        assert "a1" in fragments & ids
        assert fragments - ids == {"A1"}, "The reported case has changed"
