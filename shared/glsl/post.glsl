varying vec2 uv0;
uniform sampler2D hdr;
uniform float fade,exposure;
// AgX base contrast curve, sRGB working space via Rec.2020
vec3 agx(vec3 rgb){
 const mat3 to2020=mat3(.627404,.069097,.016392,.329283,.919540,.088013,.043313,.011362,.895595);
 const mat3 inset=mat3(.856627,.137318,.111898,.095121,.761242,.076799,.048252,.101440,.811303);
 const mat3 outset=mat3(1.12710,-.141329,-.141329,-.110606,1.157823,-.110606,-.016494,-.016494,1.251935);
 vec3 v=inset*to2020*max(rgb,vec3(0.));
 v=sat((log2(max(v,vec3(1e-10)))+12.47393)/16.5);
 vec3 x2=v*v,x4=x2*x2;
 v=15.5*x4*x2-40.14*x4*v+31.96*x4-6.868*x2*v+.4298*x2+.1191*v-.00232;
 v=inverse(to2020)*pow(max(outset*v,vec3(0)),vec3(2.2));
 v=pow(max(v,vec3(0)),vec3(.454545));
 return sat(mix(vec3(dot(v,vec3(.2126,.7152,.0722))),v,1.17));
}
vec3 light(vec2 p,float l){return max(textureLod(hdr,p,l).rgb-.86,vec3(0));}
void main(){
 vec2 p=uv0-.5;
 vec3 c=texture2D(hdr,uv0).rgb;
 float m=log2(res.y/268.);
 vec3 b=light(uv0,1.6+m)*.09+light(uv0,3.3+m)*.10+light(uv0,5.+m)*.14;
 if(res.x<1000.){
  b+=.04*(light(uv0+vec2(.014,0.),3.)+light(uv0-vec2(.014,0.),3.));
 }else for(int i=-4;i<=4;++i){
   float j=float(i);
   b+=light(uv0+vec2(j*.009,0.),2.1+m+abs(j)*.4)*(.021-.004*abs(j));
 }
 vec3 col=agx((c+min(b,vec3(6.)))*exposure*(1.-.87*dot(p,p)));
 float grain=hash(gl_FragCoord.xy+fract(frame*.618034)*1234.)-.5;
 gl_FragColor=vec4((col+grain*(.016+.017*col.g))*fade,1.);
}
