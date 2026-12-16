from pathlib import Path
import json
import subprocess
from collections import Counter
from datetime import date, datetime, timezone, timedelta
from math import pi
from xml.etree import ElementTree

def api(*args):
    return json.loads(subprocess.check_output(["gh", "api", *args]))

query = """query {
 user(login:"bielllg"){
  contributionsCollection {
   totalCommitContributions
   contributionCalendar { totalContributions weeks { contributionDays {date contributionCount} } }
  }
  repositories(first:100,privacy:PUBLIC,ownerAffiliations:OWNER,isFork:false,orderBy:{field:PUSHED_AT,direction:DESC}){
   totalCount nodes { languages(first:50,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}} }
  }
 }
}"""
user = api("graphql", "-f", "query=" + query)["data"]["user"]
repos = user["repositories"]
languages = Counter()
for repo in repos["nodes"]:
    for edge in repo["languages"]["edges"]:
        languages[edge["node"]["name"]] += edge["size"]

hours = Counter()
commits = api("search/commits?q=author:bielllg+is:public&sort=author-date&order=desc&per_page=100")["items"]
for item in commits:
    local = datetime.fromisoformat(item["commit"]["author"]["date"]).astimezone(timezone(timedelta(hours=-3)))
    hours[local.weekday(), local.hour] += 1

collection = user["contributionsCollection"]
calendar = collection["contributionCalendar"]
days = [day for week in calendar["weeks"] for day in week["contributionDays"]]
months, weekdays = Counter(), Counter()
run = longest = current = 0
for day in days:
    count = day["contributionCount"]
    stamp = date.fromisoformat(day["date"])
    months[stamp.strftime("%Y-%m")] += count
    weekdays[stamp.weekday()] += count
    run = run + 1 if count else 0
    longest = max(longest, run)
    if count or day != days[-1]:
        current = run

parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="920" height="756" viewBox="0 0 920 756" font-family="Arial,sans-serif">']
add = parts.append

def box(x,y,w,h,fill="#0c121a",stroke="#354250",radius=10):
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}" stroke="{stroke}"/>')

def label(x,y,value,size=15,color="#eef5ff",anchor="start",weight=400):
    add(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}" font-weight="{weight}">{value}</text>')

blue = "#27aeff"
muted = "#afc4da"
add('<defs><linearGradient id="area" x2="0" y2="1"><stop stop-color="#128afa" stop-opacity=".65"/><stop offset="1" stop-color="#128afa" stop-opacity=".03"/></linearGradient></defs>')
for x,y,title in [(1,1,"Evolução das contribuições"),(467,1,"Linguagens por volume de código"),(1,226,"Atividade por dia da semana"),(467,226,"Horários dos commits públicos")]:
    box(x,y,452,212)
    label(x+17,y+29,title,18,weight=700)

series = list(months.items())[-12:]
peak = max(4, ((max(months.values())+3)//4)*4)
points = []
for i in range(5):
    y = 172-i*30
    box(46,y,385,1,"#233040","none",0)
    label(38,y+5,i*peak//4,13,muted,"end")
for i,(month,n) in enumerate(series):
    x = 49+i*34
    points.append((x,172-120*n/peak))
    label(x,195,"Jan Fev Mar Abr Mai Jun Jul Ago Set Out Nov Dez".split()[int(month[-2:])-1],13,muted,"middle")
line = " ".join(f"{x},{y:.1f}" for x,y in points)
add("""<clipPath id="reveal"><rect x="42" y="42" width="390" height="140">
<animate attributeName="width" values="0;390;390;0" keyTimes="0;.34;.94;1" dur="9s" repeatCount="indefinite"/>
</rect></clipPath><g clip-path="url(#reveal)">""")
add(f'<polygon points="49,172 {line} 423,172" fill="url(#area)"/><polyline points="{line}" fill="none" stroke="{blue}" stroke-width="3"/>')
for x,y in points:
    add(f'<circle cx="{x}" cy="{y}" r="4" fill="white" stroke="{blue}" stroke-width="2"/>')

add("</g>")
offset = 0
groups = languages.most_common(4)
groups.append(("Outras",sum(languages.values())-sum(n for _,n in groups)))
for i,(name,n) in enumerate(groups):
    ratio = n/sum(languages.values())
    color = ["#238fff","#ffce4b","#ff794e","#9776fa","#71869d"][i]
    length = 2*pi*63
    start = .02 + .32 * offset / length
    finish = start + .32 * ratio
    if not n:
        continue
    add(f'<circle cx="563" cy="122" r="63" fill="none" stroke="{color}" stroke-width="17" stroke-dasharray="{ratio*length} {length}" stroke-dashoffset="{-offset}" transform="rotate(-90 563 122)">')
    empty = f"0 {length}"
    full = f"{ratio*length} {length}"
    add(f'<animate attributeName="stroke-dasharray" values="{empty};{empty};{full};{full};{empty}" keyTimes="0;{start};{finish};.94;1" dur="9s" repeatCount="indefinite"/></circle>')
    offset += ratio*length
    box(660,55+i*29,13,13,color,"none",7)
    label(682,67+i*29,name,14)
    label(901,67+i*29,f"{ratio:.1%}".replace(".",","),14,anchor="end")
label(563,121,len(languages),26,anchor="middle",weight=700)
label(563,141,"linguagens",13,muted,"middle")

for i,name in enumerate("Seg Ter Qua Qui Sex Sáb Dom".split()):
    x = 44+60*i
    height = 111*weekdays[i]/max(1,max(weekdays.values()))
    bar_color = "#369df6" if i < 5 else "#36cf90"
    start = .02 + i * .024
    times = f"0;{start};{start + .18};.94;1"
    add(f'<rect x="{x-18}" y="{399-height}" width="36" height="{height}" rx="3" fill="{bar_color}">')
    for attribute, low, high in [("y",399,399-height), ("height",0,height)]:
        add(f'<animate attributeName="{attribute}" values="{low};{low};{high};{high};{low}" keyTimes="{times}" dur="9s" repeatCount="indefinite"/>')
    add("</rect>")
    label(x,391-height,weekdays[i],15,anchor="middle")
    label(x,421,name,14,muted,"middle")
    label(485,282+i*17,name,13,muted)
    for hour in range(24):
        value = hours[i,hour]
        intensity = round(4*(value/max(1,max(hours.values(),default=0)))**0.5)
        color = ["#142436","#144b77","#067dc6","#1eabff","#72deff"][intensity]
        box(525+hour*15.5,271+i*17,13,14,color,"none",2)
for h in range(0,24,4):
    label(525+h*15.5,405,f"{h:02}h",13,muted)
label(485,427,f"{len(commits)} commits mais recentes · Brasília",13,muted)
box(1,452,918,167)
label(20,484,f'{calendar["totalContributions"]} contribuições · últimos 12 meses',18,weight=700)
label(899,484,stamp.strftime("%d/%m/%Y"),14,muted,"end")
for i,week in enumerate(calendar["weeks"]):
    for day in week["contributionDays"]:
        row = (date.fromisoformat(day["date"]).weekday()+1)%7
        color = ["#172330","#08472b","#09743e","#22ad5b","#5aea85"][min(4,day["contributionCount"])]
        box(21+i*16.4,500+row*15,13.5,12,color,"none",2)
def duration(days):
    return "1 dia" if days == 1 else f"{days} dias"

stats = [(collection["totalCommitContributions"],"Commits"),(repos["totalCount"],"Repos próprios"),(len(languages),"Linguagens"),(duration(current),"Sequência atual"),(duration(longest),"Maior sequência")]
for i,(value,title) in enumerate(stats):
    x = 1+i*186
    box(x,633,174,79)
    label(x+87,665,value,23,blue,"middle",700)
    label(x+87,691,title,15,anchor="middle")
label(460,741,"Código de repositórios públicos próprios · Sequências dos últimos 12 meses",15,muted,"middle")
add("</svg>")
result = "\n".join(parts)
ElementTree.fromstring(result)
Path("assets/activity.svg").write_text(result,encoding="utf8")

