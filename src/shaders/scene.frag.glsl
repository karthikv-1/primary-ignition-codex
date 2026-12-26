#version 300 es
//VARIANT
precision highp float;
precision highp sampler2D;
in vec2 uv;
out vec4 color;
uniform sampler2D fields,noiseTex,hull;
uniform vec3 eye,forward,right;
uniform vec2 res,offset;
uniform float gate,frame,planetScale;
const float PI=3.14159265, TAU=6.2831853;
const vec3 sun=normalize(vec3(.84513,.52642,-.09251)),world=vec3(0,0,-220);
const vec3 green=vec3(.005,1.,.17),fire=vec3(1.,.182,.021);
float t,px;
vec2 screen;
float sq(float x){return x*x;}
float sat(float a){return clamp(a,0.,1.);}
float hash(vec3 p){
    p=fract(p*.1031);p+=dot(p,p.yzx+33.33);return fract((p.x+p.y)*p.z);
}
mat2 rot(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
vec2 sphere(vec3 o,vec3 d,float r){
    float b=dot(o,d),h=r*r-dot(o-b*d,o-b*d);
    if(h<0.)return vec2(1e5,-1e5);
    return -b+vec2(-1,1)*sqrt(h);
}
vec3 space(vec3 d){
    vec3 p=d*724.,id=floor(p);
    float k=hash(id);
    vec3 c=vec3(.00031,.00067,.00148);
    if(k>.963){
        float dist=length(fract(p)-.5);
        float a=pow((k-.963)/.037,6.);
        float radius=max(724.*px*.53,.102);
        c+=mix(vec3(.57,.78,1.),vec3(1.,.76,.49),hash(id+9.))*(.083+1.26*a)*exp(-sq(dist/radius)*1.65);
    }
    return c;
}
vec3 plasma(float dist,float r,float energy){
    float f=dist/r;
    return energy*(green*(5.*exp(-f*1.12)+.41*exp(-f*.21)+.042*exp(-f*.049))
      +vec3(.61,1.,.78)*18.*exp(-f*f*2.48));
}
// Closest approach to a finite beam. Optical depth falls off in concentric layers.
vec2 segment(vec3 o,vec3 d,vec3 a,vec3 b){
    vec3 e=b-a,w=o-a;
    float l=dot(e,d);
    float s=sat(dot(w,e-d*l)/max(.000000001,dot(e,e)-l*l));
    vec3 h=e*s-w;
    return vec2(length(h-d*dot(h,d)),dot(h,d));
}
#if defined(LIMB)||defined(CRANE)||defined(LOCK)||defined(ASH)
const vec3 cut=vec3(0.,0.,-1.214);
const float bowl=.465;
const vec3 focus=vec3(0.,0.,-1.434);
vec3 station(vec3 d,vec3 bg){
    vec2 h=sphere(eye,d,1.),dish=sphere(eye-cut,d,bowl);
    bool cavity=h.x>dish.x&&h.x<dish.y;
    float z=cavity?dish.y:h.x;
    vec3 c=bg;
    if(z<h.y){
        vec3 p=eye+z*d;
        vec3 n=cavity?(cut-p)/bowl:p;
        vec3 q=p;
        float yaw=-.26*(1.-smoothstep(7.,15.,t));
        q.xz=rot(yaw)*q.xz;
        q.yz=rot(.46)*q.yz;
        float lat=q.y;
        bool trench=abs(lat)<.019;
        if(trench){
            float stepIn=sphere(eye,d,.978).x;
            vec3 pole=vec3(-.444*sin(yaw),.896,-.444*cos(yaw));
            float edge=(sign(dot(d,pole))*.019-lat)/dot(d,pole);
            z=min(stepIn,z+edge);
            p=eye+z*d;
            q=p;q.xz=rot(yaw)*q.xz;q.yz=rot(.46)*q.yz;
            n=z==stepIn?normalize(p):-sign(q.y)*pole;
        }
        vec2 st=vec2(atan(q.x,q.z)/TAU+.0014*t,asin(clamp(q.y,-1.,1.))/PI);
        float r=length(p.xy),angle=atan(p.y,p.x);
        if(cavity)st=vec2(angle/TAU,r*.91);
        float lod=max(0.,log2(px*z*1050./max(.16,abs(dot(n,d)))));
        vec4 armor=textureLod(hull,st,lod);
        vec4 micro=textureLod(hull,st*4.1,lod+2.);
        float v=armor.r*.78+micro.r*.22;
        float metal=.018+.36*v*v,ao=1.;
        vec3 emit=vec3(.38,.67,1.)*armor.a*1.07;
        vec3 east=normalize(cross(n,vec3(0,1,0)));
        n=normalize(n+((armor.g-.5)*east+(armor.b-.5)*cross(east,n))*.96);
        float light=sat(dot(n,sun));
        if(trench){
            float bay=fract(st.x*236.);
            metal*=.16;ao=.22;
            emit+=vec3(.31,.63,1.)*(.08+1.32*step(.45,hash(vec3(floor(st.x*236.),0.,1.))))*
              step(.12,bay)*step(bay,.78)*(1.-smoothstep(.001,.0038,abs(abs(lat)-.009)));
        }else if(abs(lat)<.036){
            metal*=.37+.56*step(.45,fract(lat*307.));
        }
        if(cavity){
            // Self-shadow against the exact lip. The ray must exit the hull inside the cutter.
            float exitZ=sphere(p,sun,1.).y;
            if(length(p+exitZ*sun-cut)>bowl+.0001)light=0.;
            ao=.28+.65*r;
            float band=fract(r*23.),rib=abs(fract(angle*32./TAU+.5)-.5);
            metal*=.36+.7*smoothstep(.1,.31,band);
            if(band<.098||rib<.035){
                metal*=.29;ao*=.4;
            }else if(band<.151||rib<.068){
                metal*=1.96;light=max(light,.14);
            }
            if(r<.089){
                metal*=.20+.8*step(.80,fract(r*48.));
                if(r<.042)metal=.004;
                emit*=.13;
            }
            if(t>=15.&&t<20.)emit+=green*(.12+.85*smoothstep(17.,19.5,t))*exp(-abs(r-.052)*530.);
        }
        float spec=pow(sat(dot(n,normalize(sun-d))),30.+133.*v)*step(.001,light);
        c=vec3(.57,.73,1.)*metal*ao*.048+vec3(1.,.967,.89)*(metal*light*1.72+spec*.42)+emit;
        if(t>=15.&&t<20.)c+=green*.14*exp(-abs(r-.353)*23.)*smoothstep(15.,19.,t);
    }else z=1e4;
#ifndef LIMB
    for(int i=0;i<8;i++){
        float a=TAU*(float(i)+.5)/8.;
        vec3 base=vec3(.355*cos(a),.355*sin(a),-.925);
        vec3 tip=base+vec3(-base.xy*.034,-.113);
        vec2 sp=segment(eye,d,base,tip);
        if(sp.y<z&&sp.x<.016){
            float s=sat((-eye.z-d.z*sp.y-.925)/.113);
            float thick=.014-.011*s+.002*step(.71,fract(s*5.));
            if(sp.x<thick){
                c=vec3(.018,.022,.027)*(.24+1.78*sq(sp.x/thick));z=sp.y;
            }
        }
#ifdef LOCK
        float power=smoothstep(0.,.116,t-15.12-float((i*3)%8)*.496);
        vec3 dp=tip-eye;
        float b=length(dp-d*dot(dp,d));
        if(dot(dp,d)<z+.015)c+=power*plasma(b,.0052,1.8);
        vec2 beam=segment(eye,d,tip,focus);
        if(beam.y<z+.006)c+=plasma(beam.x,.0028,smoothstep(19.458,19.5,t));
#endif
    }
#endif
#ifdef LOCK
    vec3 v=focus-eye;
    float prism=length(v-d*dot(v,d));
    float burn=length(vec3(0,0,-.749)-eye-d*dot(vec3(0,0,-.749)-eye,d));
    c+=smoothstep(19.458,19.5,t)*(plasma(prism,.025,3.)+plasma(burn,.036,3.));
#endif
    return c;
}
#endif
#if defined(CRANE)||defined(RIDE)||defined(STRIKE)||defined(SWELL)
vec3 planet(vec3 o,vec3 d,vec3 bg,vec3 laserRay){
    float swell=smoothstep(33.,38.,t);
    float R=38.+3.42*swell*swell;
    vec2 h=sphere(o,d,R),air=sphere(o,d,R+2.2);
    vec3 c=bg;
    float impact=t-27.5;
    if(air.y>0.){
        if(h.y>0.){
            vec3 p=o+d*h.x,n=p/R;
            vec2 st=vec2(atan(n.x,n.z)/TAU,asin(n.y)/PI)+vec2(.24+t*.0012,.16);
            st*=vec2(2.7,1.35);
            vec4 land=texture(fields,st);
            float continents=smoothstep(.52,.55,land.r);
            vec3 rock=mix(vec3(.105,.156,.088),vec3(.41,.31,.19),smoothstep(.45,.76,land.r));
            vec3 albedo=mix(vec3(.004,.048,.116)+vec3(.018,.133,.109)*smoothstep(.42,.55,land.r),rock,continents);
            float glint=pow(sat(dot(normalize(sun-d),n)),98.);
            albedo+=(1.-continents)*glint*vec3(1.,.95,.79);
            vec3 cn=normalize(o+d*sphere(o,d,R+.55).x);
            vec2 cloudUV=vec2(atan(cn.x,cn.z)/TAU,asin(cn.y)/PI)*vec2(3.35,1.675)+vec2(t*.004,.49);
            float cloud=texture(fields,cloudUV).g;
            float cirrus=texture(fields,st*2.+t*.003).g;
            float mask=smoothstep(.37,.82,cloud+.18*(cirrus-.48));
            float shadow=texture(fields,cloudUV+.004*(sun.xy+d.xy)).g;
            float mu=dot(sun,n),edge=1.-sat(dot(-d,n));
            albedo*=1.-.67*smoothstep(.44,.77,shadow);
            vec3 sky=mix(albedo,vec3(.92,.94,1.)*(.42+cloud*.6),mask);
            sky=mix(sky,vec3(.13,.36,.77),.15+.66*edge*edge);
            c=sky*vec3(1.,.98,.96)*(1.44*sat(mu)+.016)+vec3(.009,.08,.25)*smoothstep(-.15,.3,mu)*edge;
            if(impact>=0.){
                float dist=length(n-vec3(0,0,1))*R;
                float front=3.95*pow(impact,.84);
                float border=abs(dist-front+.66*(cirrus-.5));
                float crack=land.a*1.48+texture(fields,st*2.31).a*.76;
                float heat=sat((front-dist)*.56)+swell*.84;
                float lava=pow(max(0.,crack),2.15)*smoothstep(.22,.92,heat)*(.32+2.4*swell)*(.4+3.*land.r);
                c+=fire*(1.1+cloud*2.)*exp(-abs(dist-front)*.75)+vec3(1.,.58,.18)*15.*exp(-border*6.);
                c+=fire*heat*(.07+cloud*.36)*exp(-dist*.03)+lava*(fire+min(1.,.054*lava)*vec3(.62,.39,.12));
                c+=vec3(1.,.57,.26)*(12.+6.*cloud)*exp(-dist*.59);
                c+=green*(29.+cloud*31.)*exp(-dist*.82);
            }
        }
        // Integrate atmospheric density up to the ground or the far limb.
        float dt=(min(h.x,air.y)-air.x)/6.;
        float optical=0.;
        for(int j=0;j<6;j++){
            vec3 p=o+d*(air.x+(float(j)+.5)*dt);
            optical+=dt*exp(-max(0.,length(p)-R)*2.42)*smoothstep(-.16,.54,dot(normalize(p),sun));
        }
        float mu=dot(sun,d);
        vec3 rayleigh=vec3(.076,.31,.82)*(1.+mu*mu);
        float mie=.022/pow(1.49-1.4*mu,1.5);
        c+=optical*(rayleigh+mie)*.275;
    }
#if defined(RIDE)||defined(STRIKE)||defined(SWELL)
    vec2 beam=segment(o,laserRay,vec3(0,0,218.566),vec3(0,0,max(R,220.-(t-20.)*24.266667)));
    if(beam.y>0.&&beam.y<h.x+.03){
#ifdef RIDE
        float radius=.007+beam.y*.00052;
#else
        float radius=.09;
#endif
        c+=plasma(beam.x,radius,1.+.19*sin(t*97.))*smoothstep(0.,radius*9.,beam.y);
    }
#endif
    return c;
}
#endif
#if defined(ASH)||defined(BURST)||defined(SWELL)
// Intersect the image plane with successive shells of spinning, fractured ejecta.
vec3 ejecta(vec3 c,float size,float scale,vec2 drift,float seed,float blur,float heat){
    vec2 p=(screen-drift)/scale*size;
    vec2 id=floor(p);
    vec3 k=vec3(id,seed);
    float a=hash(k),b=hash(k+1.7),r=hash(k+9.);
    vec2 u=fract(p)-.21-.58*vec2(b,r);
    u=rot(a*32.+t*(b-.5)*2.)*u;
    u.x*=1.2+.78*sin(a*56.+t*r);
    float rad=.014+.18*pow(a,3.);
    vec2 v=u/rad;
    float shape=max(abs(v.x+.19*v.y),max(abs(v.y-.24*v.x),.78*abs(v.y+v.x)));
    if(shape<1.5+blur){
        vec3 stone=texture(noiseTex,v*.118+a).rgb;
        float edge=shape+.49*(stone.g-.5);
        float alpha=1.-smoothstep(.92-blur,1.04+blur,edge);
        float ember=pow(sat((edge-.56)*2.+stone.b-.45),3.)*heat;
        vec3 rock=vec3(.018,.013,.012)*stone.r+fire*ember*(.15+1.7*stone.r)*smoothstep(.32,.74,stone.r);
        c=mix(c,rock,alpha);
    }
    return c;
}
#endif
#ifdef BURST
vec3 eruption(vec3 bg,vec3 d){
    float u=t-38.,second=max(u-2.,0.);
    vec3 o=eye-world;
    vec2 v=(screen+offset/(2.*gate))*length(o)*2.*gate;
    float radius=38.+10.*u+second*25.;
    float r=length(v)/radius;
    vec3 c=bg;
    float energy=exp(-3.*u)+step(2.,u)*exp(-2.8*second);
    float dim=exp(-max(0.,u-3.)*1.4);
    if(r<1.95){
        // Front-to-back integration of the turbulent expanding fireball.
        float tr=1.;
        vec3 sum=vec3(0.);
        for(int i=0;i<18;i++){
            float z=1.18-float(i)*.13;
            vec3 p=vec3(v/radius,z);
            vec3 q=texture(noiseTex,p.xy*.26+z*.075+u*.034).rgb;
            vec3 f=texture(noiseTex,p.xy*.47+q.rg*.12-z*.14-second*.021).rgb;
            float density=sat((1.-length(p)+.77*(q.r-.5)+.46*(f.g-.5))*4.);
            float hot=max(.0,.81-length(p)*.48+q.g*.6-f.r*.84+second*.089);
            vec3 lava=fire*hot*hot*11.+vec3(1.,.76,.41)*pow(hot,5.)*29.;
            sum+=tr*density*lava;tr*=1.-.78*density;
            if(tr<.013)break;
        }
        c=c*tr+dim*(sum+vec3(1.,.57,.26)*(1.+energy*90.)*exp(-r*3.3));
    }
    for(int i=0;i<6;i++){
        float j=float(i);
        vec2 drift=-offset/(2.*gate);
        c=ejecta(c,52.-7.7*j,.38+(.12+.069*j)*u+second*.27,drift,j+9.,0.,dim*2.);
    }
    // Plane through the epicentre. Its normal approaches perpendicular to the view at f996.
    vec3 normal=normalize(vec3(-.16,1.,-.04053));
    float hit=-dot(o,normal)/dot(d,normal);
    float wave=length(o+d*hit);
    float rim=abs(wave-55.-max(0.,u-1.7)*452.);
    if(hit>0.&&u>1.7)c+=vec3(1.,.66,.36)*(63.*exp(-rim*.49)+2.63*exp(-rim*.062));
    return c;
}
#endif
void main(){
    t=frame/24.;px=2.*gate/res.x;
    screen=(uv-.5)*vec2(1.,res.y/res.x);
    vec2 ray=screen*2.*gate+offset;
    vec3 d=normalize(forward+right*ray.x+cross(right,forward)*ray.y);
    vec3 c=space(d);
#ifdef CRANE
    vec2 target=screen-vec2(.285-.006*(t-7.),.24-.027*(t-7.));
    c=planet(eye-world,normalize(vec3(target*3.52,-1.)),c,d);
#endif
#if defined(LIMB)||defined(CRANE)||defined(LOCK)||defined(ASH)
    c=station(d,c);
#elif defined(RIDE)
    vec3 o=eye-world;
    vec3 axis=normalize(-o);
    vec3 tele=normalize(axis+(d-axis)/planetScale);
    c=planet(o,tele,c,d)+vec3(.54,1.,.73)*68.*exp(-(t-20.)*24.);
#elif defined(STRIKE)||defined(SWELL)
    c=planet(eye-world,d,c,d);
#ifdef SWELL
    if(t>34.)c=ejecta(c,38.,1.+.26*(t-34.),vec2(-.08,0.),3.,0.,smoothstep(34.,37.,t)*2.);
#endif
#elif defined(BURST)
    c=eruption(c,d);
#endif
#ifdef ASH
    float u=t-44.;
    for(int i=0;i<5;i++){
        float j=float(i);
        vec2 drift=vec2(.0068,-.0047)*(j+1.)*u+vec2(.04*j,.036*j);
        float haze=texture(noiseTex,(screen-drift)*(.32+j*.04)+j*.37).r;
        c+=vec3(.004,.0036,.0033)*sq(haze);
        c=ejecta(c,91.*exp(-j*.79),1.+u*.016,drift,j+4.,max(0.,(j-2.)*.093),.27*(1.-u/25.));
    }
#endif
    color=vec4(c,1.);
}
