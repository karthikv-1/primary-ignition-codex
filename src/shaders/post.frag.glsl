#version 300 es
//VARIANT
precision highp float;
precision highp sampler2D;
in vec2 uv;
out vec4 color;
uniform sampler2D hdr,bright,bloom;
uniform vec2 res;
uniform float frame,iris;
vec3 threshold(vec2 p){
    vec3 c=texture(hdr,p).rgb;
    float peak=max(c.r,max(c.g,c.b));
    return c*clamp((peak-1.2)/max(.001,peak),0.,1.);
}
// AgX sRGB transform and sixth-order approximation to the default contrast curve.
vec3 agx(vec3 x){
    x=mat3(.842479062,.042328242,.042375655,
           .078433600,.878468636,.0784336,
           .079223745,.079166128,.879142973)*x;
    x=clamp((log2(max(x,vec3(1e-8)))+12.47393)/16.5,0.,1.);
    vec3 x2=x*x,x4=x2*x2;
    x=15.5*x4*x2-40.14*x4*x+31.96*x4-6.868*x2*x+.4298*x2+.1191*x-.00232;
    // The 2.2 display encoding cancels the AgX output EOTF.
    return clamp(mat3(1.196879,-.052897,-.052971,-.098020,1.151903,-.098043,-.099030,-.098961,1.151073)*x,0.,1.);
}
void main(){
#ifdef VERTICAL
    vec3 c=.4*threshold(uv);
    for(int i=1;i<=3;i++){
        vec2 d=vec2(0.,float(i)*.0024);
        c+=(threshold(uv+d)+threshold(uv-d))*(.05*float(4-i));
    }
#elif defined(HORIZONTAL)
    vec3 c=texture(bright,uv).rgb*.14;
    for(int i=1;i<=14;i++){
        float k=float(i);
        vec2 d=vec2(k*(.0007+.00019*k),0.);
        c+=(texture(bright,uv+d).rgb+texture(bright,uv-d).rgb)*(.091*exp(-k*.21));
    }
#else
    vec2 q=uv-.5,d=q*dot(q,q)*.004;
    vec3 c=texture(hdr,uv).rgb;
    c.r=texture(hdr,uv+d).r;c.b=texture(hdr,uv-d).b;
    c+=.29*texture(bloom,uv).rgb+.11*texture(bright,uv).rgb;
    float t=frame/24.;
    float shock=max(0.,t-41.5);
    if(t>=41.5&&t<44.)c+=vec3(1.,.89,.73)*exp(-shock*19.)*(121.+890.*exp(-abs(q.y)*9.));
    if(t>=19.5&&t<20.)c+=vec3(.78,1.,.92)*exp(-(t-19.5)*11.)*(0.19+19.*exp(-abs(q.y)*21.));
    c=agx(c*iris*(1.27-1.32*dot(q,q)));
    float grain=fract(52.982*fract(dot(gl_FragCoord.xy+frame*vec2(7.,53.),vec2(.06711056,.00583715))));
    c=clamp((c-.024)*1.065+(grain-.5)*.024,0.,1.)*(1.-smoothstep(55.,59.96,t));
#endif
    color=vec4(c,1.);
}
