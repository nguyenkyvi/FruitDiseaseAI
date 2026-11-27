import csv
import json
from pathlib import Path
import numpy as np
import torch
from torch.utils.data import DataLoader
from torchvision.datasets import ImageFolder
from sklearn.metrics import f1_score, accuracy_score
from model import transform, device
from predict import load
from labels import CLASSES

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'results' / 'ensemble'
KEYS = ['mobilenet', 'efficientnet', 'efficientnet_final']
CROPS = np.array([s.split('___')[0] for s in CLASSES])

def collect(split):
    predictions = []
    truth = None
    dev = device()
    for key in KEYS:
        m, ck = load(str(ROOT / 'models' / (key + '.pth')))
        m = m.to(dev).eval()
        ds = ImageFolder(ROOT / 'data' / 'prepared' / split, transform=transform(ck['size']))
        assert ds.classes == CLASSES
        if truth is None:
            truth = np.array(ds.targets)
        else:
            assert np.array_equal(truth, ds.targets)
        loader = DataLoader(ds, batch_size=8, shuffle=False, num_workers=0)
        parts = []
        print(f'{split}: {key} ({len(ds)} images)', flush=True)
        with torch.inference_mode():
            for i, (x, _) in enumerate(loader, 1):
                parts.append(m(x.to(dev)).softmax(1).cpu().numpy())
                if i % 25 == 0 or i == len(loader):
                    print(f'  {i}/{len(loader)} batches', flush=True)
        predictions.append(np.concatenate(parts))
        del m, ck
    return np.stack(predictions), truth

def metrics(p, y):
    pred = p.argmax(axis=1)
    return {'joint_accuracy': float(accuracy_score(y, pred)),
            'crop_accuracy': float(np.mean(CROPS[y] == CROPS[pred])),
            'macro_f1': float(f1_score(y, pred, labels=range(len(CLASSES)), average='macro', zero_division=0))}

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    val, y = collect('val')
    best = None
    for i in range(11):
        for j in range(11-i):
            w = np.array([i,j,10-i-j])/10
            scores = metrics(np.tensordot(w,val,axes=1),y)
            rank = (scores['macro_f1'], scores['joint_accuracy'])
            if best is None or rank > best[0]:
                best = (rank,w,scores)
    _, w, scores = best
    config = {'models': KEYS, 'weights': w.tolist(), 'selection': 'validation macro F1', 'validation': scores}
    (OUT/'config.json').write_text(json.dumps(config,indent=2))
    print('SELECTED:',json.dumps(config,indent=2),flush=True)
    test, yt = collect('test')
    rows = []
    for split, arr, labels in [('val',val,y),('test',test,yt)]:
        for key, p in zip(KEYS+['ensemble'],list(arr)+[np.tensordot(w,arr,axes=1)]):
            rows.append({'split':split,'model':key,**metrics(p,labels)})
    with (OUT/'comparison.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    p=np.tensordot(w,test,axes=1)
    pred=p.argmax(1)
    active=w>0
    votes=test[active].argmax(2)
    agree=np.all(votes==votes[0],axis=0)
    if active.sum()<2: agree=np.zeros(len(yt),dtype=bool)
    screening=[]
    for threshold in [0.7,0.9,0.95]:
        mask=agree & (p.max(1)>=threshold)
        screening.append({'threshold':threshold,'accepted':int(mask.sum()),'coverage':float(mask.mean()),'accepted_accuracy':float((pred[mask]==yt[mask]).mean()) if mask.any() else None})
    (OUT/'screening_diagnostic.json').write_text(json.dumps(screening,indent=2))
    print(json.dumps(rows,indent=2),flush=True)
    print('DONE:',OUT,flush=True)

if __name__=='__main__':
    main()
