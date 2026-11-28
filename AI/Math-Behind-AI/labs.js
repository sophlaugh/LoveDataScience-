"use strict";
const $=id=>document.getElementById(id);
const val=id=>Number($(id).value);
const fmt=x=>Number.isFinite(x)?x.toFixed(3):"diverged";
function bind(ids,fn){ids.forEach(id=>$(id).addEventListener("input",fn));fn();}
bind(["score","threshold"],()=>{const z=val("score"),t=val("threshold"),p=1/(1+Math.exp(-z));$("class-out").textContent="z = "+fmt(z)+"; p = "+fmt(p)+"; threshold = "+fmt(t)+"; class = "+Number(p>=t);});
bind(["weight","feature","bias"],()=>{const w=val("weight"),x=val("feature"),b=val("bias"),z=w*x+b;$("grad-out").textContent="z = "+fmt(z)+"; L = "+fmt(z*z)+"; ∂L/∂w = "+fmt(2*z*x)+"; ∂L/∂x = "+fmt(2*z*w)+"; ∂L/∂b = "+fmt(2*z);});
bind(["querypos"],()=>{const words=["I","love","data","science"],q=val("querypos"),s=[.2,.6,1,-.3],a=s.map((x,i)=>i<=q?Math.exp(x):0),sum=a.reduce((a,b)=>a+b);$("att-out").textContent="Query: "+words[q]+" — "+a.map((x,i)=>words[i]+": "+(i>q?"masked":fmt(x/sum))).join(" | ");});
const c=$("paths"),ctx=c.getContext("2d"),W=c.width,H=c.height;
function xy(x,y){return [(x+4)*W/8,(3-y)*H/6];}
bind(["lr"],()=>{const lr=val("lr");ctx.clearRect(0,0,W,H);ctx.strokeStyle="#385064";
for(let x=-4;x<=4;x++) {ctx.beginPath();ctx.moveTo(...xy(x,-3));ctx.lineTo(...xy(x,3));ctx.stroke();}
for(let y=-3;y<=3;y++) {ctx.beginPath();ctx.moveTo(...xy(-4,y));ctx.lineTo(...xy(4,y));ctx.stroke();}
const stats=[];
for(const [method,color] of [["GD","#ffca7b"],["Momentum","#baa5ff"],["Adam","#59dfd6"]]){
let p=[3.5,2.4],m=[0,0],v=[0,0];ctx.strokeStyle=color;ctx.lineWidth=2;ctx.beginPath();ctx.moveTo(...xy(...p));
for(let t=1;t<=100;t++){const g=[p[0],12*p[1]];p=p.map((x,i)=>{if(method==="GD")return x-lr*g[i];m[i]=.9*m[i]+.1*g[i];if(method==="Momentum")return x-lr*m[i];v[i]=.999*v[i]+.001*g[i]*g[i];return x-lr*(m[i]/(1-.9**t))/(Math.sqrt(v[i]/(1-.999**t))+1e-8);});ctx.lineTo(...xy(...p));}ctx.stroke();stats.push(method+": "+fmt(.5*(p[0]**2+12*p[1]**2)));}
$("paths-out").textContent="η = "+fmt(lr)+"; final losses: "+stats.join(" | ");});
let seed=123;function rng(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return (seed+.5)/4294967296;}
function gaussian(){return Math.sqrt(-2*Math.log(rng()))*Math.cos(2*Math.PI*rng());}
const pts=Array.from({length:400},(_,i)=>{const t=i*2*Math.PI/400;return [16*Math.sin(t)**3/12,(13*Math.cos(t)-5*Math.cos(2*t)-2*Math.cos(3*t)-Math.cos(4*t))/12,gaussian(),gaussian()];});
bind(["noise"],()=>{const a=val("noise"),c=$("cloud"),g=c.getContext("2d");g.clearRect(0,0,c.width,c.height);g.fillStyle="#ff729c";for(const [x,y,u,v] of pts){const X=Math.sqrt(a)*x+Math.sqrt(1-a)*u,Y=Math.sqrt(a)*y+Math.sqrt(1-a)*v;g.beginPath();g.arc(c.width/2+X*59,c.height/2-Y*59,2,0,2*Math.PI);g.fill();}$("noise-out").textContent="ᾱ = "+fmt(a)+"; noise scale = "+fmt(Math.sqrt(1-a));});
