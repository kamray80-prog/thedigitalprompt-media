import sys
sys.path.insert(0,'/home/claude/thedigitalprompt-media/tools')
import render as R
from PIL import Image, ImageDraw
W,H=1080,1350
def base(bg):
    im=Image.new('RGB',(W,H),bg); d=ImageDraw.Draw(im); return im,d
def foot(d,i,n,dark=True):
    col=R.WHITE if dark else R.NAVY
    d.text((72,H-90),"›_",font=R.mont(34),fill=R.TEAL); d.text((128,H-86),"The Digital Prompt",font=R.mont(28,700),fill=col)
    d.text((W-72,H-86),f"{i} / {n}",font=R.inter(28,'SemiBold'),fill=R.SLATE,anchor='ra')
def text(d,t,y,font,col,maxw=930,hl=(),x=75,lh=1.18):
    for ln in R.wrap(d,t,font,maxw):
        xx=x
        for w in ln.split():
            c=R.TEAL if w.strip('.,!?:"\'').upper() in hl else col
            d.text((xx,y),w,font=font,fill=c); xx+=d.textlength(w+' ',font=font)
        y+=font.size*lh
    return y
def cover(title,sub,i,n,hl=()):
    im,d=base(R.NAVY)
    d.text((75,150),"CEO COMMAND SUITE",font=R.inter(30,'Bold'),fill=R.TEAL)
    d.rectangle((75,200,235,206),fill=R.TEAL)
    y=text(d,title,300,R.mont(96),R.WHITE,hl=hl)
    text(d,sub,y+40,R.inter(40,'Medium'),R.SLATE)
    d.text((75,H-200),"SWIPE  →",font=R.mont(34,800),fill=R.TEAL)
    foot(d,i,n); return im
def mid(num,kicker,title,body,i,n,alt=False):
    bg=(19,35,58) if not alt else (245,247,250)
    dark=not alt; tc=R.WHITE if dark else R.NAVY; bc=(203,213,225) if dark else (51,65,85)
    im,d=base(bg)
    d.ellipse((75,120,175,220),fill=R.TEAL); d.text((125,170),str(num),font=R.mont(56),fill=R.NAVY,anchor='mm')
    d.text((75,560),kicker,font=R.inter(30,'Bold'),fill=R.TEAL)
    y=text(d,title,615,R.mont(68),tc)
    text(d,body,y+30,R.inter(40,'Regular'),bc)
    foot(d,i,n,dark); return im
def close(title,cta,i,n,kw):
    im,d=base(R.TEAL)
    d.text((75,150),"YOUR WHOLE BUSINESS. ONE PLACE.",font=R.inter(30,'Bold'),fill=R.NAVY)
    y=text(d,title,300,R.mont(80),R.NAVY)
    d.rounded_rectangle((75,y+60,75+R.ImageDraw.Draw(im).textlength(kw,font=R.mont(72))+90,y+200),40,fill=R.NAVY)
    d.text((120,y+130),kw,font=R.mont(72),fill=R.TEAL,anchor='lm')
    text(d,cta,y+260,R.inter(42,'SemiBold'),R.NAVY)
    d.text((75,H-90),"›_",font=R.mont(34),fill=R.NAVY); d.text((128,H-86),"The Digital Prompt",font=R.mont(28,700),fill=R.NAVY)
    d.text((W-72,H-86),f"{i} / {n}",font=R.inter(28,'SemiBold'),fill=R.NAVY,anchor='ra')
    return im
C={
'dp-car-scattered':[
 lambda n:cover("Your business is scattered. Here's the fix.","3 systems that run a one-person business.",1,n,hl=['FIX.']),
 lambda n:mid(1,"THE PROBLEM","Ideas in your Notes app. Tasks in your head.","And your numbers? Somewhere in a spreadsheet you haven't opened since spring.",2,n,alt=True),
 lambda n:mid(2,"ORGANIZE","One dashboard for every brand.","Tasks, deadlines and revenue on one screen, plus your next post written for you.",3,n),
 lambda n:mid(3,"FUND","Your money on one page.","Credit, personal budget and business profit in one planner, with your next best moves.",4,n,alt=True),
 lambda n:mid(4,"GROW","A plan for your next income stream.","A step-by-step guide to building and selling a digital product with AI.",5,n),
 lambda n:close("All 3 are in the CEO Command Suite.","and I'll send you the link.",6,n,"Comment TOOLS")],
'dp-car-inside':[
 lambda n:cover("What's inside the CEO Command Suite","Three systems. One download. No subscription.",1,n,hl=['INSIDE']),
 lambda n:mid(1,"MULTI-BRAND CEO DASHBOARD","A 13-page prompt kit.","Fill in the worksheet, paste one prompt into Claude, and get your own dashboard with post ideas for every brand.",2,n),
 lambda n:mid(2,"CREDIT & CASH COMMAND CENTER","16 connected sections.","Credit scores and disputes, debt payoff, budgets, savings, net worth, investments and 31 affirmations.",3,n,alt=True),
 lambda n:mid(3,"DIGITAL PRODUCT INCOME BLUEPRINT","57 pages for beginners.","15 AI prompts, 40 post ideas, 150+ hashtags and a 90-day plan to build and sell your first product.",4,n),
 lambda n:close("One download. No subscription.","and I'll send you the link.",5,n,"Comment TOOLS")],
'dp-car-money-numbers':[
 lambda n:cover("5 money numbers every business owner should know","Know these and you always know where you stand.",1,n,hl=['5']),
 lambda n:mid(1,"CREDIT UTILIZATION","Card balances ÷ credit limits.","Lower is better for your score. Many guides suggest under 30%, and under 10% for the strongest scores.",2,n,alt=True),
 lambda n:mid(2,"YOUR DEBT-FREE DATE","When every balance hits $0.","It moves closer every time you add even a small extra payment.",3,n),
 lambda n:mid(3,"PROFIT MARGIN","(Revenue − expenses) ÷ revenue.","It tells you how much of every dollar your business actually keeps.",4,n,alt=True),
 lambda n:mid(4,"EMERGENCY FUND","Savings ÷ monthly essentials.","That's how many months you're covered if income stops.",5,n),
 lambda n:mid(5,"NET WORTH","What you own − what you owe.","Track it monthly. The direction matters more than the number.",6,n,alt=True),
 lambda n:close("My planner tracks all 5 for you.","and I'll send you 3 free money prompts plus the planner link. Education only, not financial advice.",7,n,"Comment BUDGET")],
}
for name,slides in C.items():
    n=len(slides)
    for i,f in enumerate(slides,1):
        f(n).save(f'car/{name}-{i}.jpg',quality=92)
print('ok')
