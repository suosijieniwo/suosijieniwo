import json
import subprocess
from pathlib import Path
from html import escape

query = """{
  user(login:"suosijieniwo") {
    contributionsCollection { contributionCalendar {
      weeks { contributionDays { date contributionCount } }
    } }
  }
  repository(owner:"suosijieniwo",name:"holly-crm-chat-detail-crawler") {
    latestRelease { tagName publishedAt }
    primaryLanguage { name }
  }
}"""
data = json.loads(subprocess.check_output(["gh", "api", "graphql", "-f", "query=" + query]))["data"]
repo = data["repository"]
release = repo["latestRelease"]
weeks = data["user"]["contributionsCollection"]["contributionCalendar"]["weeks"][-12:]
days = [d for w in weeks for d in w["contributionDays"]]
counts = [d["contributionCount"] for d in days]

def label(x, y, value, size, color, weight=500):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}">{escape(str(value))}</text>'

def save(name, height, body):
    Path(f"assets/{name}.svg").write_text(f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{height}" viewBox="0 0 1200 {height}" font-family="Arial,Helvetica,sans-serif">
{body}
</svg>
""", encoding="utf8")

for theme in ("light","dark"):
    dark = theme == "dark"
    bg, ink, blue, muted = ("#191e30","#f2f5ff","#98affe","#b6bfd8") if dark else ("#f0f3fc","#121936","#2349df","#465476")
    panel = f'<rect width="1200" height="228" rx="22" fill="{bg}"/>'
    panel += label(42,53,"HOLLY CRM",28,ink,700) + label(248,53,release["tagName"],26,blue,700)
    panel += label(879,53,"RELEASE   " + release["publishedAt"][:10],23,muted)
    icons = [
        '<path d="M-16 -16H16V-9M0 -16V15M-16 -16V-9M-7 15H7"/>',
        '<ellipse rx="23" ry="9"/><ellipse rx="23" ry="9" transform="rotate(60)"/><ellipse rx="23" ry="9" transform="rotate(-60)"/>',
        '<rect x="-19" y="-15" width="38" height="30" rx="4"/><path d="M-19 -6H19M-8 4L-2 10 10 -2"/>',
        '<rect x="-17" y="-17" width="34" height="34" rx="2"/><path d="M-17 -6H17M-17 5H17M-5 -17V17"/>'
    ]
    panel += f'<path d="M42 80H1158" stroke="{muted}" opacity=".25"/>'
    for i, name in enumerate([repo["primaryLanguage"]["name"],"Electron","Playwright","ExcelJS"]):
        x = 76 + i*295
        panel += f'<g transform="translate({x} 153)"><circle r="35" fill="{blue}" opacity=".12"/><g stroke="{blue}" fill="none" stroke-width="3" stroke-linejoin="round" stroke-linecap="round">{icons[i]}</g></g>'
        panel += label(x+51,164,name,31,ink,700)
    save("project-"+theme,228,panel)

    chart = f'<rect width="1200" height="302" rx="22" fill="{bg}"/>'
    chart += label(44,60,"GITHUB   /   12 WEEKS",24,muted,700)
    chart += label(40,150,sum(counts),80,blue,700)
    chart += label(45,193,"contributions",34,ink,700)
    chart += label(45,255,days[0]["date"] + "   —   " + days[-1]["date"],23,muted)
    for w,week in enumerate(weeks):
        for d,day in enumerate(week["contributionDays"]):
            n = day["contributionCount"]
            x,y = 700+(w-d)*39,83+(w+d)*10
            h = 6+round(58*(n/max(1,max(counts)))**.65)
            top,left,right = ("#5766ff","#3242d6","#172890") if n else (("#414d6f","#333c58","#283249") if dark else ("#dae1f6","#bac7e7","#a1b1d8"))
            if n and n==max(counts):
                top,left,right = "#ccfa54","#98cb28","#659821"
            chart += f'<g transform="translate({x} {y-h})"><title>{day["date"]} · {n}</title><path fill="{left}" d="M-36 0l36 9v{h}l-36 -9Z"/><path fill="{right}" d="M36 0L0 9v{h}l36 -9Z"/><path fill="{top}" d="M-36 0L0 -9 36 0 0 9Z"/></g>\n'
    save("activity-"+theme,302,chart)
