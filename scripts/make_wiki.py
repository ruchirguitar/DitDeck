#!/usr/bin/env python3
"""Make the wiki pages from docs/.

    python3 scripts/make_wiki.py                 pages in wiki/, with links that work in this repository
    python3 scripts/make_wiki.py OUT OWNER/REPO  pages ready to push to the GitHub wiki of OWNER/REPO
"""
import pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]
PAGES = [('build-guide', 'Build-Guide', 'Build guide'), ('prototype-board', 'Prototype-Board', 'Prototype board build'), ('parts-list', 'Parts-List', 'Parts list'), ('flashing', 'Flashing', 'Flashing'),
         ('user-guide', 'User-Guide', 'User guide'), ('troubleshooting', 'Troubleshooting', 'Troubleshooting'),
         ('how-it-works', 'How-It-Works', 'How it works'), ('battery-option', 'Battery-Option', 'Battery option (not built)')]
out = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT/'wiki'
repo = sys.argv[2] if len(sys.argv) > 2 else None
names = {a+'.md': b for a, b, _ in PAGES}
ext = '' if repo else '.md'

def link(m):
    bang, text, url = m.groups()
    if re.match(r'https?:|#', url): return m.group(0)
    path, _, frag = url.partition('#'); frag = '#'+frag if frag else ''
    if path in names: return f'{bang}[{text}]({names[path]}{ext}{frag})'
    full = (ROOT/'docs'/path).resolve().relative_to(ROOT).as_posix()
    if not repo: return f'{bang}[{text}](../{full}{frag})'
    if bang: return f'![{text}](https://raw.githubusercontent.com/{repo}/main/{full})'
    return f'[{text}](https://github.com/{repo}/{"tree" if (ROOT/full).is_dir() else "blob"}/main/{full}{frag})'

fix = lambda s: re.sub(r'(!?)\[([^\]]*)\]\(([^)\s]+)\)', link, s)
out.mkdir(parents=True, exist_ok=True)
for a, b, _ in PAGES: (out/f'{b}.md').write_text(fix((ROOT/'docs'/f'{a}.md').read_text()))
index = '\n'.join(f'- [{t}]({a}.md)' for a, _, t in PAGES)
(out/'Home.md').write_text(fix(f'''# DitDeck wiki

![DitDeck](images/banner.png)

DitDeck is a touchscreen Morse keyer you can build at home. New here? Start with the [build guide](build-guide.md).

{index}

> Keep the radio unplugged when you first power up, and after every firmware update. Radio output is off at every start until you turn it on.

DitDeck is based on the CW Encoder by Mauri, IW1RMM, and the original work of Ian, VK2IDL. See the [credits](../CREDITS.md).
'''))
(out/'_Sidebar.md').write_text(fix(f'**[DitDeck]({"Home" if repo else "../wiki/Home.md"})**\n\n' if not repo else '**[[DitDeck|Home]]**\n\n') + fix(index) + '\n')
