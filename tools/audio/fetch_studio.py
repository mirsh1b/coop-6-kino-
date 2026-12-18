"""Explicit maintainer-only download of verified weights, never called during gameplay."""
import argparse,hashlib,json,shutil,tempfile,urllib.request,zipfile,os,zlib
from pathlib import Path
records=json.loads(Path(__file__).with_name('studio_inputs.json').read_text())
def good(p,r):
    if not p.is_file() or p.stat().st_size!=r['bytes']:return False
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()==r['sha256']
def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--dir',required=True,type=Path)
    a.add_argument('--group',required=True,nargs='+',choices=sorted({r['group'] for r in records}))
    args=a.parse_args();d=args.dir.resolve();repo=Path(__file__).resolve().parents[2]
    if d==repo or d.is_relative_to(repo):raise SystemExit('Model cache must be OUTSIDE the game project.')
    d.mkdir(parents=True,exist_ok=True)
    for r in records:
        if r['group'] not in args.group:continue
        p=d/r['path'];p.parent.mkdir(parents=True,exist_ok=True)
        if not good(p,r):
            if p.exists():raise SystemExit('Different existing file: '+p.name)
            with tempfile.NamedTemporaryFile(dir=p.parent,delete=False) as t:tmp=Path(t.name)
            try:
                with urllib.request.urlopen(r['url'],timeout=120) as u, tmp.open('wb') as f:shutil.copyfileobj(u,f)
                if not good(tmp,r):raise RuntimeError('wrong digest '+p.name)
                os.replace(tmp,p)
            finally:tmp.unlink(missing_ok=True)
        if r.get('unpack'):
            dest=d/r['unpack'];dest.mkdir(exist_ok=True)
            with zipfile.ZipFile(p) as z:
                for m in z.infolist():
                    target=(dest/m.filename).resolve()
                    if not target.is_relative_to(dest) or ((m.external_attr>>16)&0o170000)==0o120000:
                        raise ValueError('unsafe archive member')
                    if m.is_dir():target.mkdir(parents=True,exist_ok=True);continue
                    target.parent.mkdir(parents=True,exist_ok=True)
                    if target.is_file():
                        crc=0
                        with target.open('rb') as previous:
                            while chunk:=previous.read(1024*1024):crc=zlib.crc32(chunk,crc)
                        if target.stat().st_size==m.file_size and crc==m.CRC:continue
                        raise SystemExit('Different existing extracted model file: '+target.name)
                    with z.open(m) as fi,target.open('wb') as fo:shutil.copyfileobj(fi,fo)
        print(r['path'],r['bytes'],'verified')
if __name__=='__main__':main()
