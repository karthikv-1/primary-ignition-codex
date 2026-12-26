import {citadel} from '../shared/station.js'
import {convergence} from '../shared/fx.js'
import {track,ignition} from '../shared/timeline.js'
export default (scene,cam,sky)=>{
 const R=citadel(scene),fire=convergence(scene)
 return c=>{
  const dt=c.t-ignition,k=dt<0?0:Math.exp(-dt*2.9)
  sky(c);R.charge.value=.46+.043*c.s+1.04*k
  track(cam,c.u,[-10,3.71,9.34],[-8.24,2.3,10.7],[0,.31,5.25],[0,.21,5.36],-.085+.097*c.u+.027*k*Math.sin(dt*35),48+3*k)
  fire(c,cam)
 }
}
