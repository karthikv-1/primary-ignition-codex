import {citadel} from '../shared/station.js'
import {track} from '../shared/timeline.js'
export default (scene,cam,sky)=>{
 const {root}=citadel(scene)
 root.rotation.set(.24,.55,-.2)
 return c=>{
  root.position.set(-15.8+3.7*c.u,7.1-.9*c.u,0)
  track(cam,c.u,[0,0,10],[.21,.1,9.54],[0,0,0],[.18,.1,0])
  sky(c,.37-.09*c.u,-.03,.313+.069*c.u)
 }
}
