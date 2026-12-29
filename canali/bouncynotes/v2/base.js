// parti comuni alle scene
import * as THREE from 'three';
export const W=720,H=1280,TL=await (await fetch('/out/timeline.json')).json();
export const rng=s=>()=>(s=(s*16807)%2147483647)/2147483647;
export const canv=(w,h,fn)=>{const c=document.createElement('canvas');c.width=w;c.height=h;fn(c.getContext('2d'));const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;return t;};
export const glow=canv(128,128,g=>{const q=g.createRadialGradient(64,64,0,64,64,64);q.addColorStop(0,'rgba(255,255,255,1)');q.addColorStop(.3,'rgba(255,255,255,.35)');q.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=q;g.fillRect(0,0,128,128);});
export const ADD={transparent:true,blending:THREE.AdditiveBlending,depthWrite:false};
export function setup(exp=1){const r=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r.setSize(W,H);r.toneMapping=THREE.ACESFilmicToneMapping;r.toneMappingExposure=exp;document.body.prepend(r.domElement);return r;}
export const S=TL.segments,PL=TL.platforms,last=TL.notes.length-1,tl=TL.notes[last].t;
export function at(t){ if(t<S[0].t1)return [PL[0].x,S[0].y0-.5*S[0].g*t*t,PL[0].z]; if(t>=tl)return [PL[last].x,PL[last].top+TL.R,PL[last].z];
  let a=1,b=S.length-1;while(a<b){const m=(a+b)>>1;if(S[m].t1<=t)a=m+1;else b=m;} const s=S[a],u=t-s.t0,f=u/(s.t1-s.t0),A=PL[a-1],B=PL[a];return [A.x+(B.x-A.x)*f,s.y0+s.vy*u-.5*s.g*u*u,A.z+(B.z-A.z)*f];}
export const squash=t=>{let q=0;for(const n of TL.notes){const d=t-n.t;if(d>-.04&&d<.1)q=Math.max(q,Math.exp(-((d-.008)**2)/.0007));}return q;};
export const ss=x=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x);};
export function smooth(t,n=16,k=110){let c=[0,0,0],w=0;for(let i=-n;i<=n;i++){const q=at(Math.max(0,Math.min(tl,t+i*.05))),g=Math.exp(-i*i/k);for(let j=0;j<3;j++)c[j]+=q[j]*g;w+=g;}return c.map(v=>v/w);}
export const ramp=cs=>{const s=cs.map(c=>new THREE.Color(c));return p=>{const u=p*(s.length-1),i=Math.min(s.length-2,Math.floor(u));return s[i].clone().lerp(s[i+1],u-i);};};
const hook=document.getElementById('hook');hook.innerHTML=TL.hook;
export const showHook=t=>{hook.style.opacity=t<2.7?Math.min(1,.4+t/.2):Math.max(0,1-(t-2.7)/.3);};
export const ready=()=>{window.TL_DURATION=TL.duration;window.HOOK_END=3.05;window.READY=true;};
