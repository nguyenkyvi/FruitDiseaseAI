import argparse
import json
from pathlib import Path
import torch
from PIL import Image, ImageOps
from labels import CLASSES, names
from predict import load, predict

ROOT = Path(__file__).resolve().parent

def load_ensemble():
    cfg = json.loads((ROOT / 'results/ensemble/config.json').read_text())
    keys = cfg['models']
    weights = torch.tensor(cfg['weights'], dtype=torch.float32)
    if len(keys) != len(weights) or not torch.isfinite(weights).all() or (weights < 0).any() or weights.sum() <= 0:
        raise ValueError('Invalid ensemble weights')
    return [(key, *load(str(ROOT / 'models' / (key + '.pth')))) for key in keys], weights / weights.sum()

def predict_ensemble(bundle, image):
    models, weights = bundle
    individual = []
    for key, model, ck in models:
        _, probs = predict(model, ck, image)
        individual.append(probs.detach().cpu())
    scores = torch.stack(individual)
    combined = (scores * weights[:, None]).sum(0)
    idx = int(combined.argmax())
    crop = CLASSES[idx].split('___')[0]
    votes = [int(p.argmax()) for p in scores]
    return combined, {'label_agreement': sum(i == idx for i in votes), 'crop_agreement': sum(CLASSES[i].split('___')[0] == crop for i in votes), 'n_models': len(votes), 'individual': [(key, CLASSES[i], float(p[i])) for (key, _, _), i, p in zip(models, votes, scores)]}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('image')
    args = parser.parse_args()
    with Image.open(args.image) as im:
        image = ImageOps.exif_transpose(im).convert('RGB')
    probs, info = predict_ensemble(load_ensemble(), image)
    for key, label, score in info['individual']:
        print(key, '–', ' / '.join(names(label)), f'{score:.2%}')
    print('\nEnsemble Top 3:')
    for score, idx in zip(*probs.topk(3)):
        print(' / '.join(names(CLASSES[int(idx)])), f'{float(score):.2%}')
    print('Dong thuan nhan:', info['label_agreement'], '/', info['n_models'])
    print('Dong thuan cay:', info['crop_agreement'], '/', info['n_models'])
    if info['label_agreement'] < info['n_models'] or float(probs.max()) < .7:
        print('CANH BAO: Can xac minh them.')
    print('Diem Softmax chua hieu chuan; dong thuan khong bao dam dung.')

if __name__ == '__main__':
    main()
