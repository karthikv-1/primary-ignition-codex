export default (scene,cam,sky)=>c=>{
 const j=Math.exp(-c.s*2)*.019+.004*c.u
 sky(c,.188-.116*c.u+Math.sin(c.f*2.3)*j,-.021+j*Math.sin(c.f*3.6),.469+.131*c.u,.01+c.s)
}
