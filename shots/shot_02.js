import {surface} from '../shared/station.js'
import {track} from '../shared/timeline.js'
export default (scene,cam,sky)=>{
 surface(scene)
 return c=>{
  sky(c)
  const z=6-78*c.u,x=-2.4+5*c.u,y=3.61-(z+32)**2/600
  track(cam,0,[x,y,z],[],[x+.7,y-2.49+(z+32)*.05,z-15],[],-.092+.19*c.u,54)
 }
}
