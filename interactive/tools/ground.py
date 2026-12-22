"""Relief, night lights and water from the rail atlas ground images, sized down. Same 1000 by 628 frame as the plates."""
import numpy as np,sys
from PIL import Image,ImageFilter
R,O=sys.argv[1],sys.argv[2]
b=open(R+'/height.bin','rb').read(); h=np.frombuffer(b,'<i2').reshape(628,1000).astype(np.float32); print(h.min(),h.max())
up=np.asarray(Image.fromarray(h).resize((2000,1256),Image.BICUBIC)); gy,gx=np.gradient(up); n=np.stack([-gx/190,-gy/190,np.ones_like(up)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True)
s=np.array([-.5,-.55,.67]); s/=np.linalg.norm(s); sh=np.clip((n@s)/s[2]*.5,0,1)
Image.fromarray((sh*255).astype(np.uint8)).save(O+'/shade.webp',quality=80)
Image.fromarray(np.clip(np.sqrt(np.clip(h,0,None)/4400)*255,0,255).astype(np.uint8)).resize((500,314),Image.BICUBIC).save(O+'/height.png')
Image.open(R+'/night.jpg').convert('L').resize((1400,879)).save(O+'/night.webp',quality=62)
Image.open(R+'/water.png').convert('L').resize((2000,1256),Image.BICUBIC).save(O+'/water.webp',quality=70)
