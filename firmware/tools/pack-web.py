"""Rebuild the gzip variant from the HTML literal used by the device."""
import gzip
from pathlib import Path
root=Path(__file__).resolve().parents[1]/'IW1RMM_CW_Encoder'
page=(root/'WebControlPage.h').read_text().split('R"HTML(',1)[1].split(')HTML"',1)[0].encode()
blob=gzip.compress(page,mtime=0)
out=['#pragma once','#include <pgmspace.h>','','static const unsigned char WEB_CONTROL_PAGE_GZIP[] PROGMEM = {']
for start in range(0,len(blob),16):
    out.append('  '+', '.join(f'0x{b:02x}' for b in blob[start:start+16])+',')
out.append('};')
(root/'WebControlPageGzip.h').write_text('\n'.join(out)+'\n')
