vec3 bolt(vec2 p,vec2 end){
 vec2 q=p-end;
 float d=abs(q.y+.166*q.x);
 float radius=.006+.005*sat(attack);
 float cutoff=smoothstep(-.006,.006,-q.x);
 float flicker=.88+.14*turbulence(vec2(q.x*1.4,time*2.));
 vec3 glow=plasma*(4.*bell(d/radius)+.84*exp(-d/.021))+vec3(9.)*bell(d/(radius*.44));
 return glow*flicker*cutoff+plasma*2.*bell(q.y*228.)*exp(-abs(q.x)*6.)+vec3(12.,10.,4.)*bell(length(q)*31.);
}
vec3 nova(vec2 p,vec3 bg){
 float t=burst;
 vec2 q=turn(.139)*p;
 float r=length(q);
 float a=atan(q.y,q.x);
 float flash=bell((t-1.33)*3.4);
 float size=.15+.23*(1.-exp(-t*.66))+.028*t;
 vec2 polar=vec2(a/PI, r/size-t*.091);
 float plumes=turbulence(polar*vec2(5.,.2));
 vec2 gas=q/size*.34+.012*t+warp(q/size*.42)*.066;
 vec3 f=texture2D(field,gas).rgb;
 float mass=.54*f.r+.32*f.g+.14*plumes;
 float fall=1.-smoothstep(3.,13.,t);
 float clouds=smoothstep(.03,.57,1.3-r/size+mass*.86-.72);
 float fire=clouds*(.23+mass*mass*2.4)*fall;
 vec3 c=bg+heat(fire)*(.32+fall)+heat(exp(-r*5.)*fall*2.);
 c+=vec3(1.,.38,.1)*pow(plumes,3.)*2.4*exp(-r*2.8)*fall;
 // Foreshortened plane with the near edge crossing the camera.
 float age=max(0.,t-1.28);
 float radius=.045+age*.198;
 float arc=length(q*vec2(1.,5.2))/(max(.12,1.-q.y*1.68));
 float d=abs(arc-radius);
 float rim=(bell(d*109.)*6.+bell(d*24.)*.82+bell(d*6.)*.18);
 rim+=.45*bell((d-.048)*123.)+.28*bell((d-.065)*160.);
 c+=vec3(1.,.55,.23)*rim*smoothstep(.02,.23,age)*(.5+.87*turbulence(p*3.));
 c+=vec3(1.,.68,.25)*(bell(p.y*120.)*.85+bell(p.y*35.)*.26)*exp(-abs(p.x)*1.9)*fall;
 c+=vec3(1.,.79,.51)*flash*(3.+18.*exp(-r*4.));
 return c;
}
void main(){
 vec2 p=(uv0-.5)*vec2(aspect,1.);
 vec3 c=stars(p+drift);
 if(globe.z>0.){
   vec2 q=(p-globe.xy)/globe.z;
   c=world(q,c);
   if(attack>0.&&burst<0.)c+=bolt(p,globe.xy+globe.z*vec2(-.49,.125));
 }
 if(burst>=0.)c=mix(c,nova(p-globe.xy,stars(p+drift)),smoothstep(.62,1.4,burst));
 gl_FragColor=vec4(c,1.);
}
