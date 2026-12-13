"""Original diagrams for the English academic report, exportable at print resolution."""
from pathlib import Path
from os import environ
from math import atan2, cos, sin, pi
from PIL import Image, ImageDraw, ImageFont

FONT = Path(environ.get('WINDIR', 'C:/Windows')) / 'Fonts'
INK, BLUE, TEAL, LINE = '#192f43', '#22527b', '#187068', '#647c8e'
def font(size, bold=False):
    return ImageFont.truetype(str(FONT / ('arialbd.ttf' if bold else 'arial.ttf')), size)

def canvas(height):
    im = Image.new('RGB', (1560, height), 'white')
    return im, ImageDraw.Draw(im)

def box(d, rect, title, detail, color=BLUE):
    x,y,r,b = rect
    d.rounded_rectangle(rect, radius=14, fill='#f2f6fa' if color==BLUE else '#edf6f3', outline=color, width=3)
    d.text((x+20,y+15), title, font=font(29,True), fill=color)
    d.multiline_text((x+20,y+63), detail, font=font(25), fill=INK, spacing=9)

def arrow(d, p, q):
    d.line([p,q], fill=LINE,width=5)
    angle=atan2(q[1]-p[1],q[0]-p[0])
    d.polygon([q]+[(q[0]-18*cos(angle+t),q[1]-18*sin(angle+t)) for t in (-pi/6,pi/6)], fill=LINE)

def three(out, name, stages):
    im,d=canvas(199)
    for n,(title,description) in enumerate(stages):
        x=10+n*526
        box(d,(x,12,x+480,186),title,description,TEAL if n==2 else BLUE)
        if n<2: arrow(d,(x+482,98),(x+522,98))
    im.save(out/(name+'.png'))

def make(out):
    out.mkdir(parents=True,exist_ok=True)
    three(out,'semantic',[
        ('1   Text per game','Tags + genres → tokens\nPad or truncate with a mask'),
        ('2   Frozen encoder','Token vectors → masked mean\nNormalize to 384 coordinates'),
        ('3   Score a candidate','Pool the supplied game vectors\nCompare directions by cosine')])
    three(out,'apriori',[
        ('1   Count baskets','A 2   B 3   C 1   D 3   E 2\nCount ≥ 2 removes C'),
        ('2   Keep frequent pairs','AB occurs twice; DE twice\nNo eligible three-game set'),
        ('3   Rank with support A','A → B gives B the first place\nPopularity fills with D, then E')])
    im,d=canvas(325)
    d.text((10,9),'Reserved support pool',font=font(31,True), fill=BLUE)
    d.text((1030,9),'Fixed query',font=font(31,True),fill=TEAL)
    for n in range(5):
        x=12+n*177
        d.rounded_rectangle((x,63,x+155,133),radius=10,fill='#e6f0f9',outline=BLUE,width=2)
        d.text((x+23,79),'Game '+str(n+1),font=font(26,True),fill=BLUE)
    d.rounded_rectangle((1025,63,1530,134),radius=10,fill='#e5f2ec',outline=TEAL,width=2)
    d.text((1047,78),'Other in-catalog positives',font=font(28,True),fill=TEAL)
    for y,n in [(163,1),(213,3),(263,5)]:
        d.line((16,y,16+(n-1)*177+151,y),width=5,fill=BLUE)
        d.text((21+(n-1)*177+154,y-16),str(n)+' supplied',font=font(24),fill=INK)
    d.text((1030,173),'Identical games at all three levels.\nUsed only in the metric calculation.',font=font(25),fill=INK,spacing=10)
    im.save(out/'protocol.png')
    im,d=canvas(440)
    d.text((14,0),'OFFLINE RESEARCH',font=font(28,True),fill=BLUE)
    d.text((14,235),'LOCAL APPLICATION',font=font(28,True),fill=TEAL)
    for i,(title,sub) in enumerate([('1   Raw snapshots','Reviews + game metadata'),('2   F1 / F2','Clean relations → train/test contexts'),('3   F3 / F4','Fit, validate, freeze → stage bundle')]):
        x=[12,483,1013][i]; right=[430,960,1545][i]
        box(d,(x,49,right,172),title,sub)
        if i<2: arrow(d,(right+2,108),([483,1013][i]-4,108))
    for i,(title,sub) in enumerate([('4   React interface','Save preferences; request a list'),('5   FastAPI','Select bundle, score, return list'),('6   PostgreSQL','Live users, catalog and registry')]):
        x=[12,523,1031][i];right=[472,982,1545][i]
        box(d,(x,286,right,425),title,sub,TEAL)
        if i<2: arrow(d,(right+2,354),([523,1031][i]-4,354))
    d.line([(1190,174),(1190,207),(775,207)],fill=LINE,width=4)
    arrow(d,(775,207),(775,282))
    d.text((1198,190),'load at startup',font=font(23),fill=INK)
    im.save(out/'arch.png')
    im,d=canvas(425)
    rows=[('users','user_preferences · hidden_games · wishlist','games'),
          ('users','interaction_events','games'),
          ('users','user_tag_preferences','tags'),
          ('games','game_tags','tags'),
          ('users','sessions',''),
          ('model_versions','experiment_runs','')]
    d.text((10,6),'Referenced entity',font=font(27,True),fill=BLUE)
    d.text((410,6),'Referencing table (foreign keys)',font=font(27,True),fill=TEAL)
    d.text((1260,6),'Referenced entity',font=font(27,True),fill=BLUE)
    for i,(left,middle,right) in enumerate(rows):
        y=56+i*60
        d.rounded_rectangle((8,y,324,y+48),radius=6,fill='#e9f1f7');d.text((20,y+6),left,font=font(26),fill=BLUE)
        d.rounded_rectangle((409,y,1186,y+48),radius=6,fill='#e9f4ee');d.text((422,y+6),middle,font=font(26),fill=TEAL)
        arrow(d,(406,y+23),(328,y+23))
        if right:
            arrow(d,(1189,y+23),(1254,y+23))
            d.rounded_rectangle((1258,y,1546,y+48),radius=6,fill='#e9f1f7');d.text((1270,y+6),right,font=font(26),fill=BLUE)
    im.save(out/'schema.png')
    im,d=canvas(375)
    for idx,(title,center) in enumerate([('Before averaging',1),('After averaging',0.5)]):
        x=idx*780+95; y=275
        d.text((x-82,5),title,font=font(29,True),fill=INK)
        d.line((x,y,x+480,y),fill=LINE,width=3);d.line((x,y,x,y-191),fill=LINE,width=3)
        for xx,yy,label in [(0,0,'B, D'),(1,0,'A, E'),(0,1,'C')]:
            px=x+int(430*xx);py=y-int(156*yy)
            d.ellipse((px-9,py-9,px+9,py+9),fill=BLUE)
            d.text((px+14,py+7),label,font=font(24,True),fill=BLUE)
        for xx,yy in [(center,0),(0,1)]:
            px=x+int(430*xx);py=y-int(156*yy)
            d.ellipse((px-16,py-16,px+16,py+16),outline=TEAL,width=4)
        d.text((x+75,82),'Puzzle ↑',font=font(23),fill=INK)
        d.text((x+290,y+49),'Free to Play →',font=font(23),fill=INK)
        d.text((x-42,y+49),'SSE = '+('2' if idx==0 else '1'),font=font(25,True),fill=TEAL)
    im.save(out/'kmeans.png')
