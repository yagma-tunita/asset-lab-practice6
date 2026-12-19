# -*- coding: utf-8 -*-
"""生成发布清单：版本、文件、SHA256。"""
import argparse, hashlib, json, os, sys
def sha(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda:f.read(65536),b""): h.update(b)
    return h.hexdigest()
def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--root",default="."); ap.add_argument("--version",default="v1.0"); ap.add_argument("--out",default="release/manifest.json")
    a=ap.parse_args(); root=a.root; files=[]
    for base in ["assets","docs","ci",".github/workflows"]:
        for dp,_,fs in os.walk(os.path.join(root,base)):
            for fn in fs:
                p=os.path.join(dp,fn)
                if os.path.abspath(p)==os.path.abspath(os.path.join(root,a.out)): continue
                files.append({"path":os.path.relpath(p,root).replace("\\","/"),"sha256":sha(p),"bytes":os.path.getsize(p)})
    files.sort(key=lambda x:x["path"])
    man={"version":a.version,"file_count":len(files),"files":files}
    os.makedirs(os.path.dirname(os.path.join(root,a.out)),exist_ok=True)
    json.dump(man,open(os.path.join(root,a.out),"w",encoding="utf-8"),ensure_ascii=False,indent=2)
    print("manifest",a.version,"files",len(files),"->",a.out)
    return 0
if __name__=="__main__": sys.exit(main())
