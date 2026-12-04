#!/usr/bin/env python3
"""Build static GitHub Pages from the checked-in report, methodology and logs."""
import argparse
import html
import re
import shutil
import subprocess
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit
from xml.etree import ElementTree as ET

import markdown

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / 'site'
OUTPUT = ROOT / '_site'
REPO = 'https://github.com/nnqe/qe6502-benchmark'
NAV = [('index.html', 'Overview'), ('nmos.html', 'NMOS 6502'),
       ('cmos.html', '65C02'), ('interrupts.html', 'Interrupts'),
       ('methodology.html', 'Methodology'), ('results.html', 'Raw results'),
       ('report.html', 'Full report')]


def git(*args):
    return subprocess.check_output(['git', '-C', str(ROOT), *args], text=True).strip()


def section(text, start, end=None):
    """Fail if source headings change instead of silently publishing empty results."""
    begin = text.index(start)
    finish = text.index(end, begin + len(start)) if end else len(text)
    return text[begin:finish].strip()


def demote(text):
    return re.sub(r'^(#{1,5}) ', r'#\1 ', text, flags=re.MULTILINE)


class Links(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.parts = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'a' and 'href' in attrs:
            href = attrs['href']
            if href.startswith('https://nnqe.github.io/qe6502-benchmark/'):
                href = href.removeprefix('https://nnqe.github.io/qe6502-benchmark/') or 'index.html'
                attrs['href'] = href
            target = urlsplit(href)
            if not target.scheme and not target.netloc and target.path:
                path = target.path.rstrip('/')
                known = {'qe6502-benchmark_test_methodology.md': 'methodology.html',
                         'results/interrupts_results/INTERRUPT_ADAPTER_NOTES.md': 'adapter-notes.html'}
                if path in known:
                    attrs['href'] = known[path] + ('#' + target.fragment if target.fragment else '')
                elif (ROOT / path).is_dir():
                    attrs['href'] = REPO + '/tree/' + REV + '/' + quote(path, safe='/')
                elif (ROOT / path).is_file() and not href.startswith('results/'):
                    attrs['href'] = REPO + '/blob/' + REV + '/' + quote(path, safe='/')
        if tag == 'table':
            self.parts.append('<div class="table-scroll" role="region" aria-label="Benchmark table" tabindex="0">')
        self.parts.append('<' + tag + ''.join(' ' + k + '="' + html.escape(v or '', quote=True) + '"' for k, v in attrs.items()) + '>')

    def handle_endtag(self, tag):
        self.parts.append('</' + tag + '>')
        if tag == 'table':
            self.parts.append('</div>')

    def handle_data(self, data):
        self.parts.append(data)

    def handle_entityref(self, name):
        self.parts.append('&' + name + ';')

    def handle_charref(self, name):
        self.parts.append('&#' + name + ';')


def render(filename, title, description, body, source=None):
    md = markdown.Markdown(extensions=['tables', 'fenced_code', 'toc'],
                           extension_configs={'toc': {'permalink': False}})
    converted = md.convert(body)
    links = Links()
    links.feed(converted)
    content = ''.join(links.parts)
    navigation = ''.join(f'<a href="{href}"' + (' aria-current="page"' if href == filename else '') + f'>{label}</a>' for href, label in NAV)
    canonical = BASE + filename if filename != 'index.html' else BASE
    source_link = (f' · <a href="{REPO}/blob/{REV}/{source}">Source document</a>' if source else '')
    preview_note = ' Local preview includes uncommitted changes.' if DIRTY else ''
    document = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} | qe6502-benchmark</title>
<meta name="description" content="{html.escape(description, quote=True)}">
<link rel="canonical" href="{html.escape(canonical, quote=True)}">
<meta property="og:type" content="website">
<meta property="og:title" content="{html.escape(title, quote=True)}">
<meta property="og:description" content="{html.escape(description, quote=True)}">
<meta property="og:url" content="{html.escape(canonical, quote=True)}">
<link rel="stylesheet" href="style.css">
</head>
<body>
<a class="skip" href="#content">Skip to content</a>
<header><div class="brand"><a href="index.html">qe6502-benchmark</a><span>6502 / 65C02 CPU core evaluation</span></div>
<nav aria-label="Main navigation">{navigation}</nav></header>
<main id="content"><h1>{html.escape(title)}</h1>
<p class="intro">{html.escape(description)}</p>
<details class="contents"><summary>On this page</summary>{md.toc}</details>
{content}
</main>
<footer><p>Checked-in benchmark results, not a live benchmark run. Build source:
<a href="{REPO}/tree/{REV}">{REV[:12]}</a>{source_link}.
{preview_note} Tables are generated from the repository documentation; consult raw logs and adapter limitations before interpreting a mismatch.</p>
<p><a href="{REPO}">GitHub repository</a> · <a href="results.html">Source data</a> · <a href="sitemap.xml">Sitemap</a></p></footer>
</body></html>'''
    (OUTPUT / filename).write_text(document, encoding='utf-8')


def validate():
    """Check every local link, fragment, image and stylesheet in the built site."""
    class Inspect(HTMLParser):
        def __init__(self):
            super().__init__()
            self.ids, self.links, self.h1 = set(), [], 0

        def handle_starttag(self, tag, attrs):
            attrs = dict(attrs)
            if 'id' in attrs:
                if attrs['id'] in self.ids:
                    raise ValueError(f'Duplicate id: {attrs["id"]}')
                self.ids.add(attrs['id'])
            if tag == 'h1':
                self.h1 += 1
            for key in ('href', 'src'):
                if key in attrs:
                    self.links.append(attrs[key])

    pages = {}
    for path in (OUTPUT / href for href, _ in NAV + [('adapter-notes.html', '')]):
        parser = Inspect()
        parser.feed(path.read_text())
        assert parser.h1 == 1, (path, parser.h1)
        pages[path.name] = parser
    for name, parser in pages.items():
        for href in parser.links:
            link = urlsplit(href)
            if link.scheme or link.netloc:
                continue
            dest = unquote(link.path) or name
            assert (OUTPUT / dest).is_file(), (name, href, 'missing file')
            if link.fragment and dest in pages:
                assert unquote(link.fragment) in pages[dest].ids, (name, href, 'missing anchor')
    tree = ET.parse(OUTPUT / 'sitemap.xml')
    for loc in tree.findall('.//{*}loc'):
        target = loc.text.removeprefix(BASE) or 'index.html'
        assert (OUTPUT / target).is_file(), loc.text
    print(f'Validated {len(pages)} HTML pages, all local links/anchors, and sitemap.')


if __name__ == '__main__':
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('--base-url', default='https://nnqe.github.io/qe6502-benchmark/')
    options = args.parse_args()
    BASE = options.base_url.rstrip('/') + '/'
    assert urlsplit(BASE).scheme in ('https', 'http'), 'Use an absolute site URL'
    REV = git('rev-parse', 'HEAD')
    DIRTY = bool(git('status', '--porcelain'))
    if OUTPUT.exists():
        shutil.rmtree(OUTPUT)
    OUTPUT.mkdir()
    shutil.copyfile(SITE / 'style.css', OUTPUT / 'style.css')
    for verification in (SITE / 'verification').glob('google*.html'):
        shutil.copyfile(verification, OUTPUT / verification.name)
    (OUTPUT / '.nojekyll').touch()
    shutil.copytree(ROOT / 'results', OUTPUT / 'results')
    report = (ROOT / 'README.md').read_text()
    environment = section(report, '## Build/runtime environment', '## Smoke and aggregate status')
    nmos = section(report, '## Klaus NMOS / NES performance table', '## Klaus 65C02 performance and failures')
    nmos += '\n\n' + section(report, '## NMOS SingleStep headline results', '## 65C02 SingleStep headline results')
    cmos = section(report, '## Klaus 65C02 performance and failures', '## NMOS SingleStep headline results')
    cmos += '\n\n' + section(report, '## 65C02 SingleStep headline results', '## Supported validation levels and integration facts')
    context = '''Read the [methodology](methodology.html) before comparing cores. Failures may
reflect adapter limitations; unsupported validation is not a failed test.
See the [full report](report.html) for integration caveats and interpretation,
and [raw result files](results.html) for the evidence behind the tables.\n\n'''
    render('index.html', '6502 / 65C02 emulator benchmarks',
           'Comparative correctness, cycle timing, bus-trace, performance and IRQ/NMI interrupt tests for 6502-family CPU emulation cores.',
           (SITE / 'index.md').read_text(), 'README.md')
    render('nmos.html', 'NMOS 6502 benchmark results',
           'Klaus performance and SingleStep instruction, cycle-count and bus-trace results for NMOS 6502 and NES-style emulator cores.',
           context + environment + '\n\n' + nmos, 'README.md')
    render('cmos.html', '65C02 benchmark results',
           'Klaus and SingleStep results for WDC, Rockwell and Synertek/ST 65C02 models, including failures and validation coverage.',
           context + environment + '\n\n' + cmos, 'README.md')
    interrupts = section(report, '# Appendix C — Interrupt test results', '# Appendix D — External project')
    interrupts = interrupts[interrupts.index('\n') + 1:]
    render('interrupts.html', '6502 IRQ/NMI interrupt test results',
           'Instruction-level interrupt tests and precision I-flag, arbitration and pulse-window comparisons, with adapter caveats.',
           context + '[Interrupt adapter integration notes](adapter-notes.html).\n\n' + interrupts, 'README.md')
    method = (ROOT / 'qe6502-benchmark_test_methodology.md').read_text()
    render('methodology.html', '6502 / 65C02 test methodology',
           'How smoke, Klaus, SingleStep, cycle-count and bus-trace tests are measured, and how failures and unsupported levels are counted.',
           demote(method), 'qe6502-benchmark_test_methodology.md')
    notes = 'results/interrupts_results/INTERRUPT_ADAPTER_NOTES.md'
    render('adapter-notes.html', 'Interrupt adapter integration notes',
           'Per-core IRQ/NMI adapter behavior, interface contracts and known limitations in the interrupt benchmark harness.',
           demote((ROOT / notes).read_text()), notes)
    render('report.html', '6502 / 65C02 CPU core evaluation report',
           'Full evaluation report: measured correctness and performance, integration trade-offs, interpretation and interrupt test appendices.',
           demote(report[report.index('\n') + 1:]), 'README.md')
    groups = [('NMOS 6502', 'nmos_results'), ('65C02', 'cmos_results'),
              ('Basic interrupts', 'interrupts_results/basic'), ('Precision interrupts', 'interrupts_results/precision')]
    raw = '''These files are copied unchanged from the repository on every website build.
Read the [methodology](methodology.html), [full report](report.html) and
[interrupt adapter notes](adapter-notes.html) alongside them. The source commit
in the footer identifies the repository snapshot, not the measurement date.\n\n'''
    for label, directory in groups:
        raw += f'## {label}\n\n'
        for file in sorted((ROOT / 'results' / directory).glob('*')):
            if file.suffix in ('.txt', '.tsv'):
                raw += f'- [{file.name}]({file.relative_to(ROOT).as_posix()})\n'
        raw += '\n'
    render('results.html', 'Raw benchmark results and logs',
           'Download the original NMOS 6502, 65C02 and IRQ/NMI benchmark summaries and per-opcode TSV detail logs.', raw)
    ns = 'http://www.sitemaps.org/schemas/sitemap/0.9'
    ET.register_namespace('', ns)
    urls = ET.Element(f'{{{ns}}}urlset')
    for filename in sorted(OUTPUT / href for href, _ in NAV + [('adapter-notes.html', '')]):
        node = ET.SubElement(urls, f'{{{ns}}}url')
        ET.SubElement(node, f'{{{ns}}}loc').text = BASE + (filename.name if filename.name != 'index.html' else '')
    ET.ElementTree(urls).write(OUTPUT / 'sitemap.xml', encoding='utf-8', xml_declaration=True)
    validate()
