import sys, json, math
sys.path.insert(0,'/home/claude/thedigitalprompt-media/tools')
import render as R
from PIL import Image
_cache={}
def img(p):
    if p not in _cache: _cache[p]=Image.open(p).convert('RGB')
    return _cache[p]
orig=R.frame
def frame(scene,t,dur):
    if scene.get('kind')!='shot': return orig(scene,t,dur)
    im=Image.new('RGB',(R.W,R.H),R.NAVY); d=R.ImageDraw.Draw(im); R.logo(d)
    x0,y0,x1,y1=60,230,R.W-60,1010
    d.rounded_rectangle((x0,y0,x1,y1),36,fill=R.CARD,outline=R.CARD2,width=3)
    for i,c in enumerate([(239,68,68),(234,179,8),(34,197,94)]):
        d.ellipse((x0+34+i*40,y0+30,x0+58+i*40,y0+54),fill=c)
    d.text((x0+170,y0+26),scene.get('app',''),font=R.F_UI,fill=R.SLATE)
    src=img(scene['img']); bw,bh=x1-x0-40,y1-y0-110
    z=1+0.08*R.ease(t/dur)
    sw=src.width/z; sh=sw*bh/bw
    if sh>src.height: sh=src.height; sw=sh*bw/bh
    fy=scene.get('fy',0.0)
    cx=(src.width-sw)*scene.get('fx',0.0); cy=(src.height-sh)*fy
    crop=src.crop((int(cx),int(cy),int(cx+sw),int(cy+sh))).resize((bw,bh))
    a=R.ease(t/0.4)
    if a<1: crop=Image.blend(Image.new('RGB',crop.size,R.CARD),crop,a)
    mask=Image.new('L',(bw,bh),0); R.ImageDraw.Draw(mask).rounded_rectangle((0,0,bw,bh),18,fill=255)
    im.paste(crop,(x0+20,y0+90),mask)
    if scene.get('label'):
        lab=scene['label']; lw=d.textlength(lab,font=R.F_LABEL)
        d.rounded_rectangle((x0,y0-74,x0+lw+48,y0-18),28,fill=R.TEAL); d.text((x0+24,y0-70),lab,font=R.F_LABEL,fill=R.NAVY)
    R.draw_caption(d,scene.get('caption',''),1090,R.F_HOOK if scene.get('hook') else R.F_CAP,hl=scene.get('hl',()))
    if scene.get('hook'): d.rectangle((R.W/2-160,1060,R.W/2-160+320*R.ease(t/0.6),1068),fill=R.TEAL)
    if scene.get('note'): d.text((R.W/2,1600),scene['note'],font=R.inter(30,'Medium'),fill=R.SLATE,anchor='mt')
    return im
R.frame=frame
if __name__=='__main__':
    spec=json.load(open(sys.argv[1]))
    if len(sys.argv)>3:
        s=spec['scenes'][int(sys.argv[3])]; frame(s,s['dur']*0.9,s['dur']).save(sys.argv[2]); sys.exit()
    print(R.render(spec,sys.argv[2]))
