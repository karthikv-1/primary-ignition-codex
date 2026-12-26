import {T,screen} from './continuity.js'
import {ramp} from './timeline.js'
export function scope(scene){
 const canvas=document.createElement('canvas');canvas.width=1920;canvas.height=804
 const g=canvas.getContext('2d'),map=new T.CanvasTexture(canvas)
 screen(scene,`uniform sampler2D crt;
 void main(){vec2 q=uv0-.5;vec3 c=texture2D(crt,.5+q*(1.+.054*dot(q,q))).rgb;
 gl_FragColor=vec4(c*(1.7+.26*cos(uv0.y*res.y*2.84)) +vec3(.001,.014,.012),1.);}`,{crt:{value:map}})
 return ({s})=>{
  const mint='#42fdae',amber='#ff7628',dim='#11624e'
  g.fillStyle='#000';g.fillRect(0,0,1920,804)
  g.save();g.translate(960,402);g.lineWidth=2.6
  function line(x,y,X,Y,col){g.beginPath();g.strokeStyle=col;g.moveTo(x,y);g.lineTo(X,Y);g.stroke()}
  function ellipse(x,y,w,h,col){g.beginPath();g.strokeStyle=col;g.ellipse(x,y,w,h,0,0,Math.PI*2);g.stroke()}
  function label(x,y,str,col,size=25){g.font=size+'px monospace';g.fillStyle=col;g.fillText(str,x,y)}
  for(let i=-18;i<=18;i++)line(i*45,-315,i*45,315,'#052119')
  for(let i=-7;i<=7;i++)line(-810,i*45,810,i*45,'#052119')
  const k=1-ramp(.25,3.22,s),x=295*k*Math.cos(2*s),y=-141*k*Math.sin(3*s)
  const R=155+10*s
  g.save();g.rotate(-.28)
  for(let i=-6;i<=6;i++){
    let d=R*Math.sin(i*.219);ellipse(0,d,Math.sqrt(R*R-d*d),.085*(R-Math.abs(d)),dim)
  }
  for(let i=0;i<9;i++)ellipse(0,0,R*Math.abs(Math.cos((i+s*.41)*Math.PI/9)),R,'#148161')
  ellipse(0,0,R,R,mint);g.restore()
  for(let i=0;i<120;i++){
   g.save();g.rotate(i*Math.PI/60);line(0,303,0,i%5?312:330,i%5?dim:mint);g.restore()
  }
  for(let i=0;i<4;i++){
    g.save();g.translate(x,y);g.rotate(i*Math.PI*.5)
    line(0,35,0,288,amber);line(-14,45,14,45,amber)
    let r=216+k*82
    line(r,-32,r,32,amber);line(r-14,0,r+14,0,amber)
    g.restore()
  }
  ellipse(x,y,249+k*56,249+k*56,amber);ellipse(x,y,22,22,amber)
  for(let sign of [-1,1]){
   let X=sign*460
   for(let j=-9;j<=9;j++)line(X,22*j,X+sign*(j%3?24:50),22*j,mint)
  }
  label(-804,-240,'AXIAL  /  08',amber);label(-804,-194,'RANGE',dim)
  label(-804,-135,String(Math.floor(168320-170*s)),mint,42)
  label(548,-240,'VECTOR  04',mint)
  label(548,-186,k>.01?'ACQUIRE':'LOCKED',amber,42)
  for(let i=0;i<8;i++){
   line(552,34+i*22,757,34+i*22,dim);g.lineWidth=8;line(552,34+i*22,552+200*ramp(0,3.7,s-i*.07),34+i*22,amber);g.lineWidth=2
  }
  for(let j=0;j<98;j++)line(-800+2*j,165,-800+2*j,165-56*Math.sin(j*.19+s*7)*Math.cos(j*.053),mint)
  label(-800,249,'PHASE   '+(s*21.5).toFixed(2),mint)
  g.restore();map.needsUpdate=true
 }
}
