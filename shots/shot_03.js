import {surface} from '../shared/station.js'
import {track} from '../shared/timeline.js'
export default (scene,cam,sky)=>{
 surface(scene,true)
 return c=>{
  sky(c);const k=c.u,z=8-k*84,y=12.6-20*k+1.5*k*k
  track(cam,0,[-1.6+k*3,y,z],[],[.86,y-6.8+5*k,z-14],[],-.26+.41*k,62)
 }
}
