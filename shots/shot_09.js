import {debris} from '../shared/fx.js'
import {track} from '../shared/timeline.js'
export default (scene,cam,sky)=>{
 const particles=debris(scene)
 return c=>{
  track(cam,c.u,[0,0,6],[0,0,14],[0,0,0],[0,0,0],.06-.18*c.u,54)
  sky(c,0,0,c.s>1.4?0:.533-.168*c.s,12+c.s,c.s)
  particles(c)
 }
}
