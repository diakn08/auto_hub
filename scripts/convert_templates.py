from pathlib import Path
import sys

base=Path(__file__).resolve().parent.parent
files=[base/Path('templates/cars/car_detail.html')]
encodings=['utf-8-sig','utf-16','utf-16-le','utf-16-be','latin-1']
for p in files:
    if not p.exists():
        print('MISSING',p)
        continue
    raw=p.read_bytes()
    for e in encodings:
        try:
            s=raw.decode(e)
            print('DECODED',p,'with',e)
            p.write_text(s,encoding='utf-8')
            print('WROTE',p,'as utf-8')
            break
        except Exception as ex:
            print('failed',p,e,str(ex))
    else:
        print('No encoding worked for',p)
