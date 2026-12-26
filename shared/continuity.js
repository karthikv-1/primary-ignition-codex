import * as T from '/vendor/three/build/three.module.min.js'
export {T}
export const seed=11771
export function random(x=seed){return ()=>((x=Math.imul(1664525,x)+1013904223>>>0)/4294967296)}
const load=async file=>(await fetch('/shared/glsl/'+file+'.glsl')).text()
const [common,post,station,planet,fx]=await Promise.all(['common','post','station','planet','fx'].map(load))
export const glsl={station,planet,fx}
const field=await new T.TextureLoader().loadAsync('/.cache/field.png')
field.wrapS=field.wrapT=T.RepeatWrapping
const uniform=v=>({value:v})
export const U={sun:uniform(new T.Vector3(-.78,.57,.27).normalize()),frame:uniform(0),time:uniform(0),local:uniform(0),phase:uniform(0),field:uniform(field),aspect:uniform(1),res:uniform(new T.Vector2()),fade:uniform(1),exposure:uniform(1.14)}
export function shader(vertexShader,frag,opts={}){
 return new T.ShaderMaterial({uniforms:{...U,...opts.extra},vertexShader,fragmentShader:common+'\n'+frag,...opts.config})
}
const vert='varying vec2 uv0;void main(){uv0=uv;gl_Position=vec4(position.xy,0.999999,1.);}'
export function screen(scene,frag,extra={},order=-100){
 const m=shader(vert,'varying vec2 uv0;\n'+frag,{extra,config:{depthTest:false,depthWrite:false,transparent:order>0}})
 const obj=new T.Mesh(new T.PlaneGeometry(2,2),m)
 obj.frustumCulled=false;obj.renderOrder=order;scene.add(obj)
 return m
}
export function studio(w,h){
 const r=new T.WebGLRenderer({preserveDrawingBuffer:true,antialias:false,powerPreference:'high-performance'})
 r.setSize(w,h);document.body.appendChild(r.domElement)
 // Cache the invariant celestial sphere once, including overscan for the global drift.
 const cosmos=new T.Scene(),still=new T.Camera()
 const dome=new T.WebGLRenderTarget(Math.ceil(1.2*w),Math.ceil(1.2*h),{type:T.HalfFloatType,depthBuffer:false})
 U.skyMap=uniform(dome.texture)
 U.aspect.value=w/h;U.res.value.set(w,h)
 screen(cosmos,planet.slice(0,planet.indexOf('vec2 warp'))+'void main(){gl_FragColor=vec4(stars((uv0-.5)*vec2(aspect,1.)*1.2+vec2(.18,.03)),1.);}')
 r.setRenderTarget(dome);r.render(cosmos,still);r.setRenderTarget(null)
 const target=new T.WebGLRenderTarget(w,h,{type:T.HalfFloatType,generateMipmaps:true,minFilter:T.LinearMipmapNearestFilter})
 U.aspect.value=w/h;U.res.value.set(w,h)
 const finish=new T.Scene(),ortho=new T.Camera()
 screen(finish,post.replace('varying vec2 uv0;',''),{hdr:uniform(target.texture)})
 const sunCam=new T.OrthographicCamera(-65,65,30,-30,.1,160)
 const center=new T.Vector3(0,0,-40)
 sunCam.position.copy(center).addScaledVector(U.sun.value,85);sunCam.lookAt(center);sunCam.updateMatrixWorld()
 const shadow=new T.WebGLRenderTarget(2048,1024)
 shadow.depthTexture=new T.DepthTexture(2048,1024)
 U.sunSpace=uniform(new T.Matrix4().multiplyMatrices(sunCam.projectionMatrix,sunCam.matrixWorldInverse))
 U.shadowMap0=uniform(shadow.depthTexture);U.deck=uniform(0);U.metal=uniform(1)
 const depth=new T.MeshBasicMaterial({colorWrite:false})
 let last
 return {r,draw(scene,camera,c){
   Object.assign(U.time,{value:c.t});U.local.value=c.s;U.phase.value=c.u;U.frame.value=c.f
   U.deck.value=+(c.id==='02'||c.id==='03')
   U.metal.value=({'06c':.13,'06b':.42,'07':.57,'10':.27,'02':.74,'03':.7})[c.id]??1
   if(last!==scene&&U.deck.value){
    scene.overrideMaterial=depth
    r.setRenderTarget(shadow);r.render(scene,sunCam);scene.overrideMaterial=null
   }
   last=scene
   r.setRenderTarget(target);r.render(scene,camera);r.setRenderTarget(null);r.render(finish,ortho)
 }}
}
