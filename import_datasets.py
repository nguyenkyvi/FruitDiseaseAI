"""Import the five downloaded datasets into FruitDiseaseAI/data/prepared."""
import csv, hashlib, random, shutil, tempfile, unicodedata, zipfile
from collections import Counter, defaultdict
from pathlib import Path, PurePosixPath
from PIL import Image, ImageOps
from labels import CLASSES

EXT={'.jpg','.jpeg','.png','.webp','.bmp'}
NAMES={'chuoi':'Banana','xoai':'Mango','du dur':'Papaya','du du':'Papaya','oi':'Guava','sau rieng':'Durian'}
def norm(s):
    s=unicodedata.normalize('NFKD',s.casefold()).replace('đ','d')
    return ''.join(c for c in s if not unicodedata.combining(c)).strip()
MAP={
 'Banana':{'cordana':'Cordana','sigatoka':'Sigatoka','sanas':'healthy'},
 'Mango':{'anthracnose':'Anthracnose','bacterial canker':'Bacterial_canker','cutting weevil':'Cutting_weevil','die back':'Die_back','gall midge':'Gall_midge','healthy':'healthy','powdery mildew':'Powdery_mildew','sooty mould':'Sooty_mould'},
 'Papaya':{'anthracnose':'Anthracnose','bacterialspot':'Bacterial_spot','curl':'Curl','healthy':'healthy','mealybug':'Mealybug','mite disease':'Mite_damage','mosaic':'Mosaic','ringspot':'Ringspot'},
 'Guava':{'anthracnose':'Anthracnose','canker':'Canker','dot':'Dot','rust':'Rust','healthy':'healthy'},
 'Durian':{'leaf_algal':'Algal','leaf_blight':'Blight','leaf_colletotrichum':'Colletotrichum','leaf_healthy':'healthy','leaf_phomopsis':'Phomopsis','leaf_rhizoctonia':'Rhizoctonia'}}

def select(crop,name):
    p=PurePosixPath(name); parts=[norm(x) for x in p.parts]
    if p.suffix.lower() not in EXT or p.name.startswith('._') or '__macosx' in parts: return None
    if crop=='Guava' and not ('orginal' in parts and 'guava_leaf' in parts): return None
    if crop=='Papaya' and 'new' not in parts: return None
    disease=MAP[crop].get(parts[-2]) if len(parts)>1 else None
    if disease is None: return None
    split=''
    if crop=='Durian':
        split=parts[-3]
        if split not in ('train','val','test'): return None
    return crop+'___'+disease,split

def main():
    root=Path.cwd(); out=root/'data/prepared'; out.parent.mkdir(exist_ok=True)
    if out.exists(): raise SystemExit('data/prepared already exists; rename it before importing to avoid overwriting.')
    found=defaultdict(list)
    for p in (Path.home()/'Downloads').glob('*.zip'):
        crop=NAMES.get(norm(p.stem))
        if crop: found[crop].append(p)
    if any(len(found[c])!=1 for c in MAP): raise SystemExit('Expected exactly one ZIP per crop: '+str(dict(found)))
    if shutil.disk_usage(root).free<12*1024**3: raise SystemExit('Need at least 12 GiB free before import.')
    seen={}; blocked=set(); bad=Counter(); source_counts=Counter(); rows=[]
    with tempfile.TemporaryDirectory(prefix='fruit_import_',dir=out.parent) as tmp:
        work=Path(tmp); images=work/'images'; images.mkdir(); final=work/'prepared'; final.mkdir()
        def process(z,crop,source):
            for info in z.infolist():
                selected=select(crop,info.filename)
                if not selected: continue
                label,split=selected; source_counts[label]+=1
                try:
                    with z.open(info) as f, Image.open(f) as im:
                        im=ImageOps.exif_transpose(im).convert('RGB')
                        h=hashlib.sha256(str(im.size).encode()+im.tobytes()).hexdigest()
                        if h in seen:
                            prev=seen[h]
                            if prev['class']!=label or (split and split!=prev['split']): blocked.add(h)
                            bad['duplicate']+=1; continue
                        im.thumbnail((384,384),Image.Resampling.LANCZOS)
                        im.save(images/(h+'.jpg'),quality=92)
                    seen[h]={'class':label,'split':split,'hash':h,'source':source,'member':info.filename}
                except (OSError,ValueError,Image.DecompressionBombError): bad['invalid']+=1
        for crop in MAP:
            p=found[crop][0]; print('IMPORT:',crop,p.name,flush=True)
            with zipfile.ZipFile(p) as outer:
                if crop in ('Banana','Mango'): process(outer,crop,p.name)
                else:
                    matches=[n for n in outer.namelist() if n.lower().endswith('.zip') and (crop!='Papaya' or PurePosixPath(n).name.lower()=='new.zip')]
                    if len(matches)!=1: raise RuntimeError('Unexpected nested archives: '+str(matches))
                    n=matches[0]; size=outer.getinfo(n).file_size
                    if shutil.disk_usage(root).free-size<10*1024**3: raise RuntimeError('Not enough disk space for nested ZIP.')
                    nested=work/'nested.zip'
                    try:
                        with outer.open(n) as src,nested.open('wb') as dst: shutil.copyfileobj(src,dst,1024*1024)
                        with zipfile.ZipFile(nested) as inner: process(inner,crop,p.name+'::'+n)
                    finally: nested.unlink(missing_ok=True)
            print('Selected so far:',sum(source_counts.values()),flush=True)
        groups=defaultdict(list)
        for h,r in seen.items():
            if h not in blocked: groups[r['class']].append(r)
        rng=random.Random(42)
        for label in CLASSES:
            items=groups[label]; print(label,'selected:',source_counts[label],'unique:',len(items),flush=True)
            if len(items)<10: raise RuntimeError('Insufficient images for '+label)
            if not label.startswith('Durian___'):
                items.sort(key=lambda r:r['hash']); rng.shuffle(items); n=len(items); t=max(1,round(n*.15)); v=max(1,round(n*.15))
                for i,r in enumerate(items): r['split']='test' if i<t else 'val' if i<t+v else 'train'
            if set(r['split'] for r in items)!={'train','val','test'}: raise RuntimeError('Missing split for '+label)
            for r in items:
                dest=final/r['split']/label/(r['hash']+'.jpg'); dest.parent.mkdir(parents=True,exist_ok=True)
                (images/(r['hash']+'.jpg')).rename(dest); r['path']=str(dest.relative_to(final)); rows.append(r)
        with (final/'manifest.csv').open('w',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=['path','class','split','hash','source','member']);w.writeheader();w.writerows(rows)
        final.rename(out)
        print('DONE:',len(rows),'images',dict(Counter(r['split'] for r in rows)))
        print('Selected:',sum(source_counts.values()),'duplicates:',bad['duplicate'],'invalid:',bad['invalid'],'conflicting hashes excluded:',len(blocked))
        print('Manifest:',out/'manifest.csv')
if __name__=='__main__': main()
