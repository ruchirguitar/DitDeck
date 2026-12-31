#!/usr/bin/env python3
"""Check every local link, heading link and picture in the Markdown files."""
import pathlib, re, sys
root = pathlib.Path(__file__).resolve().parents[1]; bad = []; n = 0
slug = lambda h: re.sub(r'[^\w\- ]', '', h.strip().lower()).replace(' ', '-')
heads = lambda p: {slug(h) for h in re.findall(r'^#+ (.+)$', p.read_text(), re.M)}
for f in root.rglob('*.md'):
    text = re.sub(r'```.*?```', '', f.read_text(), flags=re.S)
    for url in re.findall(r'\]\(([^)\s]+)\)', text):
        if re.match(r'https?:|mailto:', url): continue
        n += 1; path, _, frag = url.partition('#'); p = (f.parent/path).resolve() if path else f
        if not p.exists(): bad.append(f'{f.relative_to(root)}: missing {url}')
        elif frag and frag not in heads(p): bad.append(f'{f.relative_to(root)}: no heading {url}')
print(n, 'links checked,', len(bad), 'broken'); print(*bad, sep='\n'); sys.exit(bool(bad))
