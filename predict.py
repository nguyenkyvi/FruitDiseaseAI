import torch
from model import build,transform
from labels import CLASSES

def load(path):
 ck=torch.load(path,map_location='cpu',weights_only=True);assert ck['classes']==CLASSES
 m=build(ck['arch'],len(CLASSES));m.load_state_dict(ck['state_dict']);m.eval();return m,ck

def predict(m,ck,img):
 x=transform(ck['size'])(img.convert('RGB')).unsqueeze(0)
 with torch.no_grad():p=m(x).softmax(1)[0]
 return x,p
