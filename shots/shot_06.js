import {scope} from '../shared/vector.js'
import {citadel,towers} from '../shared/station.js'
import {track,ramp} from '../shared/timeline.js'
export default (scene,cam,sky,id)=>{
 if(id==='06a')return scope(scene)
 const R=citadel(scene)
 if(id==='06b'){
  const [x,y]=towers[5]
  return c=>{
   sky(c);R.charge.value=.05+ramp(.48,3.27,c.s)*1.36
   track(cam,c.u,[x-1.5,y+.28,3.35],[x-.8,y+.95,3.63],[x-.1,y,2.76],[x+.14,y,2.96],-.17+.26*c.u,43)
  }
 }
 R.root.rotation.set(.09,2.05,-.12)
 R.root.position.set(-6.94,1.38,0)
 return c=>{
   R.charge.value=.96+c.u*.37
   track(cam,c.u,[0,.8,14],[.6,.32,13],[0,0,0],[.32,-.24,0],-.1)
   sky(c,.61-.031*c.u,.034,.074+.004*c.u)
 }
}
