from PIL import Image, ImageDraw, ImageFont
shots=[(96,'THE EQUATOR'),(288,'DISH LOCK'),(468,'PRIMARY IGNITION'),(564,'BEAM CHASE'),(720,'IMPACT'),(864,'CRUST SWELL'),(984,'CORE RUPTURE'),(1248,'AFTERMATH')]
im=Image.new('RGB',(4000,3900),'#090d10')
d=ImageDraw.Draw(im)
def label(x,y,word,size,colour='#f2f3ef',face='SansMono'):
    font=ImageFont.truetype('DejaVu'+face+'.ttf',size)
    d.text((x,y),word,font=font,fill=colour,anchor='lt')
label(60,55,'PRIMARY IGNITION',82,face='Sans-Bold')
label(1090,96,'R A Y M A R C H E D   C I N E M A',29,'#85e5c7')
label(3160,93,'DIRECTOR’S CONTACT SHEET    /    V2',36)
d.line((60,186,3940,186),fill='#4c555c',width=2)
for i,(f,name) in enumerate(shots):
    x=60+1960*(i%2)
    y=223+907*(i//2)
    label(x,y,f'{i+1:02}',31,'#85e5c7')
    label(x+90,y,name,31,face='Sans-Bold')
    label(x+1388,y,f'F {f:04}    /    00:00:{f//24:02}:{f%24:02}',31,'#bec8cc')
    shot=Image.open(f'.cache/sheet{f}.png')
    assert shot.size==(1920,804)
    im.paste(shot,(x,y+56))
im.save('previews_v2/directors_contact_sheet.png',compress_level=5)
