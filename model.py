import torch
from torch import nn
from torchvision import models,transforms

def build(arch,n,pretrained=False):
 if arch=='efficientnet_v2_s':
  m=models.efficientnet_v2_s(weights=models.EfficientNet_V2_S_Weights.DEFAULT if pretrained else None)
 else:m=models.mobilenet_v2(weights=models.MobileNet_V2_Weights.DEFAULT if pretrained else None)
 m.classifier[-1]=nn.Linear(m.classifier[-1].in_features,n);return m

def transform(size,train=False):
 ops=[transforms.Resize((size,size))]
 if train:ops += [transforms.RandomHorizontalFlip(),transforms.RandomRotation(15),transforms.ColorJitter(.15,.15,.1)]
 return transforms.Compose(ops+[transforms.ToTensor(),transforms.Normalize([.485,.456,.406],[.229,.224,.225])])

def device():return torch.device('cuda' if torch.cuda.is_available() else 'mps' if torch.backends.mps.is_available() else 'cpu')
