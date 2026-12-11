#!/usr/bin/env python3
"""Export the published Hugo learning paths as one PDF and one EPUB."""

import argparse
import base64
import csv
import hashlib
import shutil
import subprocess
import sys
import tempfile
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urljoin, urlsplit
from zipfile import ZipFile

from lxml import etree, html
from playwright.sync_api import Error as BrowserError, sync_playwright


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
TITLE = "Software Engineering Learning Paths"
STEM = "learning-paths"
READING_NOTE = (
    "The PDF edition runs to more than 3,000 pages. Use the table of contents to jump to the "
    "topics that interest you or help in your role. Read a single section or follow a whole "
    "learning path at your own pace. Feel free to skip anything you don’t need right now."
)


@dataclass(frozen=True)
class Chapter:
    source: Path
    title: str
    url: str

    @property
    def path(self):
        return self.source.parts[2]

    @property
    def overview(self):
        return self.source.stem == "_index"

    @property
    def anchor(self):
        return f"path-{self.path}" if self.overview else f"path-{self.path}--{self.source.stem}"

    def fragment(self, fragment):
        return f"heading-{self.anchor}--{fragment}"


def run(*arguments, capture=False):
    return subprocess.run(arguments, cwd=ROOT, check=True, text=True, capture_output=capture)


def published_paths():
    listing = run("hugo", "list", "published", capture=True).stdout
    paths = []
    lessons = defaultdict(list)
    landing = None
    for row in csv.DictReader(listing.splitlines()):
        filename = Path(row["path"])
        if filename == Path("content/paths/_index.md"):
            landing = row["permalink"]
        if row["section"] != "paths" or filename == Path("content/paths/_index.md"):
            continue
        if len(filename.parts) != 4:
            raise ValueError(f"Unexpected learning-path layout: {filename}")
        chapter = Chapter(filename, row["title"], row["permalink"])
        if chapter.overview:
            paths.append(chapter)
        else:
            lessons[chapter.path].append(chapter)
    if not landing or not paths or set(lessons) != {path.path for path in paths}:
        raise ValueError("The published Hugo pages do not match the learning-path structure.")
    return landing, [(path, lessons[path.path]) for path in paths]


def site_file(site, landing, url):
    base = urlsplit(urljoin(landing, "../"))
    address = urlsplit(url)
    if address.netloc != base.netloc or not address.path.startswith(base.path):
        return None
    relative = unquote(address.path.removeprefix(base.path))
    target = (site / relative).resolve()
    if not target.is_relative_to(site):
        raise ValueError(f"Site asset escapes the build directory: {url}")
    return target / "index.html" if target.is_dir() else target


def route(url):
    address = urlsplit(url)
    return address.netloc, address.path.rstrip("/")


def append(parent, tag, text=None, **attributes):
    element = html.Element(tag, attrib=attributes)
    element.text = text
    parent.append(element)
    return element


def extract(chapter, site, landing, targets):
    source = site_file(site, landing, chapter.url)
    articles = html.parse(str(source)).xpath(
        '//article[contains(concat(" ", normalize-space(@class), " "), " book-article ")]'
    )
    if len(articles) != 1:
        raise ValueError(f"Expected one lesson article in {source}")
    article = articles[0]
    article.tag = "div"
    article.set("class", "chapter")
    for element in article.xpath(".//script | .//style | .//a[contains(@class, 'book-anchor')]"):
        element.drop_tree()
    for element in article.xpath(".//details | .//summary"):
        element.tag = "div" if element.tag == "details" else "strong"
    for element in article.xpath(".//*[@id]"):
        element.set("id", chapter.fragment(element.get("id")))

    first = next(iter(article), None)
    if first is not None and first.tag == "h1" and first.text_content().strip() == chapter.title:
        if first.get("id"):
            anchor = first.get("id")
            first.tag = "span"
            first.clear(keep_tail=True)
            first.set("id", anchor)
        else:
            first.drop_tree()
    for heading in article.xpath(".//h1 | .//h2 | .//h3 | .//h4 | .//h5 | .//h6"):
        heading.tag = f"h{min(6, max(3, int(heading.tag[1:]) + 1))}"
    for link in article.xpath(".//a[@href]"):
        absolute = urljoin(chapter.url, link.get("href"))
        address = urlsplit(absolute)
        target = targets.get(route(absolute))
        if target and address.scheme in {"http", "https"} and not address.query:
            fragment = unquote(address.fragment)
            link.set("href", "#" + (target.fragment(fragment) if fragment else target.anchor))
        else:
            link.set("href", absolute)
    for image in article.xpath(".//img[@src]"):
        absolute = urljoin(chapter.url, image.get("src"))
        target = site_file(site, landing, absolute)
        if target and target.is_file():
            image.set("src", str(target))
        else:
            link = html.Element("a", href=absolute)
            link.text = image.get("alt") or "View image online"
            image.getparent().replace(image, link)
    return article


def render_diagrams(book, site, work, browser):
    diagrams = defaultdict(list)
    for element in book.xpath('//pre[contains(concat(" ", normalize-space(@class), " "), " mermaid ")]'):
        diagrams[element.text_content().strip()].append(element)
    if not diagrams:
        return

    images = work / "diagrams"
    images.mkdir()
    rendered = 0
    page = browser.new_page(viewport={"width": 1200, "height": 900}, device_scale_factor=1.5)
    page.route("**/*", lambda resource: resource.abort())
    page.set_content("""<!doctype html><meta charset="utf-8">
        <style>
        body { margin: 0; background: white; }
        #diagram { display: inline-block; padding: 8px; max-width: 1140px; }
        #diagram svg { display: block; height: auto; }
        </style>
        <div id="diagram"></div>""")
    page.add_script_tag(path=str(site / "mermaid.min.js"))
    page.evaluate("""() => mermaid.initialize({
        startOnLoad: false, securityLevel: "strict", suppressErrorRendering: true,
        theme: "neutral", fontFamily: "Arial, sans-serif",
    })""")
    print(f"Rendering {len(diagrams)} distinct Mermaid diagrams...", flush=True)
    for number, (source, elements) in enumerate(diagrams.items()):
        identifier = hashlib.sha256(source.encode()).hexdigest()[:16]
        image = images / f"diagram-{identifier}.png"
        try:
            page.evaluate("""async ({id, source}) => {
                const target = document.querySelector("#diagram");
                target.replaceChildren();
                const {svg} = await mermaid.render(id, source);
                target.innerHTML = svg;
            }""", {"id": f"mermaid-{number}", "source": source})
            svg = page.locator("#diagram svg")
            label = svg.locator("title").all_text_contents()
            svg.screenshot(path=image, timeout=5000, animations="disabled")
        except BrowserError:
            if page.is_closed():
                raise
            for element in elements:
                element.set("class", "diagram-source")
            continue
        for element in elements:
            figure = html.Element("figure", attrib={"class": "diagram"})
            alternative = label[0] if label else "Mermaid diagram"
            append(figure, "img", src=str(image), alt=alternative)
            element.getparent().replace(element, figure)
            rendered += 1
    page.close()
    total = sum(len(elements) for elements in diagrams.values())
    if not rendered:
        raise ValueError("Mermaid rendered no diagrams. Check the browser and the Hugo theme assets.")
    print(f"Rendered {rendered} of {total} diagrams. {total - rendered} kept as Mermaid source.", flush=True)


def render_epub_cover(browser, cover, output):
    page = browser.new_page(viewport={"width": 576, "height": 864})
    page.route("**/*", lambda resource: resource.abort())
    style = (SCRIPTS / "ebook-print.css").read_text(encoding="utf-8")
    markup = html.tostring(cover, encoding="unicode")
    # Match the PDF margins. The EPUB cover is an image, so omit the web link.
    page.set_content(f"""<!doctype html><meta charset="utf-8">
        <style>
        {style}
        body {{ padding: 0 0.53in; background: white; }}
        .cover a {{ display: none; }}
        </style>
        {markup}
    """)
    page.locator(".cover-logo").evaluate("image => image.decode()")
    page.evaluate("document.fonts.ready")
    page.screenshot(path=output)
    page.close()


def add_epub_reading_note(source, output):
    with ZipFile(source) as book:
        container = etree.fromstring(book.read("META-INF/container.xml"))
        package_path = container.xpath("//*[local-name()='rootfile']/@full-path")[0]
        package = etree.fromstring(book.read(package_path))
        nav_href = next(item.get("href") for item in package.xpath("//*[local-name()='manifest']/*")
                        if "nav" in item.get("properties", "").split())
        nav_path = str(PurePosixPath(package_path).parent / unquote(nav_href))
        document = etree.fromstring(book.read(nav_path))
        toc = document.xpath("//x:nav[@epub:type='toc']", namespaces={
            "x": "http://www.w3.org/1999/xhtml",
            "epub": "http://www.idpf.org/2007/ops",
        })[0]
        # An EPUB TOC nav accepts a heading and list. Keep the note beside it.
        note = etree.Element("{http://www.w3.org/1999/xhtml}p", {"class": "reading-note"})
        note.text = READING_NOTE
        toc.addprevious(note)
        nav = etree.tostring(document.getroottree(), encoding="utf-8", xml_declaration=True)
        with ZipFile(output, "w") as updated:
            for entry in book.infolist():
                updated.writestr(entry, nav if entry.filename == nav_path else book.read(entry))


def write_html(path, document):
    path.write_bytes(html.tostring(document, encoding="utf-8", doctype="<!doctype html>"))


def export(work, output, channel):
    site = work / "site"
    run("hugo", "--environment", "production", "--destination", str(site), "--noBuildLock")
    landing, paths = published_paths()
    chapters = [chapter for path, lessons in paths for chapter in (path, *lessons)]
    targets = {route(chapter.url): chapter for chapter in chapters}
    if len(targets) != len(chapters) or len({chapter.anchor for chapter in chapters}) != len(chapters):
        raise ValueError("The learning paths contain duplicate chapter URLs or IDs.")

    document = html.Element("html", lang="en")
    head = append(document, "head")
    append(head, "meta", charset="utf-8")
    append(head, "title", TITLE)
    body = append(document, "body")
    for chapter in chapters:
        append(body, "h1" if chapter.overview else "h2", chapter.title, id=chapter.anchor,
               **{"class": "path-title" if chapter.overview else "lesson-title"})
        body.append(extract(chapter, site, landing, targets))

    logo = base64.b64encode((site / "logo.svg").read_bytes()).decode("ascii")
    front = html.Element("div", attrib={"class": "front-matter"})
    cover = append(front, "div", **{"class": "cover"})
    append(cover, "img", src=f"data:image/svg+xml;base64,{logo}", alt="",
           **{"class": "cover-logo"})
    append(cover, "p", TITLE, **{"class": "cover-title"})
    append(cover, "p", f"{len(paths)} learning paths · {len(chapters) - len(paths)} sections")
    append(cover, "a", "Read online", href=urljoin(landing, "../"))

    epub_cover = work / "cover.png"
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel=channel)
        render_epub_cover(browser, cover, epub_cover)
        render_diagrams(body, site, work, browser)
        browser.close()

    ebook_html = work / "ebook.html"
    write_html(ebook_html, document)
    pandoc_epub = work / "pandoc.epub"
    epub = work / f"{STEM}.epub"
    print("Writing EPUB...", flush=True)
    run("pandoc", str(ebook_html), "--from=html", "--to=epub3", "--toc", "--toc-depth=2",
        "--split-level=2", "--metadata", f"title={TITLE}", "--metadata", "lang=en",
        "--epub-cover-image", str(epub_cover), "--epub-title-page=false",
        "--css", str(SCRIPTS / "ebook.css"), "--output", str(pandoc_epub))
    add_epub_reading_note(pandoc_epub, epub)

    append(front, "p", READING_NOTE, **{"class": "reading-note"})
    contents = append(front, "nav", **{"class": "contents"})
    append(contents, "h1", "Contents")
    path_list = append(contents, "ul")
    for overview, lessons in paths:
        item = append(path_list, "li")
        append(item, "a", overview.title, href=f"#{overview.anchor}")
        lesson_list = append(item, "ul")
        for lesson in lessons:
            append(append(lesson_list, "li"), "a", lesson.title, href=f"#{lesson.anchor}")
    body.insert(0, front)
    pdf_html = work / "print.html"
    write_html(pdf_html, document)
    pdf = work / f"{STEM}.pdf"
    print("Writing PDF...", flush=True)
    run("weasyprint", "--stylesheet", str(SCRIPTS / "ebook-print.css"), str(pdf_html), str(pdf))
    for artifact in (pdf, epub):
        artifact.replace(output / artifact.name)
    print(f"Exported {len(paths)} paths and {len(chapters) - len(paths)} sections to {output}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "dist" / "ebooks")
    parser.add_argument("--browser-channel", help="Use an installed Chromium channel, such as chrome")
    args = parser.parse_args()
    for command in ("hugo", "pandoc", "weasyprint"):
        if not shutil.which(command):
            parser.error(f"{command} is required. See the ebook export setup in README.md.")
    output = args.output_dir.resolve()
    output.mkdir(parents=True, exist_ok=True)
    try:
        with tempfile.TemporaryDirectory(prefix=".export-", dir=output) as temporary:
            export(Path(temporary), output, args.browser_channel)
    except (BrowserError, OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f"Ebook export failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
