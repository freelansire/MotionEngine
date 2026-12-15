"""Original procedural motion graphics, Python/Pillow/NumPy, FFmpeg export."""
import argparse,json,math,os,subprocess
from pathlib import Path
from functools import lru_cache
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageColor
ROOT=Path(__file__).parent; W,H=1280,720
@lru_cache(None)
def font(n,w='Regular'):
    base=Path(os.environ.get('MOTION_FONT_DIR','/usr/share/fonts/opentype/inter'))
    for p in [base/f'InterDisplay-{w}.otf',base/f'Inter-{w}.otf',Path('/usr/share/fonts/truetype/dejavu')/('DejaVuSans.ttf' if w=='Regular' else 'DejaVuSans-Bold.ttf')]:
        if p.exists():return ImageFont.truetype(str(p),n)
    return ImageFont.truetype('Arial.ttf',n)
def ease(x):
    x=max(0,min(1,x));return x*x*(3-2*x)
def out(x):return 1-(1-max(0,min(1,x)))**3
def rgb(c):return ImageColor.getrgb(c) if isinstance(c,str) else c
def mix(a,b,t):return tuple(int(x+(y-x)*t) for x,y in zip(rgb(a),rgb(b)))
def txt(d,xy,s,n=24,c='#fff',w='Regular',anchor='lt'):d.text(xy,s,font=font(n,w),fill=c,anchor=anchor)
def label(d,xy,s,c='#9dada9'):txt(d,xy,s,17,c,'Medium')
def line(d,xy,c,width=1):d.line(xy,fill=c,width=width)
def grid(d,c='#252b2a'):
    for x in range(64,W,96):line(d,(x,0,x,H),c)
    for y in range(48,H,96):line(d,(0,y,W,y),c)
def bg(c):return Image.new('RGB',(W,H),c)
def fit(d,s,maxw,n):
    while d.textlength(s,font=font(n,'Black'))>maxw and n>12:n-=2
    return n
def type_frame(t,c,bad=False):
    a=c['accent'];dark='#151b19';cream='#f4f5e9';m={'end_card':False,'critical_bounds':[]};im=bg(dark);d=ImageDraw.Draw(im)
    if t<3.7:
        grid(d);label(d,(64,52),c['brand'],a);label(d,(1010,52),'01 — MANIFESTO',a)
        txt(d,(64-int((1-out(t/.65))*420),151),'MOVE',238,cream,'Black');txt(d,(64+int((1-out((t-.25)/.7))*580),365),'WITH',183,a,'Black')
        line(d,(64,601,1216,601),'#526059');label(d,(64,629),'A STUDY IN KINETIC TYPE');label(d,(1010,629),'01 / 03')
        for i in range(7):
            x=945+i*34;y=454-int(100*math.sin(i*.35+t*2)**2);d.rectangle((x,y,x+16,560),fill=a if i%2==0 else '#5b7160')
    elif t<7.3:
        im=bg(a);d=ImageDraw.Draw(im);k=out((t-3.7)/.6);label(d,(64,52),c['brand'],dark);label(d,(1010,52),'02 — INTENT',dark)
        for i in range(12):
            x=790+i*48;line(d,(x,110,x-350,620),'#a5c53d',2)
        txt(d,(64,170+int(100*(1-k))),'PURPOSE.',190,dark,'Black');d.rectangle((64,430,64+int(1152*k),492),fill=dark)
        if k>.65:txt(d,(84,448),'DESIGN THAT REFUSES TO STAND STILL',26,a,'Bold')
        label(d,(64,629),'MOTION / DIRECTION / RHYTHM',dark);label(d,(1010,629),'02 / 03',dark)
    elif t<10.8:
        grid(d);label(d,(64,52),c['brand'],a);label(d,(1010,52),'03 — ACTION',a)
        for i,s in enumerate(['THINK.','MAKE.','MOVE.']):
            v=out((t-7.3-i*.22)/.5);txt(d,(64+int((1-v)*(-500 if i%2==0 else 650)),136+i*146),s,134,a if i==2 else cream,'Black')
        cx,cy,r=1015,359,152;d.ellipse((cx-r,cy-r,cx+r,cy+r),outline='#526059',width=2);ex=cx+int(r*math.cos(t*1.7));ey=cy+int(r*math.sin(t*1.7));line(d,(cx,cy,ex,ey),a,5);d.ellipse((ex-9,ey-9,ex+9,ey+9),fill=a)
        label(d,(64,629),'CREATIVE MOTION CONCEPT');label(d,(1010,629),'03 / 03')
    else:
        im=bg(a);d=ImageDraw.Draw(im);m['end_card']=True
        for x in [64,102]:d.polygon([(x,105),(x+28,64),(x+57,64),(x+29,105)],fill=dark)
        label(d,(180,78),c['brand'],dark);s=c['cta'];n=fit(d,s,1120,106);x=840 if bad else 64
        txt(d,(x,298),s,n,dark,'Black');m['critical_bounds'].append(list(d.textbbox((x,298),s,font=font(n,'Black'),anchor='lt')))
        line(d,(64,551,1216,551),dark,2);txt(d,(64,577),'SHIFT / MOTION CONCEPT',28,dark,'Bold');txt(d,(1216,577),'2026',28,dark,'Bold','rt')
    if bad and 13.1<=t<13.6:im=bg(dark);m={'end_card':False,'critical_bounds':[]}
    return im,m
# Procedural 3D surfaces. Orthographic camera, painter sorting and diffuse lighting.
def torus(R,r,center,n=48,m=12):
    u,v=np.meshgrid(np.arange(n)*2*np.pi/n,np.arange(m)*2*np.pi/m,indexing='ij');verts=np.stack([(R+r*np.cos(v))*np.cos(u),(R+r*np.cos(v))*np.sin(u),r*np.sin(v)],-1).reshape(-1,3)+center
    return verts,np.array([(i*m+j,((i+1)%n)*m+j,((i+1)%n)*m+(j+1)%m,i*m+(j+1)%m) for i in range(n) for j in range(m)])
def cyl(r,h,center,n=40):
    th=np.arange(n)*2*np.pi/n;ring=np.stack([r*np.cos(th),np.zeros(n),r*np.sin(th)],1);v=np.concatenate([ring+[0,-h/2,0],ring+[0,h/2,0]])+center
    f=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[(0,i+1,i,0) for i in range(1,n-1)]+[(n,n+i,n+i+1,n) for i in range(1,n-1)];return v,np.array(f)
PARTS=[(*cyl(.78,.17,(0,-1.43,0)),'#777b81','base'),(*cyl(.64,.055,(0,-1.32,0)),'#b7b5ad','base'),(*cyl(.075,1.66,(0,-.47,0),20),'#a2a7a9','stem'),(*cyl(.18,.25,(0,.36,0),24),'#888b8e','stem'),(*torus(.71,.095,(0,1,0)),'#c2c5c6','ring'),(*torus(.71,.035,(0,1,.09)),'#ffd29a','light')]
@lru_cache(None)
def product_bg():
    y,x=np.ogrid[:H,:W];r=np.sqrt(((x-860)/650)**2+((y-340)/460)**2);k=np.maximum(0,1-r)[...,None];a=np.array([15,20,28]);b=np.array([53,57,62]);return Image.fromarray(np.uint8(a+(b-a)*k))
def product_draw(im,t,explode):
    d=ImageDraw.Draw(im);cx,cy,scale=865,358,154
    for i in range(25,0,-1):
        f=i/25;d.ellipse((cx-153*f,cy+248-22*f,cx+153*f,cy+248+22*f),fill=mix('#151b24','#10151c',1-f))
    a=.30+.55*math.sin(t*.50);pitch=.14;ca,sa=math.cos(a),math.sin(a);cp,sp=math.cos(pitch),math.sin(pitch);rot=np.array([[ca,0,sa],[0,1,0],[-sa,0,ca]])@np.array([[1,0,0],[0,cp,-sp],[0,sp,cp]])
    polys=[]
    for v,f,color,part in PARTS:
        shift={'base':(0,-.20*explode,0),'stem':(0,0,0),'ring':(0,.36*explode,0),'light':(0,.36*explode,.30*explode)}[part];q=(v+shift)@rot;p=np.column_stack([cx+q[:,0]*scale,cy-q[:,1]*scale]);xyz=q[f];norm=np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]);norm/=np.maximum(np.linalg.norm(norm,axis=1,keepdims=True),1e-9);shade=np.clip(.28+.82*np.abs(norm@np.array([-.45,.64,.62])),0,1);zz=xyz[:,:,2].mean(1)
        for face,z,l in zip(f,zz,shade):polys.append((z,p[face],rgb(color) if part=='light' else mix('#20232a',color,float(l))))
    for z,p,col in sorted(polys,key=lambda x:x[0]):d.polygon([tuple(x) for x in p],fill=col)
def form_frame(t,c):
    a=c['accent'];im=product_bg().copy();d=ImageDraw.Draw(im);label(d,(64,52),c['brand'],a);label(d,(1000,52),'PRODUCT STUDY','#b5b6ba');line(d,(64,93,1216,93),'#484b50')
    if t<3.4:title=['LIGHT','IN FORM.'];sub='A sculptural desk light.';ch='01 / SILHOUETTE'
    elif t<7.7:title=['DESIGNED','TO OPEN.'];sub='Modular housing. Illuminated ring.';ch='02 / ASSEMBLY'
    elif t<9.4:title=['WARM','BY DESIGN.'];sub='A soft, integrated light source.';ch='03 / DETAIL'
    else:title=['LUMA','/ 01'];sub='LIGHT, RECONSIDERED.';ch='END CARD'
    e=ease((t-3.4)/.9)*(1-ease((t-6.7)/1.0));product_draw(im,t,e);d=ImageDraw.Draw(im)
    if 3.4<=t<7.7 and e>.3:
        line(d,(1028,160,1132,135,1210,135),a,2);txt(d,(1210,111),'LED RING',16,a,'Medium','rt');line(d,(805,572,706,603,649,603),a,2);txt(d,(649,580),'BASE',16,a,'Medium','rt')
    label(d,(64,151),ch,a)
    for i,s in enumerate(title):txt(d,(64,207+i*95),s,fit(d,s,640,93),'#f4f0e8','Black')
    txt(d,(64,441),sub,25,'#c3c5c7');line(d,(64,567,445,567),'#555b60',2)
    if t>=9.4:d.rounded_rectangle((64,592,405,648),radius=28,fill=a);txt(d,(234,620),'EXPLORE THE FORM',20,'#151b24','Bold','mm')
    else:label(d,(64,601),'PROCEDURAL 3D / MOTION DESIGN')
    label(d,(1046,655),'CONCEPT / 2026');return im,{'end_card':t>=9.4,'critical_bounds':[]}
@lru_cache(None)
def particles(seed):return np.random.default_rng(seed).uniform(0,1,(150,4))
def data_frame(t,c):
    a=c['accent'];im=bg('#101b23');d=ImageDraw.Draw(im);grid(d,'#1c2c35');label(d,(64,52),'MOTIONENGINE / DATA STUDY',a);label(d,(1040,52),'SYNTHETIC DATA');line(d,(64,92,1216,92),'#3d5660');txt(d,(64,125),c['title'],fit(d,c['title'],1152,82),'#eaf3f3','Black');label(d,(68,218),'PARAMETRIC ANIMATION / DETERMINISTIC RENDER')
    v=np.array(c['values'],dtype=float);n=len(v);p=ease((t-.4)/(c['duration']-3));reveal=1+p*(n-1);l,top,r,b=68,285,1212,570
    for z in range(0,101,25):
        y=b-(b-top)*z/100;line(d,(l,y,r,y),'#30444e');txt(d,(l,y-20),str(z),13,'#9cabb0')
    pts=[(l+(r-l)*i/(n-1),b-(b-top)*val/100) for i,val in enumerate(v)];idx=min(n-1,int(reveal-1));f=reveal-1-idx;vis=pts[:idx+1];end=pts[idx]
    if idx<n-1:end=(pts[idx][0]+f*(pts[idx+1][0]-pts[idx][0]),pts[idx][1]+f*(pts[idx+1][1]-pts[idx][1]));vis=vis+[end]
    if len(vis)>1:d.polygon([(l,b)]+vis+[(end[0],b)],fill='#193d40');line(d,vis,a,5)
    for x,y in pts[:idx+1]:d.ellipse((x-5,y-5,x+5,y+5),fill=a)
    for px,py,speed,rad in particles(c['seed']):
        x=l+((px+t*(.018+speed*.018))%1)*(r-l);y=top+py*(b-top);rr=1+rad*2;d.ellipse((x-rr,y-rr,x+rr,y+rr),fill='#477475')
    d.ellipse((end[0]-9,end[1]-9,end[0]+9,end[1]+9),fill='#f6fffc',outline=a,width=3);cur=100*(b-end[1])/(b-top);txt(d,(1212,236),f'{cur:04.1f}',58,a,'Bold','rb');label(d,(68,620),c['unit'],a);label(d,(425,620),f'{n} SAMPLES / SEED {c["seed"]}');label(d,(1022,620),'GENERATED / 2026');return im,{'end_card':False,'critical_bounds':[]}
def render(mode,config,output,bad=False):
    if (config['width'],config['height'])!=(W,H):raise ValueError('Layout authored for 1280x720.')
    fps=config['fps'];c=config[mode];n=round(c['duration']*fps)
    if mode=='data' and (len(c['values'])<2 or any(not 0<=x<=100 for x in c['values'])):raise ValueError('Use two or more values in 0–100.')
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-an','-c:v','libx264','-threads','2','-preset','fast','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart',str(output)];p=subprocess.Popen(cmd,stdin=subprocess.PIPE);audit=[]
    try:
        for i in range(n):
            t=i/fps;im,m=type_frame(t,c,bad) if mode=='type' else form_frame(t,c) if mode=='form' else data_frame(t,c);p.stdin.write(im.tobytes());audit.append({'frame':i,'time':t,**m})
        p.stdin.close();code=p.wait()
        if code:raise RuntimeError(f'FFmpeg returned {code}')
    except BaseException:p.kill();p.wait();raise
    Path(str(output)+'.frames.json').write_text(json.dumps({'width':W,'height':H,'fps':fps,'frames':audit},indent=1));print(f'{output}: {n} frames at {fps} fps')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['type','form','data']);p.add_argument('--config',type=Path,default=ROOT/'config.json');p.add_argument('--out',type=Path,required=True);p.add_argument('--defective',action='store_true');a=p.parse_args();render(a.mode,json.loads(a.config.read_text()),a.out,a.defective)
