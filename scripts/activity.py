"""Run from repository root with Python 3 and Pillow to refresh the public activity snapshot."""
from pathlib import Path
from urllib.request import Request,urlopen
import hashlib
import datetime as dt,json,re,random,math,time
from PIL import Image, ImageDraw,ImageFont

def get(url):
    for attempt in range(3):
        try:
            with urlopen(Request(url,headers={'User-Agent':'shxvansh07-profile','Accept-Language':'en-US'}),timeout=30) as r:
                return r.read().decode()
        except OSError:
            if attempt==2:
                raise
            time.sleep(5*(attempt+1))

def render(html,repo_count):
    cells=re.findall(r'data-date="([0-9-]+)" id="(contribution-day-component-\d+-\d+)" data-level="(\d)"',html)
    counts=dict(re.findall(r'for="(contribution-day-component-\d+-\d+)"[^>]*>(No|[\d,]+) contributions? on',html))
    assert len(cells)>=360 and all(k in counts for _,k,_ in cells)
    days=sorted((dt.date.fromisoformat(s),int(l),int(counts[k].replace(',','')) if counts[k]!='No' else 0) for s,k,l in cells)
    start=days[0][0]
    tiles=[(32+17*((day-start).days//7),103+17*((day-start).days%7),l,v) for day,l,v in days]
    active=[p for p in tiles if p[3]]
    assert isinstance(repo_count,int) and repo_count>0
    bg='#10132e';mint='#6af5cc';white='#fff4df';gold='#ffbb84';violet='#b7adff'
    im=Image.new('RGB',(960,300),bg);d=ImageDraw.Draw(im)
    def label(x,y,text,size,color):
        d.text((x,y),text,fill=color,font=ImageFont.load_default(size=size))
    stats=[(sum(v for _,_,v in days),'Contributions'),(repo_count,'Public repositories'),(max(v for _,_,v in days),'Best day')]
    for x,(v,name),color in zip((32,335,653),stats,(mint,white,gold)):
        label(x,16,str(v),38,color);label(x+max(68,int(d.textlength(str(v),font=ImageFont.load_default(size=38)))+12),28,name,19,white)
    d.line((32,68,926,68),'#363c60')
    for i in range((len(days)+6)//7):
        day=start+dt.timedelta(weeks=i)
        if day.day<=7 and i<51:label(32+17*i,77,day.strftime('%b'),15,'#b5bad9')
    for x,y,l,v in tiles:
        d.rectangle((x,y,x+12,y+12),['#252c50','#237e80','#2db99b','#64f2bf','#ffb170'][l])
    rng=random.Random(17)
    for i in range(65):
        x,y=rng.randrange(960),rng.randrange(230,296)
        d.rectangle((x,y,x+1,y+1),rng.choice(['#3e4774','#5e5b99','#928aca']))
    frames=[]
    for n in range(144):
        frame=im.copy();a=ImageDraw.Draw(frame)
        x=round(480-444*math.cos(math.pi*n/72));y=257+round(6*math.sin(n*math.pi/18))
        for tx,ty,l,v in active:
            dx=abs(tx+6-x)
            if dx<17:
                a.rectangle((tx-2,ty-2,tx+14,ty+14),outline=white,width=2)
                a.line((x,y-8,tx+6,ty+14),mint,width=2)
                for j in (-1,1):a.line((tx+6+j*11,ty+6,tx+6+j*15,ty+6),gold,width=2)
        # Original pixel shuttle with animated exhaust.
        for i,row in enumerate(['....W....','....W....','...WMW...','...WMW...','..VWWWV..','.VVWWWVV.','VVWWGWWVV','V..GGG..V','...OGO...','....O....']):
            for j,c in enumerate(row):
                if c=='.' or (i==9 and n%3==0):continue
                xx=x+(j-4)*4;yy=y+(i-5)*4
                a.rectangle((xx,yy,xx+3,yy+3),{'W':white,'V':violet,'O':'#ff7067','G':gold,'M':mint}[c])
        frames.append(frame)
    frames[0].save('assets/activity.gif',save_all=True,append_images=frames[1:],duration=80,loop=0,optimize=True)
    readme=Path('README.md')
    stamp=f'{start:%d %b %Y} – {days[-1][0]:%d %b %Y}'
    version = hashlib.sha256(Path('assets/activity.gif').read_bytes()).hexdigest()[:16]
    body = re.sub(r'<!--dates-->.*?<!--end-->',f'<!--dates-->{stamp}<!--end-->',readme.read_text())
    body = re.sub(r'assets/activity[.]gif(?:[?]v=[a-f0-9]+)?', f'assets/activity.gif?v={version}', body)
    readme.write_text(body)
    print(stamp,stats)

if __name__=='__main__':
    render(get('https://github.com/users/shxvansh07/contributions'),json.loads(get('https://api.github.com/users/shxvansh07'))['public_repos'])
