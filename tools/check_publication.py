"""Check local publication links and SVG XML without importing research code."""
from pathlib import Path
import re
import xml.etree.ElementTree as ET
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]


def check(root=ROOT):
    root = Path(root)
    documents = list(root.glob('*.md')) + list((root / 'docs').glob('*.md'))
    documents += list((root / '.github').glob('*.md'))
    documents += list((root / 'paper').glob('*.md'))
    documents += list((root / 'presentations').glob('*.md'))
    links = 0
    for document in documents:
        content = document.read_text(encoding='utf-8')
        targets = re.findall(r'!?\[[^\]]*\]\(([^)\s]+)(?:\s+[^)]*)?\)', content)
        targets += re.findall(r'(?:href|src)=["\']([^"\']+)["\']', content)
        for target in targets:
            parsed = urlsplit(target.strip('<>'))
            if parsed.scheme or parsed.netloc or not parsed.path:
                continue
            path = document.parent / unquote(parsed.path)
            if not path.exists():
                raise ValueError(f'Broken local link in {document.relative_to(root)}: {target}')
            links += 1
    diagrams = list((root / 'assets').glob('*.svg'))
    for path in diagrams:
        tree = ET.parse(path)
        if tree.getroot().tag != '{http://www.w3.org/2000/svg}svg':
            raise ValueError(f'Invalid SVG root: {path.name}')
    print(f'PASS: {len(documents)} publication documents, {links} local links, {len(diagrams)} SVGs.')


if __name__ == '__main__':
    check()
