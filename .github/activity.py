from pathlib import Path
import re,json,math,xml.etree.ElementTree as ET
from html import escape
import subprocess

out = Path("media")
owner = "762953670-ux"


def fetch(url):
    return subprocess.check_output(
        ["curl", "-fsSL", "--retry", "3", "--max-time", "30", url],
        encoding="utf-8",
    )


def public_repos():
    result = []
    page = 1
    while True:
        batch = json.loads(fetch(
            f"https://api.github.com/users/{owner}/repos?type=owner&per_page=100&page={page}"
        ))
        result.extend(batch)
        if len(batch) < 100:
            return result
        page += 1


def rect(x,y,w,h,c,r=0,extra=''):
 return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}" {extra}/>'
def path(d,c,w=2,extra=''):
 return f'<path d="{d}" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" fill="none" {extra}/>'
def txt(x,y,s,size,c='white',bold=400,mono=False,extra=''):
 font='Consolas,monospace' if mono else 'Arial,sans-serif'
 return f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{bold}" fill="{c}" {extra}>{escape(s)}</text>'
def save(name,h,b,w=960):
 s=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'+b+'</svg>'
 ET.fromstring(s)
 (out/(name+'.svg')).write_text(s,encoding='utf8')
aqua='#6cfff1'
violet='#c4a1ff'
cal = fetch(f"https://github.com/users/{owner}/contributions")
days=re.findall(r'data-ix="(\d+)"[^>]*data-date="([\d-]+)" id="contribution-day-component-(\d+)-\d+" data-level="(\d+)"',cal)
assert len(days)>350
active=sorted((int(x),int(y),int(l)) for x,date,y,l in days if int(l))
count=sum(map(int,re.findall(r'>(\d+) contributions? on ',cal)))
repos = public_repos()
assert count>=len(active)
print(len(repos), "public repos,", count, "contributions")
for mode in ['light','dark']:
 dark=mode=='dark'
 ink,muted,bg,edge,purple=('#f4ecff','#c0b7d3','#15111f','#393049','#bd96ff') if dark else ('#201336','#554966','#f8f6ff','#ded6ee','#6836c4')
 b=rect(1,1,958,276,bg,15,f'stroke="{edge}"')
 for i,(k,v) in enumerate([('Public repos',len(repos)),('Stars incl. forks',sum(r['stargazers_count'] for r in repos)),('Contributions',count),('Active days',len(active))]):
  x=30+i*234
  label = ['公开仓库', '获星数（含分叉）', '贡献次数', '活跃天数'][i]
  b+=txt(x,28,k,18,muted,600)+txt(x,51,label,16,muted)+txt(x,92,str(v),36,ink,700)
 dots=['#2c263b' if dark else '#e5def4','#ae90ec','#935af9','#8044e5','#6822ff']
 route=[(-1,3)]
 for x,y,l in active+[(53,3,0)]:
  a,c=route[-1]
  route.extend((u,c) for u in range(a+1,x+1))
  route.extend((x,u) for u in range(c+(1 if y>c else -1),y+(1 if y>c else -1),1 if y>c else -1))
 def xy(x,y):return (38+x*17,119+y*17)
 for x,date,y,l in days:
  x,y,l=map(int,(x,y,l))
  X,Y=xy(x,y)
  b+=rect(X-7,Y-7,14,14,dots[0],3)
  if l:
   t=(route.index((x,y))+1)/(len(route)+10)
   b+=f'<rect x="{X-7}" y="{Y-7}" width="14" height="14" rx="3" fill="{dots[l]}"><animate attributeName="opacity" dur="14s" repeatCount="indefinite" calcMode="discrete" values="1;0;1;1" keyTimes="0;{t:.5f};0.995;1"/></rect>'
 for i in reversed(range(7)):
  coords=[xy(*p) for p in [( -1,3)]*(i+1)+route+[(53,3)]*(10-i)]
  b+=f'<rect x="-7" y="-7" width="14" height="14" rx="4" fill="{(aqua if dark else "#008378") if i==0 else purple}" opacity="{1-i*.105}"><animateTransform attributeName="transform" type="translate" values="'+';'.join(f'{x} {y}' for x,y in coords)+'" dur="14s" repeatCount="indefinite"/></rect>'
 b+=txt(30,259,'公开贡献   /   PUBLIC ACTIVITY    /    '+min(d[1] for d in days)+'    —    '+max(d[1] for d in days),16,muted,400,False)
 save('activity-'+mode,278,b)
