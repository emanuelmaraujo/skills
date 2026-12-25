/* Letters that act. Load after the file glyphs.py writes. Width is animated per letter and any point can be moved before it is drawn. */
const Tipo=(()=>{const L=LETRAS,CAP=L.cap||1400,lerp=(a,b,u)=>a+(b-a)*u;
 const glyph=(ch,w=1)=>{const g=L.g[ch];w=Math.max(0,Math.min(L.stops.length-1,w));const a=Math.min(L.stops.length-2,Math.floor(w)),u=w-a;
  return {adv:lerp(g.adv[a],g.adv[a+1],u),cs:g.c[a].map((c,k)=>c.map((p,i)=>{const q=g.c[a+1][k][i];return[lerp(p[0],q[0],u),lerp(p[1],q[1],u)]}))}};
 /* Tipo.word('TRIGO',{cap}) returns [{ch,x,adv,path}] with .width. cap: capital height in px. w(i): width stop, 0 to last. warp(x,y,i,lx,adv): returns the moved point; x runs along the word, negative y is up. slot(i): a gap in px instead of the letter. shape(i,ch): a glyph of your own, such as Tipo.morph('G','S',u) */
 const word=(str,{cap=200,w=()=>1,gap=0,warp,slot,shape})=>{const k=cap/CAP,out=[];let x=0;
  [...str].forEach((ch,i)=>{if(ch===' '){x+=cap*.45;return}
   const s=slot&&slot(i);if(s){out.push({i,ch,x,adv:s,path:null});x+=s+gap;return}
   const g=shape?shape(i,ch):glyph(ch,w(i)),adv=g.adv*k,p=new Path2D();
   for(const c of g.cs){c.forEach((q,j)=>{let a=[x+q[0]*k,q[1]*k];if(warp)a=warp(a[0],a[1],i,q[0]*k,adv);j?p.lineTo(a[0],a[1]):p.moveTo(a[0],a[1])});p.closePath()}
   out.push({i,ch,x,adv,path:p});x+=adv+gap});out.width=x-gap;return out};
 /* One letter becomes another: outer contours get the same number of points, matched from the top left; counters are born and die at their own centre. */
 const area=c=>{let s=0;c.forEach((p,i)=>{const q=c[(i+1)%c.length];s+=p[0]*q[1]-q[0]*p[1]});return s/2};
 const even=(c,n)=>{const d=[0];for(let i=0;i<c.length;i++){const p=c[i],q=c[(i+1)%c.length];d.push(d[i]+Math.hypot(q[0]-p[0],q[1]-p[1]))}
  const T=d[c.length],o=[];let j=0;let s0=0,best=1e9;c.forEach((p,i)=>{const v=p[0]+p[1]*1.0;if(v<best){best=v;s0=d[i]}});
  for(let i=0;i<n;i++){let s=(s0+T*i/n)%T;j=0;while(d[j+1]<s)j++;const u=(s-d[j])/(d[j+1]-d[j]||1),p=c[j],q=c[(j+1)%c.length];o.push([lerp(p[0],q[0],u),lerp(p[1],q[1],u)])}return o};
 const morph=(A,B,u,w=1)=>{const a=glyph(A,w),b=glyph(B,w);if(u<=0)return a;if(u>=1)return b;const split=g=>{const s=[...g.cs].sort((x,y)=>Math.abs(area(y))-Math.abs(area(x)));return[s[0],s.slice(1)]};
  const [ao,ah]=split(a),[bo,bh]=split(b),n=160,p=even(ao,n),q=even(bo,n),cs=[p.map((v,i)=>[lerp(v[0],q[i][0],u),lerp(v[1],q[i][1],u)])];
  const small=(c,v)=>{const m=c.reduce((s,p)=>[s[0]+p[0]/c.length,s[1]+p[1]/c.length],[0,0]);return c.map(p=>[lerp(m[0],p[0],v),lerp(m[1],p[1],v)])};
  if(u<.4)ah.forEach(c=>cs.push(small(c,1-u/.4)));if(u>.6)bh.forEach(c=>cs.push(small(c,(u-.6)/.4)));
  return{adv:lerp(a.adv,b.adv,u),cs}};
 return{glyph,word,morph,CAP}})();
