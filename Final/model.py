import fitz,glob
from pathlib import Path
if not Path('data/original_model.pdf').exists():
 src=fitz.open(glob.glob('../01*pdf')[0]);d=fitz.open();p=d.new_page(width=458,height=546)
 p.show_pdf_page(p.rect,src,8,clip=fitz.Rect(68,109,526,655));d.save('data/original_model.pdf',garbage=4,deflate=True)
d=fitz.open();p=d.new_page(width=464,height=707)
src=fitz.open('data/original_model.pdf')
p.show_pdf_page(fitz.Rect(3,0,461,546),src,0)
def rgb(h):return tuple(int(h[i:i+2],16)/255 for i in [0,2,4])
def box(x,y,w,h,fill,edge=None):
 p.draw_rect(fitz.Rect(x,y,x+w,y+h),fill=rgb(fill),color=rgb(edge) if edge else None,width=.45)
def txt(x,y,s,size=8,bold=False,col='18354A'):
 font='hebo' if bold else 'helv'
 p.insert_text((x-fitz.get_text_length(s,fontname=font,fontsize=size)/2,y),s,fontsize=size,fontname=font,color=rgb(col))
def line(x,y,X,Y,c='486578',w=.8):
 p.draw_line((x,y),(X,Y),color=rgb(c),width=w)
def arrow(x,y,X):
 line(x,y,X,y);line(X-3,y-2,X,y);line(X-3,y+2,X,y)
box(271,20,169,28,'FFF1C9')
for j,s in enumerate(['Airtime accounting','Gross reporting = overlap + exclusive time','Channel occupancy uses the interval union']):
 txt(355,27.5+j*8.75,s,7.45,j==0,'151515')
box(14,139,87,36,'F5F5F5')
for i,(s,c) in enumerate([('Burst /','D6F7E7'),('On/off','FFE1DD')]):
 x=19+i*42;box(x,141,34,29,c,'9AAEAE');txt(x+17,154,s,7.5);txt(x+17,163,'recovery' if not i else 'traffic',7.25)
txt(232,558,'(c) Distribution feeder and gateway monitoring',10,True,'101820')
box(7,565,450,136,'F5F9FB','A4B6C5')
txt(96,578,'33-bus feeder',8.7,True)
txt(311,578,'One-way measurement path',8.7,True)
pts={i:(17+9*(i-1),615) for i in range(1,19)}
for parent,start,end,y in [(2,19,22,594),(3,23,25,635),(6,26,33,651)]:
 for i in range(start,end+1):pts[i]=(pts[parent][0]+9*(i-start+1),y)
 line(*pts[parent],*pts[start])
 for i in range(start,end):line(*pts[i],*pts[i+1])
for i in range(1,18):line(*pts[i],*pts[i+1])
for i,(x,y) in pts.items():
 pv=i in (14,18,32)
 p.draw_circle((x,y),2.85 if pv else 1.6,fill=rgb('B86600' if pv else '235D81'),color=None)
 if i in [1,14,18,22,25,32,33]:txt(x,y+10 if i in [1,25,32] else y-5,str(i),7.2,True)
txt(94,677,'PV at buses 14, 18 and 32',8,True,'975300')
txt(94,690,'Bus 1 is the reference bus',7.5)
line(185,585,185,692,'C1D1D9')
for x,y,w,h,head,ss in [(194,587,118,42,'Electrical states',['PV reduction or load step','AC power-flow snapshots']),(330,587,116,42,'Telemetry sources',['32 monitored bus voltages','20 ms routine / 5 ms event']),(194,648,118,43,'Wireless uplink (a, b)',['Queue reports and grants','Packet ID and arrival time']),(330,648,116,43,'Monitoring gateway',['Newest received sample','Age, error and detection'])]:
 box(x,y,w,h,'FFFFFF','A1B9C5');txt(x+w/2,y+11,head,8.15,True)
 for j,s in enumerate(ss):txt(x+w/2,y+24+j*10,s,7.65)
arrow(312,608,330);arrow(312,670,330)
line(388,629,388,638);line(388,638,253,638);line(253,638,253,648);line(251,645,253,648);line(255,645,253,648)
d.save('Fig_1.pdf',garbage=4,deflate=True)
p.get_pixmap(dpi=300).save('Fig_1.png')
