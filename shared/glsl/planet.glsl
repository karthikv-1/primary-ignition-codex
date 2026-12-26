uniform vec3 globe;
uniform vec2 drift;
uniform float attack,burst;
vec3 stars(vec2 p){
 vec3 c=vec3(.0017,.0026,.005);
 vec2 k=p*vec2(.35,.59);k.y+=p.x*.24;
 float dust=pow(turbulence(k+.19)*.77+turbulence(k*2.6)*.24,3.);
 c+=vec3(.012,.019,.034)*dust*(.22+texture2D(field,k).g);
 for(int i=0;i<3;i++){
  float a=float(i);
  vec2 q=p*(23.+42.*a)+a*17.+11771.0;
  vec2 id=floor(q);
  float h=hash(id);
  vec2 d=(fract(q)-.2-.6*vec2(hash(id+1.5),hash(id+65.)))/(23.+42.*a);
  float size=max(.00065,.48/res.y)+.00068*pow(h,24.);
  float g=exp(-dot(d,d)/(size*size));
  c+=mix(vec3(.56,.75,1.),vec3(1.,.85,.66),hash(id+19.))*(g+.032*pow(g,.12))*smoothstep(.857,1.,h)*(1.4-.58*a)*(.25+.75*pow(h,19.));
 }
 return c;
}
vec2 warp(vec2 p){
 return texture2D(field,p).rg-.5;
}
float cloud(vec2 p){
 vec2 h=p-vec2(.41,.56);
 p+=turn(3.8*exp(-dot(h,h)*215.))*h-h;
 p+=.034*warp(p*.86)+.009*warp(p*3.6)+.003*warp(p*9.);
 return .58*turbulence(p*2.1)+.25*texture2D(field,p*1.55).g+.17*texture2D(field,p*4.5).g;
}
vec3 world(vec2 p,vec3 bg){
 float r=length(p),aa=1./(globe.z*res.y);
 vec3 n=vec3(p,sqrt(max(0.,1.-r*r)));
 float mu=dot(normalize(n),sun);
 float lit=smoothstep(-.12,.18,mu);
 vec3 air=vec3(.085,.42,1.1);
 float mie=pow(max(mu,0.),8.);
 vec3 halo=(air*lit+vec3(.08,.15,.29)*mie)*(.72*exp(-max(0.,r-1.)*61.)+.12*exp(-max(0.,r-1.)*13.));
 if(r>1.+aa)return bg+halo;
 vec2 uv=vec2(atan(n.x,n.z),asin(clamp(n.y,-1.,1.)))/PI*.57+vec2(.5-time*.00068,.5);
 vec2 terrain=uv+warp(uv)*.038+warp(uv*2.3)*.013;
 float ht=turbulence(terrain)+.18*texture2D(field,terrain*2.).g+.09*turbulence(terrain*11.);
 float land=smoothstep(.708,.735,ht);
 vec3 rock=mix(vec3(.081,.138,.091),vec3(.46,.33,.19),smoothstep(.70,1.,ht));
 vec3 sea=mix(vec3(.008,.043,.17),vec3(.018,.24,.31),smoothstep(.56,.734,ht));
 float spec=pow(max(0.,dot(n,normalize(sun+vec3(0,0,1)))),48.);
 vec3 base=mix(sea,rock,land)+vec3(1.,.91,.68)*spec*(1.-land)*.82;
 vec2 wind=uv-vec2(time*.00036,.009*n.z);
 float cl=cloud(wind);
 float shade=cloud(wind+sun.xy*.004);
 float white=smoothstep(.42,.8,cl);
 base=mix(base*(1.-.74*smoothstep(.47,.81,shade)),vec3(.85,.91,1.)*(.38+cl*.73+(cl-shade)*1.4),white);
 float rayleigh=pow(1.-n.z,2.)*(.75+.25*mu*mu);
 vec3 c=base*(.019+1.94*pow(max(mu,0.),.73))+air*(.025+rayleigh*.72)*lit;
 c+=mix(air,vec3(1.),.38)*pow(1.-n.z,8.)*(lit*1.8+.055);
 c+=vec3(.018,.042,.097)*pow(1.-n.z,3.);
 if(attack>0.){
   vec2 hit=p-vec2(-.49,.125);
   vec2 v=uv+.016*warp(uv*1.8)+.006*warp(uv*6.);
   vec3 f=texture2D(field,v).rgb;
   float d=length(hit*vec2(1.14,1.))+.064*(f.g-.5);
   float ring=abs(d-attack*.238);
   float flame=smoothstep(d,d+.35,attack*.17);
   float cracks=exp(-f.b*23.)+.23*exp(-f.b*4.)+.34*exp(-texture2D(field,v*2.5).b*32.);
   float hot=sat((attack-2.)*.13);
   c+=heat((.32+1.89*f.g)*flame*(cracks*(1.+hot*2.)+.078*f.r*hot));
   c+=heat((bell(ring*49.)+.34*bell(ring*11.))*(.3+f.g)*2.2);
   c+=heat((.85+.61*hot)*exp(-d*4.7)*(.4+1.5*f.g))+plasma*exp(-d*6.)*5.;
   if(burst>=0.){
    float cover=smoothstep(.15,.93,burst*.7+f.r*.74);
    c=mix(c,heat(1.8*f.g+f.r+1.),cover);
   }
 }
 return mix(c,bg+halo,smoothstep(1.-aa,1.+aa,r));
}
