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
for x,y,title in [(1,1,"Evolução das contribuições"),(467,1,"Linguagens por volume de código")]:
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

# Radar ilustrativo com os ícones locais usados no perfil.
box(1,226,452,360)
label(18,256,"Radar de ferramentas",18,weight=700)
tools = [
    ("Excel", 0, .86, 198, 280),
    ("Jupyter", 7, .65, 335, 341),
    ("Git", 10, .83, 335, 465),
    ("Power BI", 1, .78, 182, 527),
    ("PostgreSQL", 3, .62, 13, 465),
    ("Docker", 11, .47, 41, 341),
]
icons = [line for line in Path("assets/logos.svg").read_text(encoding="utf8").splitlines()
         if line.startswith("<svg x=")]

def vertex(index, fraction):
    angle = index * pi / 3
    return round(227 + 108*fraction*sin(angle), 2), round(403 - 108*fraction*cos(angle), 2)

def polygon(values):
    return " ".join(f"{x},{y}" for x,y in (vertex(i,v) for i,v in enumerate(values)))

for level in range(1,6):
    ring = polygon([level / 5] * 6)
    add(f'<polygon points="{ring}" fill="none" stroke="#38516d"/>')
for i,(name,icon,score,x,y) in enumerate(tools):
    vx,vy = vertex(i,1)
    add(f'<path d="M227 403L{vx} {vy}" stroke="#57708d"/>')
    add(f'<svg x="{x}" y="{y-18}" width="23" height="23" viewBox="'+icons[icon].split('viewBox="',1)[1])
    label(x+28,y,name,14,weight=700)
shape = polygon([tool[2] for tool in tools])
add('<g transform="translate(227 403)"><g>')
add('<animateTransform attributeName="transform" type="scale" values=".05;1;1;.05" keyTimes="0;.3;.94;1" dur="9s" repeatCount="indefinite"/>')
add('<g transform="translate(-227 -403)">')
add(f'<polygon points="{shape}" fill="#00d6b3" fill-opacity=".28" stroke="#1bead0" stroke-width="3"/>')
for i,tool in enumerate(tools):
    x,y = vertex(i,tool[2])
    add(f'<circle cx="{x}" cy="{y}" r="5" fill="#36f5da"/>')
add('</g></g></g>')
label(227,565,"Valores ilustrativos",14,muted,"middle")

def logo(name, x, y, size):
    source = Path(f"assets/{name}.svg").read_text(encoding="utf8")
    content = source[source.index("viewBox="):]
    add(f'<svg x="{x}" y="{y}" width="{size}" height="{size}" {content}')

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
Path("assets/analytics-cursos.svg").write_text(result,encoding="utf8")

