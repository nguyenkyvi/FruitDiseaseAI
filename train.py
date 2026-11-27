import argparse,json,random
from pathlib import Path
import numpy as np
import torch
from torch import nn
from torchvision.datasets import ImageFolder
from torch.utils.data import DataLoader
from sklearn.metrics import f1_score
from model import build,transform,device
from labels import CLASSES

def main():
 p=argparse.ArgumentParser();p.add_argument('--data',default='data/prepared');p.add_argument('--arch',choices=['efficientnet_v2_s','mobilenet_v2'],default='efficientnet_v2_s');p.add_argument('--epochs',type=int,default=15);p.add_argument('--batch',type=int,default=8);p.add_argument('--size',type=int,default=224);p.add_argument('--out',default='models/efficientnet.pth');p.add_argument('--resume',default=None);p.add_argument('--lr',type=float,default=1e-4);a=p.parse_args()
 random.seed(42);np.random.seed(42);torch.manual_seed(42);dev=device();print('Device:',dev)
 ds={s:ImageFolder(Path(a.data)/s,transform=transform(a.size,s=='train')) for s in ['train','val']}
 assert all(d.classes==CLASSES for d in ds.values()),'Thieu lop hoac sai ten lop'
 loaders={s:DataLoader(d,batch_size=a.batch,shuffle=s=='train',num_workers=0) for s,d in ds.items()}
 m=build(a.arch,len(CLASSES),a.resume is None).to(dev)
 if a.resume:
  ckpt=torch.load(a.resume,map_location='cpu')
  assert ckpt['classes']==CLASSES,'Sai danh sach lop'
  assert ckpt['arch']==a.arch,'Sai kien truc'
  assert ckpt['size']==a.size,'Sai kich thuoc anh'
  m.load_state_dict(ckpt['state_dict'])
  print('Loaded checkpoint:',a.resume,flush=True)
  counts=np.bincount(ds['train'].targets,minlength=len(CLASSES));weights=1/np.sqrt(counts);weights/=weights.mean();loss=nn.CrossEntropyLoss(weight=torch.tensor(weights,dtype=torch.float32,device=dev));opt=torch.optim.AdamW(m.parameters(),lr=a.lr);sched=torch.optim.lr_scheduler.CosineAnnealingLR(opt,a.epochs);best=-1;history=[];patience=0;out=Path(a.out);out.parent.mkdir(parents=True,exist_ok=True)
 for epoch in range(a.epochs):
  row={'epoch':epoch+1}
  for s,loader in loaders.items():
   m.train(s=='train');ys=[];ps=[];total=0
   with torch.set_grad_enabled(s=='train'):
    for x,y in loader:
     x,y=x.to(dev),y.to(dev);z=m(x);l=loss(z,y)
     if s=='train':opt.zero_grad();l.backward();opt.step()
     total+=l.item()*len(y);ys.extend(y.cpu().tolist());ps.extend(z.argmax(1).cpu().tolist())
   row[s+'_loss']=total/len(ys);row[s+'_accuracy']=float(np.mean(np.array(ys)==ps));row[s+'_f1']=f1_score(ys,ps,average='macro',labels=list(range(len(CLASSES))),zero_division=0)
  sched.step();history.append(row);print(row,flush=True)
  if row['val_f1']>best:
   best=row['val_f1'];patience=0;torch.save({'state_dict':{k:v.cpu() for k,v in m.state_dict().items()},'classes':CLASSES,'arch':a.arch,'size':a.size},out)
  else:patience+=1
  out.with_suffix('.json').write_text(json.dumps(history,indent=2))
  if patience>=5:break
if __name__=='__main__':main()
