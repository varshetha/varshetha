"""Render public GitHub contribution analytics into a self-hosted SVG."""
import datetime as dt
import json, os, pathlib, urllib.request
query = '''query($login: String!) { user(login: $login) { followers {totalCount} repositories(ownerAffiliations: OWNER, privacy: PUBLIC) {totalCount} contributionsCollection { contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } } } } }'''
req = urllib.request.Request('https://api.github.com/graphql', data=json.dumps({'query':query,'variables':{'login':os.environ['GH_USER']}}).encode(), headers={'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Content-Type':'application/json','User-Agent':'profile-art'})
with urllib.request.urlopen(req, timeout=30) as res: data=json.load(res)
if data.get('errors'): raise RuntimeError(data['errors'])
u=data['data']['user']; cal=u['contributionsCollection']['contributionCalendar']
days=sorted((d['date'],d['contributionCount']) for w in cal['weeks'] for d in w['contributionDays'])
today=dt.datetime.now(dt.timezone.utc).date().isoformat()
days=[(date,count) for date,count in days if date<=today]
longest=streak=0
for _,n in days:
    streak=streak+1 if n else 0
    longest=max(longest,streak)
# Ignore an unfinished zero-contribution day for the current streak.
active=days[:-1] if days and days[-1][0]==today and days[-1][1]==0 else days
current=0
for _,n in reversed(active):
    if not n: break
    current+=1
recent=days[-30:]; peak=max(1,*(n for _,n in recent)); pts=[(45+i*810/max(1,len(recent)-1),335-n*135/peak) for i,(_,n) in enumerate(recent)]
path=' '.join(f'{x:.1f},{y:.1f}' for x,y in pts)
area=f'45,335 {path} 855,335'
metrics=[(cal['totalContributions'],'Contributions · last year'),(current,'Current streak · days'),(longest,'Longest streak · days'),(u['repositories']['totalCount'],'Public repositories')]
parts=['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="390" viewBox="0 0 900 390"><defs><linearGradient id="fill" x2="0" y2="1"><stop stop-color="#e98acb" stop-opacity=".4"/><stop offset="1" stop-color="#e98acb" stop-opacity="0"/></linearGradient></defs><rect width="899" height="389" x=".5" y=".5" rx="13" fill="#10101e" stroke="#47304e"/><g font-family="Arial,Helvetica,sans-serif"><text x="28" y="33" font-size="17" fill="#f4b6df" font-weight="bold">GITHUB / ACTIVITY OVERVIEW</text>']
for i,(v,label) in enumerate(metrics):
    x=112.5+225*i
    parts.append(f'<text x="{x}" y="91" text-anchor="middle" font-size="30" font-weight="bold" fill="#f6efff">{v:,}</text><text x="{x}" y="115" text-anchor="middle" font-size="12" fill="#e7a7cf">{label}</text>')
    if i<3: parts.append(f'<path d="M{225*(i+1)} 56 V125" stroke="#45334b"/>')
parts.append('<path d="M28 145 H872" stroke="#45334b"/><text x="28" y="175" font-size="15" font-weight="bold" fill="#f4b6df">Contribution activity · last 30 days</text>')
for i in range(4):
    y=200+45*i; parts.append(f'<path d="M45 {y} H855" stroke="#333046" stroke-dasharray="3 5"/>')
parts.append(f'<polygon points="{area}" fill="url(#fill)"/><polyline points="{path}" fill="none" stroke="#f49ad3" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>')
for x,y in pts: parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.6" fill="#f8b2df"/>')
if recent:
    parts.append(f'<text x="45" y="358" font-size="12" fill="#a7a1ba">{recent[0][0]}</text><text x="855" y="358" text-anchor="end" font-size="12" fill="#a7a1ba">{recent[-1][0]}</text>')
parts.append('</g></svg>')
pathlib.Path('dist').mkdir(exist_ok=True); pathlib.Path('dist/analytics.svg').write_text(''.join(parts))
