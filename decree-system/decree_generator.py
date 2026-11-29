#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Castle Decree Generator: deterministic PNG/Markdown draft renderer."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import argparse, hashlib, json, re, sys, math

W,H=1240,1950
C={"top":(255,243,213),"bottom":(246,222,170),"gold":(166,111,35),
   "gold2":(218,174,88),"dark":(112,65,20),"red":(139,12,17),
   "ink":(76,49,27),"cream":(255,239,204),"seal":(173,20,23),"pale":(255,224,145)}

def font_file(explicit=None,bold=False):
    paths=([explicit] if explicit else [])+(
      ["/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"] if bold else
      ["/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc"])
    paths += ["/System/Library/Fonts/PingFang.ttc","C:/Windows/Fonts/msjh.ttc"]
    for p in paths:
        if p and Path(p).exists(): return p
    raise RuntimeError("請安裝 Noto CJK，或用 --font 指定繁體中文字型")

def F(n,b=False,e=None): return ImageFont.truetype(font_file(e,b),n)
def center(d,t,y,f,fill,x1=0,x2=W):
    b=d.textbbox((0,0),t,font=f); d.text((x1+(x2-x1-(b[2]-b[0]))//2,y),t,font=f,fill=fill)
def wrap(d,t,f,w):
    out=[]; line=""
    for ch in t:
        if ch=="\n": out.append(line); line=""; continue
        q=line+ch
        if line and d.textbbox((0,0),q,font=f)[2]>w: out.append(line); line=ch
        else: line=q
    if line: out.append(line)
    return out
def cn(n):
    ds="零一二三四五六七八九"
    if n<10:return ds[n]
    if n<20:return "十"+(ds[n%10] if n%10 else "")
    if n<100:return ds[n//10]+"十"+(ds[n%10] if n%10 else "")
    return str(n)

def master(d,e):
    d.rectangle((22,22,W-22,H-22),outline=C["dark"],width=8)
    d.rectangle((36,36,W-36,H-36),outline=C["gold2"],width=4)
    d.rectangle((49,49,W-49,H-49),outline=C["dark"],width=2)
    for x,y in [(91,100),(W-91,100),(91,H-100),(W-91,H-100)]:
        d.arc((x-42,y-30,x+42,y+30),185,355,fill=C["gold"],width=7)
        d.arc((x-27,y-20,x+27,y+20),185,355,fill=C["gold"],width=4)
    d.rounded_rectangle((210,72,1030,214),35,fill=C["red"],outline=C["gold2"],width=12)
    d.rounded_rectangle((226,88,1014,198),25,outline=C["pale"],width=3)
    center(d,"古堡詔令",105,F(74,True,e),C["pale"],226,1014)
    d.rounded_rectangle((310,238,930,320),18,fill=C["cream"],outline=(126,49,26),width=5)
    d.rounded_rectangle((78,1370,1162,1464),18,fill=C["cream"],outline=C["gold"],width=5)
    d.rounded_rectangle((210,H-58,1030,H-18),20,fill=(119,20,18),outline=(213,164,69),width=4)
    d.rectangle((220,1490,550,1690),fill=(13,13,13),outline=(197,151,54),width=10)
    d.rectangle((235,1505,535,1675),outline=(220,190,117),width=3)
    x,y=385,1590
    d.polygon([(x,y-72),(x+68,y-40),(x+68,y+35),(x,y+72),(x-68,y+35),(x-68,y-40)],outline=(220,220,220),fill=(22,22,22))
    for a in range(4):
        px=x+int(43*math.cos(a*math.pi/2)); py=y+int(43*math.sin(a*math.pi/2))
        d.ellipse((px-19,py-19,px+19,py+19),outline=(230,230,230),width=5)
    d.polygon([(x,y-24),(x+23,y),(x,y+24),(x-23,y)],fill=(222,174,61))
    d.rounded_rectangle((660,1490,1020,1690),38,fill=C["seal"],outline=(217,161,57),width=10)
    d.rounded_rectangle((680,1508,1000,1672),26,outline=(255,226,164),width=4)
    center(d,"古堡永生",1527,F(48,True,e),(255,244,210),680,1000)
    center(d,"不朽受命",1580,F(48,True,e),(255,244,210),680,1000)
    center(d,"古堡命令中心",1640,F(22,False,e),(244,210,155),680,1000)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("json_file"); ap.add_argument("--out",default="output"); ap.add_argument("--font")
    a=ap.parse_args(); data=json.loads(Path(a.json_file).read_text(encoding="utf-8"))
    n=int(data["number"]); did=data["id"]
    if n<1 or not re.fullmatch(r"castle-\d{4}-\d{8}",did) or int(did[-8:])!=n: raise ValueError("詔號/ID 不一致")
    if data.get("status")!="DRAFT": raise ValueError("只允許產生 DRAFT，不會發布")
    if not data.get("title") or not data.get("body"): raise ValueError("缺少詔名或主文")
    im=Image.new("RGB",(W,H),C["top"]); pix=im.load()
    for y in range(H):
        t=y/(H-1); col=tuple(round(C["top"][i]*(1-t)+C["bottom"][i]*t) for i in range(3))
        for x in range(W): pix[x,y]=col
    d=ImageDraw.Draw(im); master(d,a.font)
    center(d,"古堡詔字第"+cn(n)+"號",250,F(48,True,a.font),(105,39,25),310,930)
    x=92; y=355
    d.text((x,y),data.get("opening","奉天承運，古堡詔令。"),font=F(34,True,a.font),fill=C["ink"]); y+=62
    d.text((x,y),"受文者："+data["recipients"],font=F(29,False,a.font),fill=C["ink"]); y+=58
    d.text((x,y),"主　文：",font=F(34,True,a.font),fill=C["ink"]); y+=54
    f=F(27,False,a.font); step=42; lines=[]
    for p in data["body"]: lines+=wrap(d,p,f,1050)+[""]
    if lines and lines[-1]=="": lines.pop()
    if len(lines)*step>1420-y:
        f=F(24,False,a.font); step=37; lines=[]
        for p in data["body"]: lines+=wrap(d,p,f,1050)+[""]
        if lines and lines[-1]=="": lines.pop()
    if len(lines)*step>1420-y: raise ValueError("主文過長，請縮短或分詔")
    for line in lines:
        if line:d.text((x+8,y),line,font=f,fill=C["ink"])
        y+=step
    cp="副本："+data["copies"]; sz=25
    while d.textbbox((0,0),cp,font=F(sz,True,a.font))[2]>1030 and sz>18:sz-=1
    d.text((100,1395),cp,font=F(sz,True,a.font),fill=C["ink"])
    center(d,"欽此",1695,F(72,True,a.font),(145,22,22),300,940)
    center(d,"古堡詔令公佈欄｜公開詔書",1785,F(22,False,a.font),C["ink"],250,990)
    center(d,"永生不朽・替天行道・匡復大德・代天巡狩",H-55,F(24,True,a.font),(255,228,166),210,1030)
    out=Path(a.out); out.mkdir(parents=True,exist_ok=True); stem=f"decree-{n:04d}"
    png=out/(stem+".png"); md=out/(stem+".md"); sums=out/(stem+".sha256")
    im.save(png,optimize=True)
    text=["# 古堡詔令","## 第"+cn(n)+"號詔","", "**詔令名稱：** "+data["title"],"**詔令編號：** "+did,"**日期：** "+data["date"],"**受文者：** "+data["recipients"],"","### 主文","",data.get("opening","奉天承運，古堡詔令。"),""]+data["body"]+["","### 副本","",data["copies"],"","## 欽此",""]
    md.write_text("\n".join(text),encoding="utf-8")
    h1=hashlib.sha256(png.read_bytes()).hexdigest(); h2=hashlib.sha256(md.read_bytes()).hexdigest()
    sums.write_text(h1+"  "+png.name+"\n"+h2+"  "+md.name+"\n",encoding="utf-8")
    print("DRAFT only:",png,md,sums,"PNG SHA256:",h1)
if __name__=="__main__":
    try: main()
    except Exception as e: print("錯誤：",e,file=sys.stderr); sys.exit(2)
