from PIL import Image, ImageDraw, ImageFont
import sys,json
data=json.loads(sys.argv[1])
W,H=2880,1940
img=Image.new('RGB',(W,H),'#080d13')
d=ImageDraw.Draw(img)
def label(x,y,text,size,fill='#b5cbca',font='DejaVuSansMono'):
    f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/'+font+'.ttf',size)
    d.text((x,y),text,fill,font=f)
label(46,38,'PRIMARY   IGNITION',54,'#eff5ee','DejaVuSans-Bold')
label(2200,61,'DIRECTOR’S BOARD    /    24 FPS    +    2.39',23,'#72dabb')
for i,s in enumerate(data):
    x,y=46+i%3*935,153+i//3*444
    img.paste(Image.open('.cache/'+s['id']+'.png').resize((918,384),Image.Resampling.LANCZOS),(x,y))
    label(x,y+395,s['id'].upper(),23,'#70e5bc')
    label(x+69,y+395,s['title'].upper(),22,'#d6dfe1')
    m,r=divmod(s['hero'],1440)
    label(x+790,y+396,'%02d:%02d:%02d'%(m,r//24,r%24),21)
img.save('previews/directors_contact_sheet.png')
