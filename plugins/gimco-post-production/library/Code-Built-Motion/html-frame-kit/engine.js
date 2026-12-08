// html-frame-kit · engine.js — أدوات الصفحة اللي بتترندر فريم فريم (حط <script src="engine.js"> قبل سكربت المشهد)
// كل الحركة دالة في الزمن t (ثواني) جوه window.seek(t)؛ مفيش أنيميشن CSS ولا requestAnimationFrame.
const $=id=>document.getElementById(id);
function bez(x1,y1,x2,y2){return t=>{if(t<=0)return 0;if(t>=1)return 1;let u=t;for(let i=0;i<8;i++){const x=3*(1-u)*(1-u)*u*x1+3*(1-u)*u*u*x2+u*u*u-t;const d=3*(1-u)*(1-u)*x1+6*(1-u)*u*(x2-x1)+3*u*u*(1-x2);if(Math.abs(d)<1e-6)break;u-=x/d;u=Math.min(1,Math.max(0,u));}return 3*(1-u)*(1-u)*u*y1+3*(1-u)*u*u*y2+u*u*u;}}
const E=bez(.22,1,.36,1);      // دخول ناعم (expo-out)
const IO=bez(.65,0,.35,1);     // كاميرا/ستارة in-out
const OV=bez(.2,1.32,.32,1);   // انزلاق بأوفرشوت خفيف
const p=(t,a,b)=>Math.min(1,Math.max(0,(t-a)/(b-a)));
const lerp=(a,b,k)=>a+(b-a)*k, mix=(a,b,k)=>a.map((v,i)=>lerp(v,b[i],k));
const pad=n=>String(n).padStart(3,'0');
const _cache=new Map();
async function im(path){let m=_cache.get(path);if(!m){m=new Image();m.src=path;_cache.set(path,m);if(_cache.size>90)_cache.delete(_cache.keys().next().value)}await m.decode();return m}
// فريم من فولدر فريمات مستخرجة (fr/<name>/001.jpg...) على canvas
async function seq(cid,name,idx,n,ext){idx=Math.min(n,Math.max(1,Math.round(idx)+1));const m=await im(`fr/${name}/${pad(idx)}.${ext||'jpg'}`);const c=$(cid);const x=c.getContext('2d');x.clearRect(0,0,c.width,c.height);x.drawImage(m,0,0,c.width,c.height)}
// دخول نص: Fade + Rise (ممنوع clip على صندوق سطر عربي)
function fr(id,t,t0,dur,dy,o1){dur=dur||.7;const e=E(p(t,t0,t0+dur));const el=$(id);el.style.opacity=(o1==null?1:o1)*p(t,t0,t0+dur*.55);el.style.transform=`translateY(${(dy==null?34:dy)*(1-e)}px)`;return e}
function fout(id,t,t0,dur){const el=$(id);const k=p(t,t0,t0+(dur||.3));if(k>0)el.style.opacity=(parseFloat(el.style.opacity)||0)*(1-k)}
// ستارة من تحت: المشهد الجديد بيطلع والقديم بيتقص (عشان كل الباسات تاخد نفس الماسك)
function curtain(id,t,t0,d,prev){const c=E(p(t,t0,t0+(d||.7)));$(id).style.clipPath=c>=1?'none':`inset(${100*(1-c)}% 0 0 0)`;if(prev)$(prev).style.clipPath=`inset(0 0 ${100*c}% 0)`;return c}
function rect(id,r){const s=$(id).style;s.left=r[0]+'px';s.top=r[1]+'px';s.width=r[2]+'px';s.height=r[3]+'px'}
// النص كبوابة: أعرض نقطة جوه كلمة (مركز أكبر دايرة جوه الحرف) عشان الكاميرا تغوص فيها
function portalPoint(word,font,cx,baseline,W,H){W=W||1080;H=H||1920;const c=document.createElement('canvas');c.width=W;c.height=H;const x=c.getContext('2d');x.font=font;x.textAlign='center';x.direction='rtl';x.fillText(word,cx,baseline);
 const d=x.getImageData(0,0,W,H).data,A=(X,Y)=>(X<0||Y<0||X>=W||Y>=H)?0:d[(Y*W+X)*4+3];let best={r:0,x:cx,y:baseline};
 for(let Y=0;Y<H;Y+=4)for(let X=0;X<W;X+=4){if(A(X,Y)<200)continue;let r=4;o:for(;r<300;r+=4){for(let k=0;k<12;k++){const a=k*Math.PI/6;if(A(Math.round(X+r*Math.cos(a)),Math.round(Y+r*Math.sin(a)))<200)break o}}if(r>best.r)best={x:X,y:Y,r}}
 return best}
// زوم الكاميرا جوه الحرف: s أسّي لحد ما نص قطر الدايرة يعدّي الكادر، وبعدها شيل الـ clip-path
function portalTransform(P,z,zmax){const s=Math.exp(Math.log(zmax||26)*z);const px=P.x+(540-P.x)*z,py=P.y+(960-P.y)*z;return {s,open:P.r*s>1150,tr:`translate(${px} ${py}) scale(${s}) translate(${-P.x} ${-P.y})`}}
// كت-أوتس بتتزحلق على خط أرض واحد، وخط بلون البراند بيسحب الواحد للتاني
// figs=[{id,w}] · steps=[أوقات الانتقال] · lineIds=['ln0',...] · SP=المسافة بين المراكز
function slideFigures(t,figs,steps,lineIds,SP,enterT){let cur=0;for(const s0 of steps)cur+=OV(p(t,s0,s0+.78));const ent=E(p(t,enterT-.05,enterT+.6));const off=cur*SP-(1-ent)*SP;const cx=k=>540-k*SP+off;
 figs.forEach((f,k)=>{const x=cx(k)-f.w/2,el=$(f.id);el.style.left=x+'px';el.style.display=(x<1090&&x+f.w>-10)?'block':'none'});
 lineIds.forEach((lid,k)=>{const xr=cx(k)-figs[k].w/2-26,xl=cx(k+1)+figs[k+1].w/2+26,g=E(p(t,steps[k]-.2,steps[k]+.4)),L=(xr-xl)*g,l=$(lid);l.style.left=(xr-L)+'px';l.style.width=Math.max(0,L)+'px'})}
// للصفحة: window.DUR = المدة، window.seek = async t=>{...}، window.ready = Promise (خطوط + صور)
// أوضاع الباسات بالـ class على body: full | clean (من غير .tx) | text (.tx بس، خلفية شفافة) | matte (#cutout بس)
