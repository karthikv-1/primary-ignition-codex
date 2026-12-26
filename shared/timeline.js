export const shots=[
 ['01',0,184,'Eclipse'],['02',288,431,'Hull skim'],['03',576,770,'Equatorial trench'],
 ['04',864,1136,'Collector crown'],['05',1200,1413,'Ignition shaft'],
 ['06a',1488,1574,'Target lock'],['06b',1596,1681,'Emitter surge'],['06c',1704,1803,'Final approach'],
 ['07',1824,1964,'Primary ignition'],['08',2064,2274,'Crust failure'],
 ['09',2352,2463,'Planar shock'],['10',2688,2841,'Afterimage']
].map(([id,start,hero,title],i)=>({id,start,hero,title,i}))
export const frames=3360,fps=24,ignition=79
shots.forEach((s,i)=>s.end=shots[i+1]?.start??frames)
export function clock(f){
 const shot=shots.find(s=>f<s.end)
 return {...shot,f,t:f/fps,s:(f-shot.start)/fps,u:(f-shot.start)/(shot.end-shot.start)}
}
export const mix=(a,b=a,k)=>a+(b-a)*k
export function ramp(a,b,x){const k=Math.min(1,Math.max(0,(x-a)/(b-a)));return k*k*(3-2*k)}
// Linear drift remains live on both sides of a cut. Roll is in camera space.
export function track(camera,u,a,b,c,d,roll=0,fov=42){
 camera.position.set(...a.map((v,i)=>mix(v,b[i],u)))
 camera.up.set(0,1,0)
 camera.lookAt(...c.map((v,i)=>mix(v,d[i],u)))
 camera.rotateZ(roll); camera.fov=fov; camera.updateProjectionMatrix()
}
