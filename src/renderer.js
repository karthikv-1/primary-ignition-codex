import {camera} from './camera.js';
const canvas=document.querySelector('canvas'), W=canvas.width=+location.search.slice(1)||640,H=canvas.height=W*804/1920;
const gl=canvas.getContext('webgl2',{alpha:false,antialias:false,preserveDrawingBuffer:true});
if(!gl.getExtension('EXT_color_buffer_float')) throw Error('Missing float target');
const vtx=`#version 300 es
out vec2 uv;
void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2.-1.,0.,1.);}`;
function compile(type,src){
  const s=gl.createShader(type);
  gl.shaderSource(s,src);gl.compileShader(s);
  if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));
  return s;
}
const vertex=compile(gl.VERTEX_SHADER,vtx);
function program(src){
  const p=gl.createProgram();
  gl.attachShader(p,vertex);gl.attachShader(p,compile(gl.FRAGMENT_SHADER,src));gl.linkProgram(p);
  if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p));
  gl.useProgram(p);
  ['fields','noiseTex','hull','hdr','bright','bloom'].forEach((n,i)=>gl.uniform1i(gl.getUniformLocation(p,n),i));
  return p;
}
function texture(i,mip){
  const t=gl.TEXTURE_2D;
  gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(t,gl.createTexture());
  gl.texParameteri(t,gl.TEXTURE_MIN_FILTER,mip?gl.LINEAR_MIPMAP_LINEAR:gl.LINEAR);
  if(!mip)for(const wrap of [gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(t,wrap,gl.CLAMP_TO_EDGE);
  return t;
}
await Promise.all(['fields','noise','hull'].map(async(n,i)=>{
  const im=await createImageBitmap(await (await fetch('/.cache/'+n+'.png')).blob(),{premultiplyAlpha:'none',colorSpaceConversion:'none'});
  const t=texture(i,true);
  gl.texImage2D(t,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,im);
  gl.generateMipmap(t);im.close();
}));
function target(unit,s){
  const t=texture(unit,false),f=gl.createFramebuffer();
  gl.texImage2D(t,0,gl.RGBA16F,W/s,H/s,0,gl.RGBA,gl.HALF_FLOAT,null);
  gl.bindFramebuffer(gl.FRAMEBUFFER,f);
  gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,t,gl.getParameter(gl.TEXTURE_BINDING_2D),0);
  if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error('Incomplete framebuffer');
  return f;
}
const linear=target(3,1),vertical=target(4,2),horizontal=target(5,2);
const [scene,post]=await Promise.all(['scene','post'].map(n=>fetch('shaders/'+n+'.frag.glsl').then(r=>r.text())));
const variant=(src,flag)=>program(src.replace('//VARIANT','#define '+flag));
const passes=['VERTICAL','HORIZONTAL','FINAL'].map(s=>variant(post,s)),programs={};
const buffer=new Uint8Array(W*H*4);
window.renderFrame=frame=>{
  const {shot,...params}=camera(frame), shader=programs[shot]??=variant(scene,shot);
  function run(p,out,s){
    gl.useProgram(p);gl.bindFramebuffer(gl.FRAMEBUFFER,out);gl.viewport(0,0,W/s,H/s);
    for(const [k,v] of Object.entries({res:[W,H],frame,...params})){
      const u=gl.getUniformLocation(p,k);
      if(u!==null)typeof v==='number'?gl.uniform1f(u,v):gl['uniform'+v.length+'fv'](u,v);
    }
    gl.drawArrays(gl.TRIANGLES,0,3);
  }
  run(shader,linear,1);run(passes[0],vertical,2);run(passes[1],horizontal,2);run(passes[2],null,1);
  gl.readPixels(0,0,W,H,gl.RGBA,gl.UNSIGNED_BYTE,buffer);
  if(gl.getError())throw Error('WebGL failure');
  return buffer;
};
window.sendFrame=async frame=>{
  let pixels=window.renderFrame(frame);
  if(!(await fetch('/pixels',{method:'POST',body:pixels})).ok)throw Error('Broken pipe');
};
