from pathlib import Path
import random, csv, zipfile, io

root = Path('data/prepared/test')
assert root.is_dir(), 'Hay chay trong thu muc FruitDiseaseAI'
rng = random.Random(42)
exts = {'.jpg', '.jpeg', '.png', '.webp', '.bmp'}
rows = []
selected = []
for crop in ['Banana', 'Mango', 'Papaya', 'Guava', 'Durian']:
    folders = sorted(root.glob(crop + '___*'))
    groups = {p.name: sorted(f for f in p.iterdir() if f.is_file() and f.suffix.lower() in exts) for p in folders if p.is_dir()}
    healthy = groups.pop(crop + '___healthy')
    assert len(healthy) >= 2
    chosen = [(crop + '___healthy', f) for f in rng.sample(healthy, 2)]
    assert groups and all(groups.values())
    pools = {k: rng.sample(v, len(v)) for k,v in groups.items()}
    while len(chosen) < 10:
        keys = [k for k,v in pools.items() if v]
        assert keys, 'Khong du anh benh'
        rng.shuffle(keys)
        for k in keys:
            if len(chosen) == 10: break
            chosen.append((k, pools[k].pop()))
    rng.shuffle(chosen)
    for i,(label,f) in enumerate(chosen,1):
        name = f'{crop}/{crop}_{i:02d}{f.suffix.lower()}'
        selected.append((f,name))
        rows.append([name,crop,label.split('___',1)[1],label,str(f)])
out = Path('FruitDisease_Test_50.zip')
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
    for f,name in selected: z.write(f,name)
    buf=io.StringIO(); w=csv.writer(buf); w.writerow(['file','crop','condition','label','source']); w.writerows(rows)
    z.writestr('answer_key.csv',buf.getvalue().encode('utf-8-sig'))
    z.writestr('README.txt','50 anh lay tu tap test hien co, khong phai bo anh thuc dia doc lap. Moi cay 2 anh khoe va 8 anh benh. Xem answer_key.csv sau khi du doan.')
print('DONE:',out.resolve(),len(rows),'images')
