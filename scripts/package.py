"""Build a deterministic release archive from the reviewed Git index."""
from pathlib import Path
from hashlib import sha256
import subprocess
import sys
import zipfile

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from check import ROOT, VERSION, check, release_path, REQUIRED

PNG_SIGNATURE=b"\x89PNG\r\n\x1a\n"

def git(*args):
    return subprocess.check_output(["git",*args],cwd=ROOT)

def is_supported_binary(name,body):
    return name=="ScopeKit-Kitten.png" and body.startswith(PNG_SIGNATURE)

def build():
    check()
    if Path(git("rev-parse","--show-toplevel").decode().strip()).resolve()!=ROOT:
        sys.exit("Initialize a separate Git repository at the toolkit root first.")
    if git("diff","--name-only") or git("ls-files","--others","--exclude-standard"):
        sys.exit("Inspect and stage intended content before packaging. Do not include secrets.")
    names={}
    for row in git("ls-files","--stage","-z").split(b"\0"):
        if not row: continue
        info,name=row.decode("utf8").split("\t",1)
        mode,oid,stage=info.split()
        if stage!="0" or mode not in ("100644","100755") or not release_path(name):
            sys.exit("Unsafe or unresolved entry "+name)
        names[name]=oid
    if not set(REQUIRED)<=names.keys():
        sys.exit("Incomplete release index")
    out=ROOT/"dist"
    if out.is_symlink(): sys.exit("Refusing a linked output directory")
    out.mkdir(exist_ok=True)
    target=out/f"scopekit-{VERSION}.zip"
    checksum=target.with_suffix(".zip.sha256")
    if target.is_symlink() or checksum.is_symlink(): sys.exit("Refusing a linked output file")
    with zipfile.ZipFile(target,"w") as z:
        for name,oid in sorted(names.items()):
            body=git("cat-file","blob",oid)
            if not body or (b"\0" in body and not is_supported_binary(name,body)):
                sys.exit("Review empty or binary entry "+name)
            info=zipfile.ZipInfo("scopekit/"+name, date_time=(2026,1,1,0,0,0))
            info.create_system=3
            info.external_attr=0o100644<<16
            z.writestr(info,body,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    with zipfile.ZipFile(target) as z:
        if z.testzip() or len(z.namelist())!=len(names):
            sys.exit("Bad archive")
    checksum.write_bytes(f"{sha256(target.read_bytes()).hexdigest()}  {target.name}\n".encode())
    print(target.name,len(names),"files")
    print(checksum.read_text().strip())

if __name__=="__main__": build()
