// World units are station radii. The laser axis is -Z, with +Y as camera up.
const sub=(a,b)=>a.map((v,i)=>v-b[i]), norm=a=>a.map(v=>v/Math.hypot(...a));
const cross=([x,y,z],[u,v,w])=>[y*w-z*v,z*u-x*w,x*v-y*u];
const {sin,cos,exp}=Math, pulse=(t,d)=>t<0?0:exp(-t/d);
export function camera(frame){
  const t=frame/24;
  let eye,at=[0,0,0],shot,mm=100,roll=0,dx=0,dy=0,shake=0,iris=1,planetScale=1;
  if(t<7){
    shot='LIMB';
    eye=[-2.62+.136*t,.85+.071*t,1.44+.183*t];
    dx=.179+.014*t;dy=.186-.010*t;roll=-.43+.026*t;
  }else if(t<15){
    shot='CRANE';
    const u=(t-7)/8;
    eye=[2.45-.53*u,.19+1.04*u,-.89-1.35*u];
    at=[0,.015,-.93];dx=.037;dy=-.049+.04*u;roll=-.13+.15*u;
    mm=90;
  }else if(t<20){
    shot='LOCK';mm=85;
    const u=(t-15)/5;
    eye=[5.12-.39*u,.6+.31*u,-3.87+.38*u];
    at=[0,0,-1.07];dx=-.008;roll=.15-.21*u;
    shake=.0006*u*u;
    iris=1-.72*pulse(t-19.5,.29);
  }else if(t<27){
    shot='RIDE';mm=90;
    const u=t-20,travel=u/7;
    const s=travel**1.52;
    const lead=Math.max(1.8,24.266667*u-154*s);
    const lateral=.056+.098*lead;
    eye=[lateral+.30*pulse(u,.32)*sin(7*u),.52*lateral,-1.52+1.57*pulse(u,.4)*sin(6*u)-154*s];
    at=[eye[0],eye[1],eye[2]-1];
    dx=-.095-.021*s;dy=-.027-.013*s;
    roll=-.092+.104*travel+.06*pulse(u,.46)*sin(15*u);
    shake=.00056+.003*pulse(u,.28);
    iris=1-.86*pulse(u,.24);
    // A split-field optical composite controls the planet's apparent size.
    planetScale=.075+.187*travel**2.8;
  }else if(t<33){
    shot='STRIKE';mm=94;
    const u=(t-27)/6,angle=1.35-.57*u-.18*(1-exp(-u*6));
    const d=83+41*u;
    eye=[d*sin(angle),17-33*u,-220+d*cos(angle)];
    at=[0,0,-182];dx=.067-.055*u;dy=.017-.024*u;roll=-.42+.21*u;
    shake=.00027+.002*pulse(t-27.5,.55);
    iris=1-.71*pulse(t-27.5,.46);
  }else if(t<38){
    shot='SWELL';mm=92;
    const u=(t-33)/5;
    eye=[148+160*u,28+42*u,-88+235*u];
    at=[0,0,-220];dx=.041-.028*u;dy=.017-.016*u;roll=-.14+.16*u;
    shake=.00038+.0005*u;
  }else if(t<44){
    shot='BURST';mm=96;
    const u=t-38;
    eye=[293+u*27+u*u*13,48+19*u,-220+285+u*46+u*u*18];
    at=[0,0,-220];dx=.013-.003*u;roll=.037+.047*u+.1*pulse(u-3.5,.28)*cos(24*u);
    shake=.0016*pulse(u,.52)+.003*pulse(u-2,.32)+.015*pulse(u-3.5,.22);
    iris=1-.79*pulse(u,.32)-.81*pulse(u-2,.31)-.95*pulse(u-3.5,.45);
  }else{
    shot='ASH';mm=108;
    const u=t-44;
    eye=[-5.62-.10*u,-4.17-.05*u,-16.4-.25*u-1.45*(1-exp(-u*1.8))];
    dx=-.048+.002*u;dy=-.003+.0005*u;roll=.083-.008*u;
  }
  const forward=norm(sub(at,eye)),r=norm(cross(forward,[0,1,0])),up=cross(r,forward);
  const right=r.map((v,i)=>v*cos(roll)+up[i]*sin(roll));
  const drift=.00086*sin(1.7*t)+.00024*sin(3*t);
  return {shot,eye,forward,right,offset:[dx+shake*(sin(119*t)+.48*cos(67*t))+drift,dy+shake*cos(99*t)+.63*drift],
    gate:18/mm,iris,planetScale};
}
