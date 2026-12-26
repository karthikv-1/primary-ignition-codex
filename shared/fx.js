import {T,random,shader,screen} from './continuity.js'
import {towers} from './station.js'
import {ramp,ignition} from './timeline.js'
export function convergence(scene){
 const focus=new T.Vector3(0,0,6.9)
 const rays=[...towers.map(([x,y,z])=>[new T.Vector3(x,y,z),focus]),[focus,new T.Vector3(0,0,46)]]
 const beams=rays.map(([start,end],i)=>{
   const m=shader(`varying vec2 q;
   void main(){q=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
   `varying vec2 q;
   void main(){
    float d=abs(q.y-.5)*2.;
    float core=bell(d*13.);
    float power=bell(d*5.)*3.1+bell(d*1.98)*.49;
    gl_FragColor=vec4((plasma*power+vec3(.9,1.,.9)*core*9.)*(.8+.28*turbulence(vec2(q.x*4.-time*6.,time))),1.);
   }`,{config:{side:T.DoubleSide,depthWrite:false,transparent:true,blending:T.AdditiveBlending}})
   const o=new T.Mesh(new T.PlaneGeometry(1,1),m);scene.add(o)
   const dir=end.clone().sub(start),x=dir.clone().normalize()
   return (t,camera)=>{
    let k=ramp(i<8?0:.17,i<8?.16:.32,t-ignition)
    o.visible=k>0
    const y=camera.position.clone().sub(start).cross(x).normalize()
    o.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(x,y,x.clone().cross(y)))
    o.position.copy(start).addScaledVector(dir,.5*k);o.scale.set(dir.length()*k,i<8?.61:1.67,1)
   }
 })
 const gem=new T.Mesh(new T.OctahedronGeometry(.33),new T.MeshBasicMaterial({color:new T.Color(14,32,19)}))
 scene.add(gem);gem.position.copy(focus)
 return (c,cam)=>{beams.forEach(fn=>fn(c.t,cam));gem.visible=c.t>=ignition+.12;gem.rotation.z=c.t*4;gem.scale.setScalar(1+2*Math.exp(-Math.abs(c.t-ignition-.19)*13))}
}
export function debris(scene,aftermath=false){
 const rand=random(478)
 const geo=new T.IcosahedronGeometry(1,aftermath?2:0)
 const attr=geo.attributes.position
 for(let i=0;i<attr.count;i++){
   const v=new T.Vector3().fromBufferAttribute(attr,i)
   v.multiplyScalar(.89+.24*Math.sin(v.x*9+Math.sin(v.z*7))*Math.cos(v.y*11))
   attr.setXYZ(i,...v.toArray())
 }
 geo.computeVertexNormals()
 const mat=shader(`
 varying vec3 n,p;
 void main(){n=mat3(instanceMatrix)*normal;p=position;
 gl_Position=projectionMatrix*modelViewMatrix*instanceMatrix*vec4(position,1.);}`,
 `varying vec3 n,p;uniform float cold;
 void main(){
 vec3 N=normalize(n);
 vec2 uv=p.xy*.217+p.z*.115;
 vec3 f=texture2D(field,uv+.022*texture2D(field,uv*1.7).rg).rgb;
 float lit=max(0.,dot(N,sun));
 float cool=exp(-local*.082);
 float ember=(exp(-f.b*34.)+.17*pow(f.r,5.))*pow(f.g,2.)*cool;
 vec3 rock=vec3(.17,.2,.24)*(.16+f.r)*(.05+lit*1.32)*(.5+f.g);
 gl_FragColor=vec4(rock+heat(ember*4.+(1.-cold)*(.23+f.g)*cool),1.);
 }`,{extra:{cold:{value:+aftermath}}})
 const count=aftermath?128:2150
 const debris=new T.InstancedMesh(geo,mat,count),o=new T.Object3D()
 scene.add(debris);debris.frustumCulled=false
 const bodies=Array.from({length:count},(_,i)=>{
  let a=rand()*Math.PI*2,s=.08+rand()**2*1.2
  return {x:rand()*28-14,y:rand()*13-6.5,z:rand()*14+1,a,s,dx:s*Math.cos(a),dy:s*Math.sin(a),dz:rand()*1.2,r:aftermath?.033+rand()**6*.6:.01+rand()**8*.145}
 })
 // Dense fine ejecta rendered as additive point sprites.
 const dust=new T.BufferGeometry(),n=aftermath?2100:85000,points=new Float32Array(n*3)
 for(let i=0;i<n;i++){
  let a=rand()*Math.PI*2,s=rand()**1.6*1.48
  points.set(aftermath?[rand()*42-21,rand()*18-9,rand()*19]:[s*Math.cos(a),s*Math.sin(a)*(i%3?.94:.23),rand()*1.65],i*3)
 }
 dust.setAttribute('position',new T.BufferAttribute(points,3))
 const sparks=new T.Points(dust,shader(`
 uniform float local,cold;uniform vec2 res;varying float h;
 void main(){vec3 p=position;
 h=fract(p.z*692.24);
 if(cold<.5){p*=max(0.,local-.89);p.xy+=vec2(.01,.06)*p.x;}
 else p.x-=local*.076;
 vec4 q=modelViewMatrix*vec4(p,1.);
 gl_Position=projectionMatrix*q;
 gl_PointSize=min(6.,res.y*(.019+.043*h)/max(1.,-q.z));}`,
 `varying float h;uniform float cold;
 void main(){float b=bell(length(gl_PointCoord-.5)*3.);
 gl_FragColor=vec4(mix(vec3(1.,.34,.08),vec3(.39,.57,.78),cold)*h*h*b*(cold>.5?.49:1.85*exp(-local*.12)),1.);}`,
 {extra:{cold:{value:+aftermath}},config:{blending:T.AdditiveBlending,transparent:true,depthWrite:false}}))
 scene.add(sparks);sparks.frustumCulled=false
 return c=>{
  const t=c.s
  sparks.visible=debris.visible=aftermath||t>1.26
  for(let i=0;i<count;i++){
   const b=bodies[i]
   if(aftermath)o.position.set(b.x-t*b.s*.18,b.y+.035*t,b.z+.115*t)
   else o.position.set(b.dx*(t-.72),b.dy*(t-.72),b.dz*(t-.72))
   o.rotation.set(b.a+t*b.s*.32,t*.22+b.z,t*.12)
   o.scale.set(b.r,b.r*.82,b.r*1.44);o.updateMatrix();debris.setMatrixAt(i,o.matrix)
  }
  debris.instanceMatrix.needsUpdate=true
 }
}
