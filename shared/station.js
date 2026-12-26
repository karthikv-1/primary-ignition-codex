import {T,glsl,shader,random,U} from './continuity.js'
const v=`
varying vec3 wp,norm,lp;
void main(){
 vec4 p=vec4(position,1.);vec3 n=normal;
 #ifdef USE_INSTANCING
 p=instanceMatrix*p;n=mat3(instanceMatrix)*n;
 #endif
 wp=(modelMatrix*p).xyz;norm=normalize(mat3(modelMatrix)*n);lp=position;
 gl_Position=projectionMatrix*viewMatrix*vec4(wp,1.);
}`
const cube=new T.BoxGeometry(1,1,1)
export function rig(parent,scale=4){
 const root=new T.Group(),charge={value:0},batch=new Map(),materials=new Map()
 parent.add(root)
 function material(tint,kind){
  const id=tint+':'+kind
  if(!materials.has(id))materials.set(id,shader(v,glsl.station,{extra:{tint:{value:tint},kind:{value:kind},charge,scale:{value:scale}},config:{side:T.FrontSide}}))
  return materials.get(id)
 }
 function mesh(geo,tint=1,kind=0){
  const m=new T.Mesh(geo,material(tint,kind));root.add(m);return m
 }
 function box(x,y,z,w,h,d,tint=1,kind=0,rz=0,rx=0,ry=0){
  const mat=material(tint,kind)
  if(!batch.has(mat))batch.set(mat,[])
  const o=new T.Object3D();o.position.set(x,y,z);o.scale.set(w,h,d);o.rotation.set(rx,ry,rz,'ZXY');o.updateMatrix()
  batch.get(mat).push(o.matrix)
 }
 function flush(){
  for(const [mat,items] of batch){
   const m=new T.InstancedMesh(cube,mat,items.length)
   items.forEach((a,i)=>m.setMatrixAt(i,a));root.add(m)
  }
  batch.clear()
 }
 function ring(r,z,h,w,tint=1,kind=0,n=112){
  const m=mesh(new T.LatheGeometry([[r-w,z-h],[r,z-h],[r,z],[r-w,z],[r-w,z-h]].map(a=>new T.Vector2(...a)),n),tint,kind)
  m.rotation.x=Math.PI/2;return m
 }
 return {root,charge,box,ring,mesh,flush}
}
export const towers=Array.from({length:8},(_,i)=>{let a=i*Math.PI/4+.22;return [3.72*Math.cos(a),3.72*Math.sin(a),2.95,a]})
export function citadel(scene){
 const R=rig(scene,5),{root,box,ring,flush}=R,rand=random()
 // Axial crown, double flanged keel and recessed equatorial dock.
 ring(7.48,.68,1.35,7.46,.24)
 for(let k of [-1,1]){
  for(let i=0;i<5;i++)ring(8.1-i*.77,k>0?.85+i*.302:-.45-i*.302,.405,3.9-i*.7,.76+i*.046,0,64)
  ring(8.23,k>0?.49:-.31,.18,.43,.5,0,64)
 }
 for(let i=0;i<380;i++){
  let a=i*.016534,r=7.5
  box(r*Math.cos(a),r*Math.sin(a),rand()*.5-.25,.03,.025+rand()*.09,.025,rand()*2+.4,i%7?1:2,a)
 }
 for(let i=0;i<32;i++){
  let a=i*Math.PI/16,cs=Math.cos(a),sn=Math.sin(a)
  function radial(r,z,w,h,d,m,k=0){box(r*cs,r*sn,z,w,h,d,m,k,a)}
  radial(6.21,.99,3.44,i%4?.37:.78,.69,.61,0)
  if(!(i%4)){
   radial(7.7,.03,2.12,.68,2.72,.49)
   radial(8.4,.1,.98,.37,3.9,.74)
   radial(8.93,.2,.1,.12,1.8,.77)
   radial(8.99,.17,.04,.05,.44,1.4,2)
  }
  for(let j=0;j<13;j++){
   let r=4.7+rand()*3.28
   radial(r,.97+Math.floor((8.1-r)/.77)*.302,.09+rand()*.51,.09+rand()*.34,.18+rand()*.38,rand()>.5?.83:.46)
  }
 }
 ring(4.62,2.39,.62,.39,1.2);ring(4.48,2.45,.1,.09,.48)
 // Deep stepped interior, with radial load beams.
 for(let i=0;i<13;i++){
  let r=4.26-i*.298,z=.405+1.76*(r/4.26)**2
  ring(r,z,.35,.308,i%3?.52:.87)
  ring(r-.025,z+.03,.055,.042,1.1)
 }
 ring(.65,.46,.5,.24,.45);ring(.43,.33,.2,.43,.19,3)
 for(let i=0;i<64;i++){
  let a=i*Math.PI/32+.22
  for(let j=0;j<4;j++){
   let r=1.12+j*.89
   box(Math.cos(a)*r,Math.sin(a)*r,.58+.098*r*r,1.18,i%4?.034:.12,.113,i%4?.56:1.1,0,a,0,-Math.atan(.196*r))
  }
 }
 for(let [x,y,z,a] of towers){
  const block=(delta,Z,w,h,d,t,k=0)=>box(x+Math.cos(a)*delta,y+Math.sin(a)*delta,Z,w,h,d,t,k,a)
  block(.08,2.16,.61,.52,1.11,.44)
  block(0,2.73,.43,.42,.31,.85)
  for(let i=0;i<8;i++)block(.08,2.14+i*.073,.58,.55,.029,.96)
  block(0,z-.04,.37,.34,.08,.87,3)
  for(let n of [-1,1]){
   box(x-Math.sin(a)*.24*n,y+Math.cos(a)*.24*n,2.83,.49,.09,.59,.5,0,a)
   box(x-Math.sin(a)*.24*n,y+Math.cos(a)*.24*n,3.13,.29,.03,.021,.53,3,a)
  }
 }
 flush();return R
}
export function surface(scene,trench=false){
 const R=rig(scene,trench?1.35:1.9),{box,flush}=R,rand=random(738)
 // Camera flies along -Z. Raised deck modules cast directional shadows on the tangent plane.
 if(!trench){
  const shell=R.mesh(new T.CylinderGeometry(300,300,350,192,1,true),.9)
  shell.rotation.z=Math.PI/2;shell.position.set(0,-300,-32)
 }
 for(let j=0;j<47;j++){
  const z=16-3.4*j
  const altitude=trench?-13:-((z+32)**2)/600
  for(let i=-8;i<=8;i++){
   if(trench&&Math.abs(i)>2)continue
   const x=i*3.8+rand()*.51,h=.18+rand()**4*1.17
   box(x,altitude+h*.5,z,3.65,h+.33,3.25,.67)
   if(rand()>.32){
    box(x,altitude+h+.32,z,2.8*rand()+.32,.45,2.8*rand()+.33,.91)
    for(let k=0;k<3;k++)box(x+.24*k,altitude+h+.63,z,.12,.14,1.29,.55)
   }
   if(rand()<.12)box(x,altitude+h+.27,z+1.63,1.2,.054,.12,2.,1)
  }
  if(!trench){
   for(let sign of [-1,1]){
    if(rand()<.54)continue
    let x=sign*(3.6+rand()*17),h=2+rand()*5
    box(x,altitude+h*.5,z,1.73,h,1.65,.78)
    box(x,altitude+h,z,2.34,1.1,2.1,.49)
    box(x,altitude+h,z+1.07,1.64,.088,.05,1.6,1)
    for(let k of [-1,1])box(x+k*.47,altitude+h+.62,z-1.36,.22,.26,3.8,.82)
    box(x,altitude+h+1.9,z,.117,3.2,.12,.6)
    box(x,altitude+h+3.51,z,.121,.12,.12,3,2)
    const dx=-U.sun.value.x/U.sun.value.y*h
    box(x+dx*.5,altitude+.33,z-.2*h,dx,.08,2.05,1,4,0,0,.33)
   }
  }else for(let sign of [-1,1]){
   for(let l=0;l<7;l++){
    let y=-11+l*3.6,x=sign*(8.5+rand()*.82)
    const t=sign<0?.36:(y<.15*z+7?.51:1.25)
    box(x,y,z,3.5,3.5,3.38,t)
    box(x-sign*1.86,y-.91,z,.7,.33,3.48,.5)
    if(l==1||l==3){
     box(sign*6.23,y,z,.48,1.86,3.4,.16)
     for(let k=0;k<5;k++)box(sign*5.973,y+.39,z+k*.54-1.17,.053,.095,.43,1.7,k%4?1:2)
     box(sign*5.95,y-.44,z,.17,.048,3.2,.73,1)
    }else if(rand()<.47)box(x-sign*1.9,y,z-.32,.97,2.85,.58,.79)
   }
   if(j%3==0)box(sign*5.67,-1,z,.64,24,.75,.54)
  }
 }
 flush();return R
}
