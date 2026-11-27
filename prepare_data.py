import argparse,csv,hashlib,random
from pathlib import Path
from collections import defaultdict
from PIL import Image,ImageOps
from labels import CLASSES

def main():
 p=argparse.ArgumentParser();p.add_argument('--raw',default='data/raw');p.add_argument('--out',default='data/prepared');a=p.parse_args()
 root=Path(a.raw); out=Path(a.out); groups=defaultdict(list); seen={}; conflicts=set(); bad=0
 for label in CLASSES:
  for f in sorted((root/label).rglob('*')):
   if f.suffix.lower() not in {'.jpg','.jpeg','.png','.webp'}:continue
   try:
    with Image.open(f) as im:
     im=ImageOps.exif_transpose(im).convert('RGB'); h=hashlib.sha256(str(im.size).encode()+im.tobytes()).hexdigest()
    if h in seen:
     if seen[h]!=label: conflicts.add(h)
     continue
    seen[h]=label;groups[label].append((f,h))
   except Exception:bad+=1
 for k in CLASSES:groups[k]=[(f,h) for f,h in groups[k] if h not in conflicts];print(k,len(groups[k]))
 if any(len(groups[k])<10 for k in CLASSES):raise SystemExit('Can it nhat 10 anh hop le moi lop; kiem tra thu muc. Khuyen nghi hang tram anh/lop.')
 if (out/'manifest.csv').exists():raise SystemExit('Manifest da ton tai; chon --out moi de khong ghi de.')
 out.mkdir(parents=True,exist_ok=True);rng=random.Random(42)
 with (out/'manifest.csv').open('w',newline='',encoding='utf-8') as fp:
  w=csv.DictWriter(fp,fieldnames=['path','class','split','hash']);w.writeheader()
  for k in CLASSES:
   items=groups[k];rng.shuffle(items);n=len(items);v=max(1,round(n*.15));t=max(1,round(n*.15))
   for i,(f,h) in enumerate(items):
    split='test' if i<t else 'val' if i<t+v else 'train';dest=out/split/k/(h+'.jpg');dest.parent.mkdir(parents=True,exist_ok=True)
    with Image.open(f) as im:
     im=ImageOps.exif_transpose(im).convert('RGB');im.thumbnail((768,768));im.save(dest,quality=92)
    w.writerow({'path':str(dest.relative_to(out)),'class':k,'split':split,'hash':h})
 print('Anh loi:',bad,'Hash xung dot nhan:',len(conflicts))
if __name__=='__main__':main()
