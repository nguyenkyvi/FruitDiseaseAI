import torch,numpy as np
from PIL import Image
from matplotlib import colormaps

def overlay(m,x,index,image):
 acts=[]
 def hook(module,inputs,output):acts.append(output)
 h=m.features[-1].register_forward_hook(hook)
 try:
  with torch.enable_grad():
   z=m(x.requires_grad_(True));g=torch.autograd.grad(z[0,index],acts[0])[0];cam=(g.mean((2,3),keepdim=True)*acts[0]).sum(1).relu()[0];cam=cam/(cam.max()+1e-8);a=np.uint8(cam.detach().cpu().numpy()*255)
 finally:h.remove()
 heat=np.asarray(Image.fromarray(a).resize(image.size,Image.Resampling.BILINEAR))/255.;rgb=np.uint8(colormaps['jet'](heat)[...,:3]*255);return Image.blend(image.convert('RGB'),Image.fromarray(rgb),.45)
