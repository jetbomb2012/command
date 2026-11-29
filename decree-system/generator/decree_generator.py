#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Castle Decree Generator: deterministic draft-only PNG/Markdown renderer."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import argparse, hashlib, json, re

W, H = 1240, 1950
PAPER_TOP=(255,243,213); PAPER_BOTTOM=(246,222,170)
INK=(76,49,27); GOLD=(166,111,35); DARK=(112,65,20)
RED=(139,12,17); CREAM=(255,239,204)

def font_file(explicit=None, bold=False):
    candidates=[explicit] if explicit else []
    candidates += (["/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
                    "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc"] if bold else
                   ["/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc",
                    "/usr/share/fonts/truetype/noto/NotoSerifCJK-Regular.ttc"])
    candidates += ["/System/Library/Fonts/PingFang.ttc","C:/Windows/Fonts/msjh.ttc"]
    for item in candidates:
        if item and Path(item).is_file(): return item
    raise RuntimeError("找不到繁體中文字型；請安裝 Noto CJK 或使用 --font 指定字型。")

def F(size,bold=False,explicit=None):
    return ImageFont.truetype(font_file(explicit,bold),size)

def center(draw,text,y,font,fill,x1=0,x2=W):
    b=draw.textbbox((0,0),text,font=font)
    draw.text((x1+(x2-x1-(b[2]-b[0]))//2,y),text,font=font,fill=fill)

def cn(n):
    digits="零一二三四五六七八九"
    if n<10:return digits[n]
    if n<20:return "十"+(digits[n%10] if n%10 else "")
    if n<100:return digits[n//10]+"十"+(digits[n%10] if n%10 else "")
    return str(n)

def wrap(draw,text,font,width):
    lines=[]; line=""
    for ch in text:
        if ch=="\n": lines.append(line); line=""; continue
        if line and draw.textbbox((0,0),line+ch,font=font)[2]>width:
            lines.append(line); line=ch
        else: line+=ch
    if line: lines.append(line)
    return lines

def draw_master(draw,explicit):
    # Reconstructed from the supplied 16th decree reference screenshot.
    draw.rectangle((22,22,W-22,H-22),outline=DARK,width=8)
    draw.rectangle((36,36,W-36,H-36),outline=(190,133,48),width=4)
    draw.rectangle((49,49,W-49,H-49),outline=DARK,width=2)
    for x,y in [(91,100),(W-91,100),(91,H-100),(W-91,H-100)]:
        draw.arc((x-42,y-30,x+42,y+30),185,355,fill=GOLD,width=7)
        draw.arc((x-27,y-20,x+27,y+20),185,355,fill=GOLD,width=4)
    draw.rounded_rectangle((210,72,1030,214),35,fill=RED,outline=(218,169,72),width=12)
    draw.rounded_rectangle((226,88,1014,198),25,outline=(255,220,142),width=3)
    center(draw,"古堡詔令",105,F(74,True,explicit),(255,224,145),226,1014)
    draw.rounded_rectangle((310,238,930,320),18,fill=CREAM,outline=(126,49,26),width=5)
    draw.rounded_rectangle((78,1370,1162,1464),18,fill=CREAM,outline=GOLD,width=5)
    draw.rounded_rectangle((220,1490,550,1690),8,fill=(13,13,13),outline=(197,151,54),width=10)
    draw.rectangle((235,1505,535,1675),outline=(220,190,117),width=3)
    cx,cy=385,1590
    draw.polygon([(cx,cy-72),(cx+68,cy-40),(cx+68,cy+35),(cx,cy+72),(cx-68,cy+35),(cx-68,cy-40)],outline=(220,220,220),fill=(22,22,22))
    for px,py in [(cx,cy-43),(cx+43,cy),(cx,cy+43),(cx-43,cy)]:
        draw.ellipse((px-19,py-19,px+19,py+19),outline=(230,230,230),width=5)
    draw.polygon([(cx,cy-24),(cx+23,cy),(cx,cy+24),(cx-23,cy)],fill=(222,174,61))
    draw.rounded_rectangle((660,1490,1020,1690),38,fill=(173,20,23),outline=(217,161,57),width=10)
    draw.rounded_rectangle((680,1508,1000,1672),26,outline=(255,226,164),width=4)
    center(draw,"古堡永生",1527,F(48,True,explicit),(255,244,210),680,1000)
    center(draw,"不朽受命",1580,F(48,True,explicit),(255,244,210),680,1000)
    center(draw,"古堡命令中心",1640,F(22,False,explicit),(244,210,155),680,1000)
    draw.rounded_rectangle((210,H-58,1030,H-18),20,fill=(119,20,18),outline=(213,164,69),width=4)

def markdown(data):
    lines=["# 古堡詔令","## 古堡詔字第"+cn(int(data["number"]))+"號","",
      "**詔令名稱：** "+data["title"],"",
      "**詔令編號：** "+data["id"],
      "**日期：** "+data["date"],"",
      "**受文者：** "+data["recipients"],"",
      "### 主文","",data.get("opening","奉天承運，古堡詔令。"),""]
    lines += data["body"]+["","### 副本","",data["copies"],"","## 欽此",""]
    return "\n".join(lines)

def render(data,outdir,font=None):
    number=int(data["number"]); ident=data["id"]
    if not re.fullmatch(r"castle-\\d{4}-\\d{8}",ident) or int(ident.rsplit("-",1)[1])!=number:
        raise ValueError("詔號 ID 格式錯誤或尾碼不一致")
    if data.get("status")!="DRAFT":
        raise ValueError("產生器只接受 DRAFT，核准及發布須走獨立流程")
    if not data.get("title") or not data.get("body") or not data.get("copies"):
        raise ValueError("詔令名稱、主文及副本均不可空白")
    outdir.mkdir(parents=True,exist_ok=True)
    im=Image.new("RGB",(W,H),PAPER_TOP); pix=im.load()
    for y in range(H):
        t=y/(H-1); c=tuple(round(PAPER_TOP[i]*(1-t)+PAPER_BOTTOM[i]*t) for i in range(3))
        for x in range(W): pix[x,y]=c
    d=ImageDraw.Draw(im); draw_master(d,font)
    center(d,"古堡詔字第"+cn(number)+"號",250,F(48,True,font),(105,39,25),310,930)
    x=92; y=355
    d.text((x,y),data.get("opening","奉天承運，古堡詔令。"),font=F(34,True,font),fill=INK); y+=62
    d.text((x,y),"受文者："+data["recipients"],font=F(29,False,font),fill=INK); y+=58
    d.text((x,y),"主　文：",font=F(34,True,font),fill=INK); y+=54
    bf=F(27,False,font); lh=42; lines=[]
    for para in data["body"]: lines += wrap(d,para,bf,1050)+[""]
    if lines and lines[-1]=="": lines.pop()
    if len(lines)*lh>1370-y:
        bf=F(24,False,font); lh=37; lines=[]
        for para in data["body"]: lines += wrap(d,para,bf,1050)+[""]
        if lines and lines[-1]=="": lines.pop()
    if len(lines)*lh>1370-y: raise ValueError("主文超出單頁容量，請精簡或分成多道詔令")
    for line in lines:
        if line:d.text((x+8,y),line,font=bf,fill=INK)
        y+=lh
    copy="副本："+data["copies"]; sz=25
    while d.textbbox((0,0),copy,font=F(sz,True,font))[2]>1030 and sz>18: sz-=1
    d.text((100,1395),copy,font=F(sz,True,font),fill=INK)
    center(d,"欽此",1695,F(72,True,font),(145,22,22),300,940)
    center(d,"古堡詔令公佈欄｜公開詔書",1785,F(22,False,font),INK,250,990)
    center(d,"永生不朽・替天行道・匡復大德・代天巡狩",H-55,F(24,True,font),(255,228,166),210,1030)
    stem=f"decree-{number:04d}"
    png=outdir/(stem+".png"); md=outdir/(stem+".md"); sums=outdir/(stem+".sha256")
    im.save(png,optimize=True); md.write_text(markdown(data),encoding="utf-8")
    psha=hashlib.sha256(png.read_bytes()).hexdigest()
    msha=hashlib.sha256(md.read_bytes()).hexdigest()
    sums.write_text(f"{psha}  {png.name}\n{msha}  {md.name}\n",encoding="utf-8")
    return png,md,sums,psha

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("json_file"); ap.add_argument("--out",default="output"); ap.add_argument("--font")
    a=ap.parse_args(); data=json.loads(Path(a.json_file).read_text(encoding="utf-8"))
    result=render(data,Path(a.out),a.font)
    print("DRAFT only; no approval or publication performed.")
    print("PNG:",result[0]); print("Markdown:",result[1]); print("SHA256:",result[2]); print("PNG digest:",result[3])

if __name__=="__main__":
    main()
