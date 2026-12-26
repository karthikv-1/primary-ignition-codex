import {citadel} from '../shared/station.js'
import {track} from '../shared/timeline.js'
export default (scene,cam,sky)=>{
 const {root}=citadel(scene)
 return c=>{
  sky(c);root.rotation.z=.19*c.u
  track(cam,c.u,[-2.6,-7.15,2.79],[1.7,-7.52,11.7],[-.61,-2.7,2.2],[0,.36,1.65],.12-.22*c.u,48)
 }
}
