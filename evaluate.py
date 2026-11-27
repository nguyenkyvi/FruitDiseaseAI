import argparse,json
from pathlib import Path
import torch,numpy as np
from torchvision.datasets import ImageFolder
from torch.utils.data import DataLoader
from sklearn.metrics import classification_report,confusion_matrix,accuracy_score
import matplotlib.pyplot as plt
from predict import load
from model import transform
from labels import CLASSES

def main():
 p=argparse.ArgumentParser();p.add_argument('--model',default='models/efficientnet.pth');p.add_argument('--data',default='data/prepared/test');p.add_argument('--out',default='results/efficientnet');a=p.parse_args();m,ck=load(a.model);ds=ImageFolder(a.data,transform=transform(ck['size']));assert ds.classes==CLASSES;ys=[];ps=[]
 with torch.no_grad():
  for x,y in DataLoader(ds,batch_size=8):ys.extend(y.tolist());ps.extend(m(x).argmax(1).tolist())
 out=Path(a.out);out.mkdir(parents=True,exist_ok=True);crop=lambda i:CLASSES[i].split('___')[0];r=classification_report(ys,ps,target_names=CLASSES,labels=list(range(len(CLASSES))),output_dict=True,zero_division=0);r['crop_accuracy']=accuracy_score(list(map(crop,ys)),list(map(crop,ps)));(out/'metrics.json').write_text(json.dumps(r,indent=2));print('Joint accuracy:',r['accuracy'],'Crop accuracy:',r['crop_accuracy'],'Macro F1:',r['macro avg']['f1-score']);cm=confusion_matrix(ys,ps,labels=list(range(len(CLASSES))));np.savetxt(out/'confusion_matrix.csv',cm,delimiter=',',fmt='%d');fig,ax=plt.subplots(figsize=(13,12));ax.imshow(cm,cmap='Blues');ax.set_xticks(range(len(CLASSES)),CLASSES,rotation=90,fontsize=7);ax.set_yticks(range(len(CLASSES)),CLASSES,fontsize=7);fig.tight_layout();fig.savefig(out/'confusion_matrix.png',dpi=160);plt.close(fig)
 hist=Path(a.model).with_suffix('.json');
 if hist.exists():
  h=json.loads(hist.read_text());fig,ax=plt.subplots();
  for s in ['train','val']:ax.plot([r['epoch'] for r in h],[r[s+'_loss'] for r in h],label=s)
  ax.legend();ax.set_xlabel('Epoch');ax.set_ylabel('Loss');fig.savefig(out/'training_loss.png');plt.close(fig)
if __name__=='__main__':main()
