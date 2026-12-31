"""SVG to PNG with headless Chrome. Usage: python3 to_png.py OUT_DIR file.svg..."""
import os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
CH = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
def go(f):
    w, h = re.search(r'width="(\d+)" height="(\d+)"', open(f).read(600)).groups(); out = os.path.join(sys.argv[1], os.path.basename(f)[:-3]+'png')
    with tempfile.TemporaryDirectory() as t:
        p = os.path.join(t, 'p.html'); open(p, 'w').write('<meta charset="utf-8"><body style="margin:0;overflow:hidden">'+open(f).read())
        subprocess.run([CH, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--user-data-dir='+t+'/u', '--force-device-scale-factor=1', f'--window-size={w},{h}', '--screenshot='+out, 'file://'+p], capture_output=True, timeout=60)
    print(out, os.path.getsize(out)//1024, 'KB')
with ThreadPoolExecutor(3) as e: list(e.map(go, sys.argv[2:]))
