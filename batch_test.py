import csv
import json
from pathlib import Path
from collections import defaultdict
from PIL import Image, ImageOps
from labels import CLASSES, names
from predict import load, predict
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'FruitDisease_Test_50'
OUT = ROOT / 'results' / 'batch_test_50'
MODELS = ['mobilenet', 'efficientnet', 'efficientnet_final']

def main():
    samples = []
    with (DATA / 'answer_key.csv').open(encoding='utf-8-sig', newline='') as f:
        for row in csv.reader(f):
            if len(row) < 4 or row[3].strip() not in CLASSES:
                if not samples and row and '___' not in ','.join(row):
                    continue
                raise ValueError(f'Dong dap an khong hop le: {row}')
            rel, crop, disease, label = [v.strip() for v in row[:4]]
            path = DATA / rel
            if path.with_suffix('.png').is_file():
                path = path.with_suffix('.png')
            if not path.is_file():
                raise FileNotFoundError(path)
            if label.split('___')[0] != crop:
                raise ValueError(f'Nhan cay khong khop: {row}')
            samples.append((path, label))
    if len(samples) != 50 or len({p.resolve() for p, _ in samples}) != 50:
        raise ValueError(f'Can dung 50 anh rieng biet; hien co {len(samples)}')
    counts = defaultdict(int)
    for _, label in samples:
        counts[label.split('___')[0]] += 1
    if len(counts) != 5 or any(n != 10 for n in counts.values()):
        raise ValueError(f'Can 10 anh moi cay: {dict(counts)}')
    OUT.mkdir(parents=True, exist_ok=True)
    summary = []
    for key in MODELS:
        m, ck = load(str(ROOT / 'models' / (key + '.pth')))
        rows = []
        print('\nMODEL:', key, flush=True)
        for i, (path, truth) in enumerate(samples, 1):
            with Image.open(path) as im:
                img = ImageOps.exif_transpose(im).convert('RGB')
            _, probs = predict(m, ck, img)
            index = int(probs.argmax())
            pred = CLASSES[index]
            tc, td = names(truth)
            pc, pd = names(pred)
            rows.append({'file':str(path.relative_to(DATA)), 'true_label':truth, 'predicted_label':pred, 'true_crop':tc, 'true_disease':td, 'predicted_crop':pc, 'predicted_disease':pd, 'softmax':float(probs[index]), 'crop_correct':int(tc==pc), 'joint_correct':int(truth==pred)})
            print(f'{i:02}/50 {path.name}: {pc} - {pd} ({float(probs[index]):.2%}) | '+('OK' if truth==pred else 'SAI'), flush=True)
        with (OUT / (key + '_predictions.csv')).open('w', encoding='utf-8-sig', newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
        groups=defaultdict(list)
        for r in rows: groups[r['true_crop']].append(r)
        def metrics(rr):
            return {'n':len(rr),'crop_correct':sum(r['crop_correct'] for r in rr),'joint_correct':sum(r['joint_correct'] for r in rr),'crop_accuracy':sum(r['crop_correct'] for r in rr)/len(rr),'joint_accuracy':sum(r['joint_correct'] for r in rr)/len(rr)}
        result={'model':key,**metrics(rows),'per_crop':{k:metrics(v) for k,v in groups.items()}}
        summary.append(result)
        print(json.dumps(result,ensure_ascii=False,indent=2),flush=True)
        del m, ck
    (OUT/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
    with (OUT/'comparison.csv').open('w',encoding='utf-8-sig',newline='') as f:
        fields=['model','n','crop_correct','joint_correct','crop_accuracy','joint_accuracy'];w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(summary)
    x=range(len(summary));fig,ax=plt.subplots(figsize=(9,5));ax.bar([i-.18 for i in x],[100*r['crop_accuracy'] for r in summary],.36,label='Crop accuracy');ax.bar([i+.18 for i in x],[100*r['joint_accuracy'] for r in summary],.36,label='Joint accuracy');ax.set_xticks(list(x),MODELS);ax.set_ylim(0,105);ax.set_ylabel('Accuracy (%)');ax.legend();fig.tight_layout();fig.savefig(OUT/'comparison.png',dpi=160);plt.close(fig)
    print('DONE:',OUT)

if __name__ == '__main__':
    main()
