import {rig} from '../shared/station.js'
import {track,ramp} from '../shared/timeline.js'
export default (scene,cam)=>{
 const R=rig(scene,2.9),rings=[],doors=[]
 for(let i=0;i<22;i++){
  R.ring(5.49,-i*1.58,1.62,.49,.47)
  R.ring(5,-i*1.58,.29,.38,.74)
  R.ring(4.98,-i*1.58-.35,.09,.1,.61,i%2?3:2)
 }
 for(let i=0;i<22;i++){
  let a=i*Math.PI/11
  R.box(Math.cos(a)*4.61,Math.sin(a)*4.61,-16,.49,.28,34,.73,0,a)
 }
 R.ring(4.95,-32,1,4.95,.31,3);R.flush()
 for(let i=0;i<3;i++){
  let m=rig(scene,3);m.ring(4.57,0,.76,1.42,.9);m.ring(3.27,.04,.18,.14,1,3)
  for(let j=0;j<24;j++){
    let a=j*Math.PI/12
    m.box(3.98*Math.cos(a),3.98*Math.sin(a),.12,1.03,.56,.37,j%2?.48:.74,0,a)
    m.box(3.9*Math.cos(a),3.9*Math.sin(a),.32,.24,.055,.05,1.53,2,a)
  }
  m.flush();rings.push(m)
 }
 for(let d of [-1,1]){
  let m=rig(scene,2.4)
  m.box(2.54*d,0,0,5.08,10,.56,.62)
  for(let j=-5;j<=5;j++)m.box(d*2.54,j*.88,.34,4.7,.52,.29,.82)
  m.box(d*.08,0,.35,.068,10,.05,1.6,2);m.flush();doors.push(m)
 }
 return c=>{
  track(cam,c.u,[1.4,-1.8,4.3],[.11,.23,1.18],[.2,3.25,-4],[0,0,-14],-.26+.53*c.u,63)
  R.charge.value=ramp(3,11,c.s)*1.4
  doors.forEach((d,i)=>d.root.position.x=(2*i-1)*5.7*ramp(.61,4.7,c.s))
  rings.forEach((m,i)=>{
   const delta=c.s-[5.1,7.03,8.84][i],k=1-ramp(-1.42,0,delta)
   m.root.position.z=-5-i*5-k*4-.19*Math.sin(delta*29)*Math.exp(-Math.abs(delta)*10)
   m.root.rotation.z=k*1.26*(i%2?1:-1)
   m.charge.value=ramp(-.1,.5,delta)*(.36+R.charge.value*.57)
  })
 }
}
