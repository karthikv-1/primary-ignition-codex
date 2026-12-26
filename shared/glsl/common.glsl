uniform float time,frame,local,phase,aspect;
uniform vec3 sun;
uniform vec2 res;
uniform sampler2D field;
#define PI 3.14159265359
#define sat(x) clamp(x,0.,1.)
float hash(vec2 p){
 vec3 p3=fract(vec3(p.xyx)*.1031);
 p3+=dot(p3,p3.yzx+33.33);
 return fract((p3.x+p3.y)*p3.z);
}
mat2 turn(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
float bell(float a){return exp(-a*a);}
float turbulence(vec2 p){return texture2D(field,p).r;}
vec3 heat(float a){
 return vec3(1.9,.145,.018)*a+vec3(.5,.51,.12)*a*a+vec3(.3,.4,.45)*a*a*a*.08;
}
const vec3 plasma=vec3(.024,1.,.37);
