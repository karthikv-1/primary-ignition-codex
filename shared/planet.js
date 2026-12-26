import {screen,T,glsl} from './continuity.js'
export function sky(scene){
 const u={globe:{value:new T.Vector3()},drift:{value:new T.Vector2()},attack:{value:0},burst:{value:-1}}
 screen(scene,glsl.planet.slice(0,glsl.planet.indexOf('vec3 stars'))+
 `uniform sampler2D skyMap;
 vec3 stars(vec2 p){return texture2D(skyMap,.5+(p-vec2(.18,.03))/(vec2(aspect,1.)*1.2)).rgb;}`+
 glsl.planet.slice(glsl.planet.indexOf('vec2 warp'))+glsl.fx,u)
 return (c,x=0,y=0,r=0,attack=0,burst=-1)=>{
   u.globe.value.set(x,y,r);u.drift.value.set(c.t*.0025,c.t*.00034)
   u.attack.value=attack;u.burst.value=burst
 }
}
