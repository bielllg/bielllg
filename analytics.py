from pathlib import Path
import json
import subprocess
from collections import Counter
from datetime import date
from math import pi, sin, cos
from xml.etree import ElementTree

def api(*args):
    return json.loads(subprocess.check_output(["gh", "api", *args]))

query = """query {
 user(login:"bielllg"){
  contributionsCollection {
   contributionCalendar { weeks { contributionDays {date contributionCount} } }
  }
 }
}"""
user = api("graphql", "-f", "query=" + query)["data"]["user"]
calendar = user["contributionsCollection"]["contributionCalendar"]
months = Counter()
for week in calendar["weeks"]:
    for day in week["contributionDays"]:
        month = date.fromisoformat(day["date"]).strftime("%Y-%m")
        months[month] += day["contributionCount"]

parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="920" height="588" viewBox="0 0 920 588" font-family="Arial,sans-serif">']
add = parts.append

def box(x,y,w,h,fill="#0c121a",stroke="#354250",radius=10):
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}" stroke="{stroke}"/>')

def label(x,y,value,size=15,color="#eef5ff",anchor="start",weight=400):
    add(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}" font-weight="{weight}">{value}</text>')

blue = "#27aeff"
muted = "#afc4da"
add('<defs><linearGradient id="area" x2="0" y2="1"><stop stop-color="#128afa" stop-opacity=".65"/><stop offset="1" stop-color="#128afa" stop-opacity=".03"/></linearGradient></defs>')
for x,y,title in [(1,1,"Evolução das contribuições"),(467,1,"Dedicação por linguagem")]:
    box(x,y,452,212)
    label(x+17,y+29,title,18,weight=700)

series = list(months.items())[-12:]
targets = {"2026-07": 10, "2026-08": 11, "2026-09": 12}
peak = max(16, ((max(months.values())+3)//4)*4)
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

target_points = []
for (month, _), (x, _) in zip(series, points):
    if month in targets:
        goal = targets[month]
        target_points.append((x, 172 - 120 * goal / peak, goal))
if target_points:
    green = "#42e3aa"
    path = " ".join(f"{x},{y:.1f}" for x,y,_ in target_points)
    add(f'<polyline points="{path}" stroke="{green}" stroke-width="2" stroke-dasharray="4 3" fill="none"/>')
    for x,y,goal in target_points:
        add(f'<circle cx="{x}" cy="{y}" r="3" fill="{green}"/>')
        label(x,y-8,goal,13,green,"middle",700)
add("</g>")
if target_points:
    add('<path d="M302 25h18" stroke="#27aeff" stroke-width="2"/>')
    label(325,30,"Real",13)
    add('<path d="M364 25h18" stroke="#42e3aa" stroke-width="2" stroke-dasharray="4 3"/>')
    label(387,30,"Meta",13)
offset = 0
languages = [
    ("SQL", 40, "#238fff"),
    ("Python", 30, "#ffce4b"),
    ("DAX", 10, "#ff794e"),
    ("JavaScript", 10, "#9776fa"),
    ("M (Power Query)", 7, "#2ad7ac"),
    ("R", 3, "#f478a8"),
]
assert sum(percent for _,percent,_ in languages) == 100
for i,(name,percent,color) in enumerate(languages):
    ratio = percent / 100
    length = 2*pi*63
    start = .02 + .32 * offset / length
    finish = start + .32 * ratio
    add(f'<circle cx="563" cy="122" r="63" fill="none" stroke="{color}" stroke-width="17" stroke-dasharray="{ratio*length} {length}" stroke-dashoffset="{-offset}" transform="rotate(-90 563 122)">')
    empty = f"0 {length}"
    full = f"{ratio*length} {length}"
    add(f'<animate attributeName="stroke-dasharray" values="{empty};{empty};{full};{full};{empty}" keyTimes="0;{start};{finish};.94;1" dur="9s" repeatCount="indefinite"/></circle>')
    offset += ratio*length
    box(660,48+i*25,13,13,color,"none",7)
    label(682,60+i*25,name,14)
    label(901,60+i*25,f"{percent}%",14,anchor="end")
label(563,121,len(languages),26,anchor="middle",weight=700)
label(563,141,"linguagens",13,muted,"middle")

def logo(name, x, y, size):
    source = Path(f"assets/{name}.svg").read_text(encoding="utf8")
    content = source[source.index("viewBox="):]
    add(f'<svg x="{x}" y="{y}" width="{size}" height="{size}" {content}')

box(1,226,452,360)
label(18,256,"Nível de uso",18,weight=700)
tools = [
    ("Excel", 90, 194, 281),
    ("Python", 65, 326, 343),
    ("PostgreSQL", 85, 326, 456),
    ("Power Query", 75, 172, 539),
    ("Power BI", 90, 40, 456),
    ("Git", 50, 51, 343),
]

def vertex(index, fraction):
    angle = index * pi / 3
    return round(227 + 96*fraction*sin(angle), 2), round(403 - 96*fraction*cos(angle), 2)

def polygon(values):
    return " ".join(f"{x},{y}" for x,y in (vertex(i,v) for i,v in enumerate(values)))

for level in range(1,6):
    ring = polygon([level / 5] * 6)
    add(f'<polygon points="{ring}" fill="none" stroke="#38516d"/>')
for i,(name,usage,x,y) in enumerate(tools):
    vx,vy = vertex(i,1)
    add(f'<path d="M227 403L{vx} {vy}" stroke="#57708d"/>')
    logo(name.lower().replace(" ","-"),x,y-17,21)
    label(x+26,y,name,13,weight=700)
    label(x+26,y+19,f"{usage}%",15,"#36f5da",weight=700)
shape = polygon([tool[1]/100 for tool in tools])
add('<g transform="translate(227 403)"><g>')
add('<animateTransform attributeName="transform" type="scale" values=".05;1;1;.05" keyTimes="0;.3;.94;1" dur="9s" repeatCount="indefinite"/>')
add('<g transform="translate(-227 -403)">')
add(f'<polygon points="{shape}" fill="#00d6b3" fill-opacity=".28" stroke="#1bead0" stroke-width="3"/>')
for i,tool in enumerate(tools):
    x,y = vertex(i,tool[1]/100)
    add(f'<circle cx="{x}" cy="{y}" r="5" fill="#36f5da"/>')
add('</g></g></g>')


box(467,226,452,360)
label(485,256,"Cursos e certificações",18,weight=700)
courses = [
    ("Análise de Dados", "Certificado Profissional do Google · Coursera"),
    ("Inteligência Artificial (IA)", "Certificado Profissional do Google · Coursera"),
    ("Gerenciamento de Projetos", "Certificado Profissional do Google · Coursera"),
    ("O curso completo de Banco de Dados e SQL, sem mistérios!", "Felipe Mafra · Udemy"),
    ("Estatística para Ciência de Dados e Machine Learning", "Jones Granatyr · Udemy"),
]
for index, (title, provider) in enumerate(courses):
    y = 289 + 64*index
    if index:
        box(485,y-26,414,1,"#233040","none",0)
    box(486,y-14,36,36,"white","none",9)
    if index < 3:
        logo("google-icon",492,y-8,24)
        box(510,y+10,17,17,"white","none",8)
        logo("coursera",513,y+13,11)
    else:
        logo("udemy",493,y-8,23)
    if index == 3:
        label(540,y-6,"O curso completo de Banco de Dados e SQL,",15,weight=700)
        label(540,y+11,"sem mistérios!",15,weight=700)
        label(540,y+29,provider,13,muted)
    elif index == 4:
        label(540,y-6,"Estatística para Ciência de Dados",15,weight=700)
        label(540,y+11,"e Machine Learning",15,weight=700)
        label(540,y+29,provider,13,muted)
    else:
        label(540,y,title,17,weight=700)
        label(540,y+20,provider,14,muted)

add("</svg>")
result = "\n".join(parts)
ElementTree.fromstring(result)
Path("assets/analytics-mensal.svg").write_text(result,encoding="utf8")
