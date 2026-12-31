"""Check English logger messages and optionally the linked ESP32 application."""
from pathlib import Path
import subprocess, sys, tempfile
root=Path(__file__).resolve().parents[1]/'IW1RMM_CW_Encoder'
with tempfile.TemporaryDirectory() as tmp:
    test=Path(tmp)/'log.cpp'
    test.write_text('''
#include "QsoAdif.h"
#include <cassert>
#include <cstring>
using namespace QsoAdif;
int main(){
 Record r={{"VU2ABC","20200101","123000","20M","14.050","CW","599","599","VU22PR"}};
 assert(!validate(r));
 strcpy(r.value[Sent],"59");
 assert(!strcmp(validate(r),"Invalid sent report for mode"));
 strcpy(r.value[Mode],"SSB");
 assert(!strcmp(validate(r),"Invalid received report for mode"));
 strcpy(r.value[Received],"59");
 assert(!validate(r));
 strcpy(r.value[Freq],"7.050");
 assert(!strcmp(validate(r),"Frequency outside selected band"));
}
''')
    exe=Path(tmp)/'check'
    subprocess.run(['c++','-std=c++17','-I'+str(root),str(test),str(root/'QsoAdif.cpp'),'-o',str(exe)],check=True)
    subprocess.run([str(exe)],check=True)
print('English QSO validation passed')
if len(sys.argv)>1:
    app=Path(sys.argv[1]).read_bytes()
    for token in (b'USE\0',b'VU22PR alpha3-dev',b'Invalid sent report for mode',b'Precision Instrument / A3 dev'):
        assert token in app,token
    for token in (b'\0USA\0',b'ITALIAN\0',b'BUONGIORNO',b'GRAZIE',b'ADAHAIALCECI',b'non valido',b'fuori dalla',b'fine testo',b'trovati',b'Avvio fallito',b'comando incompleto'):
        assert token not in app,token
    print('Linked application language checks passed')
