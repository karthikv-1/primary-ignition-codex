import {citadel} from '../shared/station.js'
import {debris} from '../shared/fx.js'
import {track} from '../shared/timeline.js'
export default (scene,cam,sky)=>{
 const particles=debris(scene,true),{root}=citadel(scene)
 root.position.set(6,1,-11);root.rotation.set(-.31,1.03,.47)
 return c=>{
  sky(c);track(cam,c.u,[-1.65,0,19],[1.8,1,17],[0,0,0],[1.8,.6,0],-.079+.11*c.u,46)
  particles(c)
 }
}
