import os, zlib, struct, math

W=H=1024
buf=bytearray(W*H*3)

def setp(x,y,c):
    if 0<=x<W and 0<=y<H:
        i=(y*W+x)*3; buf[i],buf[i+1],buf[i+2]=c
def blendp(x,y,c,a):
    if 0<=x<W and 0<=y<H:
        i=(y*W+x)*3
        buf[i]=int(buf[i]*(1-a)+c[0]*a); buf[i+1]=int(buf[i+1]*(1-a)+c[1]*a); buf[i+2]=int(buf[i+2]*(1-a)+c[2]*a)
def rect(x0,y0,x1,y1,c):
    for y in range(int(y0),int(y1)):
        for x in range(int(x0),int(x1)): setp(x,y,c)
def ellipse(cx,cy,rx,ry,c,blend=None):
    for y in range(int(cy-ry),int(cy+ry+1)):
        for x in range(int(cx-rx),int(cx+rx+1)):
            if ((x-cx)/rx)**2+((y-cy)/ry)**2<=1:
                if blend is not None: blendp(x,y,c,blend)
                else: setp(x,y,c)
def circle(cx,cy,r,c): ellipse(cx,cy,r,r,c)
def tri(p1,p2,p3,c,blend=None):
    minx=int(min(p1[0],p2[0],p3[0])); maxx=int(max(p1[0],p2[0],p3[0]))
    miny=int(min(p1[1],p2[1],p3[1])); maxy=int(max(p1[1],p2[1],p3[1]))
    def s(a,b,p): return (b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])
    for y in range(miny,maxy+1):
        for x in range(minx,maxx+1):
            p=(x,y); d1=s(p1,p2,p); d2=s(p2,p3,p); d3=s(p3,p1,p)
            if (d1>=0 and d2>=0 and d3>=0) or (d1<=0 and d2<=0 and d3<=0):
                if blend is not None: blendp(x,y,c,blend)
                else: setp(x,y,c)
def poly(pts,c,blend=None):
    for i in range(1,len(pts)-1): tri(pts[0],pts[i],pts[i+1],c,blend)
def line(x0,y0,x1,y1,c,w=6):
    steps=int(max(abs(x1-x0),abs(y1-y0))*2)+1
    r=w/2
    for i in range(steps+1):
        t=i/steps; x=x0+(x1-x0)*t; y=y0+(y1-y0)*t
        ellipse(x,y,r,r,c)
def polyline(pts,c,w=7,close=False):
    n=len(pts)
    for i in range(n-1): line(pts[i][0],pts[i][1],pts[i+1][0],pts[i+1][1],c,w)
    if close and n>2: line(pts[-1][0],pts[-1][1],pts[0][0],pts[0][1],c,w)
def e_out(cx,cy,rx,ry,fill,ow=8):
    ellipse(cx,cy,rx+ow,ry+ow,(0,0,0)); ellipse(cx,cy,rx,ry,fill)
def eye(cx,cy,rx,ry,dx,dy):
    e_out(cx,cy,rx,ry,(255,255,255),5)
    circle(cx+dx,cy+dy,min(rx,ry)*0.48,(0,0,0))
    circle(cx+dx-4,cy+dy-5,4,(255,255,255))

BLACK=(0,0,0); WHITE=(255,255,255)

# background fridge navy
rect(0,0,W,H,(16,42,78))
# subtle vertical panels
for x in range(0,W,256): rect(x,0,x+6,H,(22,55,95))
# light cone from bulb (before chars)
poly([(512,95),(235,610),(790,610)],(255,214,90),blend=0.28)
poly([(512,95),(320,610),(705,610)],(255,230,140),blend=0.22)
# shelves bright glass lines
rect(20,332,1004,346,(170,220,255)); rect(20,332,1004,338,WHITE)
rect(20,938,1004,952,(170,220,255)); rect(20,938,1004,944,WHITE)

# ---- CLOCK top right 3:00 ----
e_out(828,185,108,108,WHITE,10)
for ang in range(0,360,30):
    a=math.radians(ang); x1=828+88*math.sin(a); y1=185-88*math.cos(a); x2=828+98*math.sin(a); y2=185-98*math.cos(a)
    line(x1,y1,x2,y2,BLACK,5)
line(828,185,828,105,BLACK,10)   # minute up = :00
line(828,185,895,185,BLACK,13)   # hour to 3
circle(828,185,12,BLACK)

# ---- CAKE top left, slice missing ----
# plate with slice first (right of cake)
e_out(415,302,95,26,WHITE,7)
# slice on plate: layered triangle
poly([(380,295),(455,295),(420,235)],(90,45,20))
polyline([(380,295),(455,295),(420,235)],BLACK,7,True)
poly([(392,278),(443,278),(432,258),(403,258)],(255,220,170))
line(400,268,438,268,(255,150,170),6)
circle(470,300,7,(90,45,20)); circle(485,308,5,(90,45,20)); circle(360,308,5,(90,45,20))
# cake body
rect(45,195,345,325,(90,45,20))
e_out(195,195,150,42,(120,65,30),8)
# frosting drips
for cx in [70,120,175,225]: ellipse(cx,210,24,20,(255,150,170))
# missing wedge cut on right side showing layers
rect(262,150,352,325,(16,42,78))
rect(238,200,264,320,(255,225,180))
rect(238,235,264,252,(255,150,170)); rect(238,278,264,295,(255,150,170)); rect(238,255,264,275,(200,120,70))
polyline([(238,200),(264,200),(264,320),(238,320)],BLACK,7,True)
# outline cake body
polyline([(45,195),(45,325),(264,325)],BLACK,8)
# guilty eyes looking sideways (to the right, toward slice)
eye(120,270,26,30,12,0); eye(185,270,26,30,12,0)
line(105,232,135,240,BLACK,6); line(200,240,170,232,BLACK,6)
ellipse(152,308,18,8,(60,25,10))
# sweat drop
ellipse(300,150,12,20,(110,200,255)); tri((300,118),(288,148),(312,148),(110,200,255))
polyline([(300,118),(288,148),(312,148)],BLACK,4,True)

# ---- TABLE ----
# pedestal
poly([(460,700),(564,700),(590,900),(434,900)],(200,215,230))
polyline([(460,700),(564,700),(590,900),(434,900)],BLACK,8,True)
e_out(512,905,150,28,(200,215,230),8)
# table top
e_out(512,655,280,68,WHITE,10)
ellipse(512,650,250,52,(245,250,255))

# ---- PICKLE JAR left of table ----
rect(75,500,255,760,(70,180,80))
polyline([(75,500),(255,500),(255,760),(75,760)],BLACK,10,True)
rect(65,460,265,505,(230,60,60)); polyline([(65,460),(265,460),(265,505),(65,505)],BLACK,8,True)
# pickles inside
e_out(120,700,28,45,(40,130,50),5); e_out(210,700,28,45,(40,130,50),5)
eye(125,575,28,34,12,-8); eye(200,575,28,34,12,-8)
ellipse(165,640,22,12,(20,80,30))
# arm resting
line(255,640,300,610,BLACK,14)

# ---- CHEESE wedge right of table ----
poly([(680,588),(950,588),(815,368)],(255,205,40))
polyline([(680,588),(950,588),(815,368)],BLACK,10,True)
circle(765,548,18,(220,160,20)); circle(885,543,15,(220,160,20)); circle(820,473,13,(220,160,20))
eye(780,508,25,31,-12,-8); eye(855,508,25,31,-12,-8)
ellipse(817,561,18,9,(160,110,10))
line(695,563,668,535,BLACK,14)

# ---- LEADER spaghetti bowl ON table ----
# feet on table
ellipse(465,640,26,12,BLACK); ellipse(560,640,26,12,BLACK)
line(480,600,465,632,BLACK,12); line(545,600,560,632,BLACK,12)
# arm pointing up (right arm)
line(610,545,690,425,BLACK,18); circle(692,415,20,(255,220,170)); line(692,415,692,372,BLACK,12)
# left arm on hip
line(415,540,360,590,BLACK,16)
# bowl: half ellipse red
ellipse(512,520,132,95,(220,40,40))
rect(380,420,644,525,(220,40,40))  # square top part then rim covers
ellipse(512,520,132,95,(220,40,40))
# bowl outline bottom arc approx via polyline
pts=[]
for a in range(0,181,10):
    rad=math.radians(a); pts.append((512+132*math.cos(rad),520+95*math.sin(rad)))
polyline(pts,BLACK,9)
# rim
e_out(512,425,140,42,WHITE,8)
# noodles swirl yellow
ellipse(512,408,105,34,(255,220,90)); polyline([(430,405),(470,385),(512,405),(555,385),(595,405)],(210,160,30),7)
for r,ry in [(95,24),(65,16),(35,9)]:
    pts=[]
    for a in range(0,361,10):
        rad=math.radians(a); pts.append((512+r*math.cos(rad),425+ry*math.sin(rad)))
    polyline(pts,(210,160,30),6,True)
# meatballs
e_out(452,418,20,20,(130,70,35),5); e_out(572,416,20,20,(130,70,35),5)
circle(446,412,5,(180,110,60)); circle(566,410,5,(180,110,60))
for nx in [415,445,585,615]:
    polyline([(nx,445),(nx-6,480),(nx+4,505)],(255,220,90),9)
# determined face on bowl
eye(470,545,26,30,0,-6); eye(555,545,26,30,0,-6)
line(442,508,498,522,BLACK,9); line(583,508,527,522,BLACK,9)  # angled brows
rect(485,592,540,602,BLACK)  # firm mouth

# ---- TAKEOUT box left front ----
poly([(180,760),(420,760),(395,960),(205,960)],WHITE)
polyline([(180,760),(420,760),(395,960),(205,960)],BLACK,10,True)
poly([(180,760),(300,700),(420,760)],(240,240,240)); polyline([(180,760),(300,700),(420,760)],BLACK,8,True)
# red stripe / pagoda mark simple
rect(230,885,370,910,(220,40,40))
eye(255,815,28,34,10,-12); eye(340,815,28,34,10,-12)
ellipse(298,860,18,10,BLACK)

# ---- MILK guard right front ----
# flashlight cone to right edge (blend, before milk body overlap edge)
poly([(995,817),(1024,730),(1024,910)],(255,240,160),blend=0.8); ellipse(1022,820,12,55,(255,245,190))
# body
rect(745,705,925,965,WHITE); polyline([(745,705),(925,705),(925,965),(745,965)],BLACK,10,True)
# carton top blue cap
poly([(745,705),(835,640),(925,705)],(50,110,220)); polyline([(745,705),(835,640),(925,705)],BLACK,9,True)
rect(808,622,862,652,(50,110,220)); polyline([(808,622),(862,622),(862,652),(808,652)],BLACK,7,True)
# blue band label
rect(745,900,925,940,(50,110,220))
# eyes looking right (toward door)
eye(795,775,27,33,13,0); eye(872,775,27,33,13,0)
# mouth + shush finger big
ellipse(835,852,34,16,(210,70,70))
e_out(836,860,15,30,(255,220,170),6)
e_out(836,895,28,20,(255,220,170),6)
# flashlight arm right
line(925,835,960,815,BLACK,16)
rect(945,780,1000,855,(60,60,60)); polyline([(945,780),(1000,780),(1000,855),(945,855)],BLACK,6,True)
ellipse(1002,817,14,40,(255,240,160))
# left arm
line(745,860,705,905,BLACK,14)

# ---- bulb on top ----
e_out(512,72,34,34,(255,235,150),7)
rect(498,30,526,48,(120,120,120)); polyline([(498,30),(526,30),(526,48),(498,48)],BLACK,5,True)
for a in [-50,-25,0,25,50]:
    rad=math.radians(a); line(512+45*math.sin(rad),72-10,512+65*math.sin(rad),72-10-25*math.cos(rad),(255,230,140),5)

# write PNG
out=os.environ.get("OUTPUT_PATH","/output/entry.png")
os.makedirs(os.path.dirname(out) or ".",exist_ok=True)
raw=b"".join(b"\x00"+bytes(buf[y*W*3:(y+1)*W*3]) for y in range(H))
def chunk(t,d):
    c=struct.pack(">I",len(d))+t+d; c+=struct.pack(">I",zlib.crc32(t+d)&0xffffffff); return c
png=b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",W,H,8,2,0,0,0))+chunk(b"IDAT",zlib.compress(raw,9))+chunk(b"IEND",b"")
open(out,"wb").write(png)
print(out,len(png))
