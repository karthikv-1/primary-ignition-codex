import {T,studio,U} from './continuity.js'
import {clock,ramp} from './timeline.js'
import {sky} from './planet.js'
const [w,h]=location.search.slice(1).split('x').map(Number)
const {draw,r}=studio(w,h)
let id,update,scene,cam
const shots=await Promise.all(Array.from({length:10},(_,i)=>import('/shots/shot_'+String(i+1).padStart(2,'0')+'.js')))
window.renderFrame=f=>{
 const c=clock(f)
 if(id!==c.id){
   scene?.traverse(m=>{m.geometry?.dispose();m.material?.dispose();if(m.isInstancedMesh)m.dispose()})
   id=c.id;scene=new T.Scene();cam=new T.PerspectiveCamera(42,w/h,.035,240)
   update=shots[parseInt(id)-1].default(scene,cam,sky(scene),id)
 }
 update(c);U.fade.value=1-ramp(133.2,139.89,c.t);draw(scene,cam,c)
 return r.domElement
}
