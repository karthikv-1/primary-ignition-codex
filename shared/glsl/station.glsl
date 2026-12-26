varying vec3 wp,norm,lp;
uniform mat4 sunSpace;
uniform sampler2D shadowMap0;
uniform float metal,deck;
uniform float scale,tint,charge,kind;
vec4 plates(vec2 p,float salt){
 // Two alternating service bands with variable panel lengths, recesses and inset lips.
 float row=floor(p.y);
 float w=.87+3.3*hash(vec2(row,salt));
 p.x=p.x/w+hash(vec2(row+salt,82.))*12.;
 vec2 index=floor(p);
 float value=hash(index+salt);
 vec2 f=fract(p),edge=min(f,1.-f)*vec2(w,1.);
 float d=min(edge.x,edge.y);
 float seam=smoothstep(.005,.029,d);
 float lip=bell((d-.034)*92.)*(step(f.y,.5)-.35);
 float mask=step(.69,value)*step(.45,f.x)*step(f.x,.94);
 float slot=mask*step(.74,f.y)*step(f.y,.84)*step(.19,fract(f.x*18.));
 return vec4(value,seam,lip,slot);
}
void main(){
 vec3 n=normalize(norm);
 vec3 eye=normalize(cameraPosition-wp);
 vec3 a=abs(n);
 vec2 st=(a.y>a.x&&a.y>a.z?wp.xz:(a.x>a.z?wp.zy:wp.xy))*scale;
 vec4 big=plates(st*.49,23.);
 vec4 small=plates(st*vec2(2.1,2.9)+big.x*19.,31.);
 vec4 micro=plates(st*vec2(8.,11.)+small.x*7.,1.);
 float lod=1.-smoothstep(.12,.71,length(fwidth(st)));
 float grain=texture2D(field,st*.019).g;
 float albedo=.29+big.x*.28+.21*small.x+.14*micro.x+.13*grain;
 albedo*=.39+.61*big.y;
 albedo*=mix(1.,(.56+.44*small.y)*(.69+.31*micro.y),lod);
 albedo+=.32*big.z+lod*.26*small.z;
 vec3 bevel=normalize(n+vec3(big.z*.32,small.z*.24,0.));
 float key=max(dot(bevel,sun),0.);
 float spec=pow(sat(dot(bevel,normalize(eye+sun))),28.);
 float rim=pow(1.-abs(dot(n,eye)),3.);
 vec3 base=vec3(.32,.364,.42)*albedo*tint;
 vec3 col=base*(vec3(.061,.077,.104)+key*vec3(1.82,1.72,1.55)+rim*.26)+tint*spec*albedo*.44;
 if(deck>.5){
   vec3 lightUV=(sunSpace*vec4(wp,1.)).xyz*.5+.5;
   float occlusion=texture2D(shadowMap0,lightUV.xy).r;
   if(occlusion+.00058<lightUV.z)col*=vec3(.14,.18,.26);
 }
 col*=metal;
 col+=vec3(.77,.93,1.)*small.w*step(.57,big.x)*(.23+lod)*1.38;
 col+=vec3(1.,.5,.22)*micro.w*step(.84,big.x)*lod;
 col+=plasma*charge*(.016+.13*rim+.034*grain)*albedo;
 if(kind==1.)col=vec3(.67,.88,1.)*tint;
 if(kind==2.)col=vec3(1.,.36,.087)*tint;
 if(kind==3.)col=col*.18+plasma*charge*3.7+vec3(1.)*pow(charge,3.)*1.24;
 if(kind==4.)col=vec3(.007,.011,.018);
 gl_FragColor=vec4(col,1.);
}
