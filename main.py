import base64
import json
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Food Bird", page_icon="🐦", layout="centered")

ASSET_DIR = Path(__file__).parent / "assets"

def image_data(filename):
    path = ASSET_DIR / filename
    if not path.exists():
        return ""
    suffix = path.suffix.lower()
    mime = "image/png" if suffix == ".png" else "image/jpeg"
    return "data:" + mime + ";base64," + base64.b64encode(path.read_bytes()).decode("ascii")

images = {
    "bird1": image_data("bird_1.png"),
    "bird2": image_data("bird_2.png"),
    "apple": image_data("apple_transparent.png"),
    "banana": image_data("banana_transparent.png"),
    "grapes": image_data("grapes_transparent.png"),
    "broccoli": image_data("broccoli_transparent.png"),
}

missing = [name for name, data in images.items() if not data]
if missing:
    st.error("Missing image assets: " + ", ".join(missing))
    st.stop()

st.markdown(
    """
    <style>
      .block-container {max-width: 900px; padding-top: 1.2rem; padding-bottom: 1rem;}
      [data-testid="stHeader"] {background: transparent;}
      iframe {border: 0;}
    </style>
    """,
    unsafe_allow_html=True,
)
st.title("🐦 Food Bird")
st.caption("A flying and food-collecting adventure. Click the game or press SPACE to flap.")

game_html = r"""
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
*{box-sizing:border-box}
html,body{margin:0;padding:0;background:transparent;font-family:Arial,sans-serif}
.wrap{width:100%;display:flex;justify-content:center}
canvas{width:min(100%,800px);height:auto;display:block;border-radius:14px;outline:none;touch-action:manipulation;box-shadow:0 5px 22px rgba(0,0,0,.18)}
.hint{text-align:center;color:#526273;font-size:13px;margin:8px 0 0}
</style>
</head>
<body>
<div class="wrap"><canvas id="game" width="800" height="600" tabindex="0"></canvas></div>
<div class="hint">SPACE / ↑ / click / tap: flap &nbsp; • &nbsp; ESC or P: pause</div>
<script>
const IMAGES = __IMAGES__;
const W=800,H=600,GROUND=45,PIPE_W=75,PIPE_GAP=190,PIPE_SPEED=3;
const canvas=document.getElementById('game'),ctx=canvas.getContext('2d');
const imgs={};
for(const [k,src] of Object.entries(IMAGES)){imgs[k]=new Image();imgs[k].src=src;}
const foodNames=['apple','grapes','banana','broccoli'];
const effects={apple:-6,grapes:-3,banana:6,broccoli:3};
let birdY=280,vel=0,score=0,best=Number(localStorage.getItem('foodBirdBest')||0);
let pipes=[],foods=[],shields=[],started=false,paused=false,over=false,shield=false;
let frame=0,spawn=0,bg=0,screen='intro',last=0;
const birdX=150,gravity=.35;
function rand(a,b){return Math.floor(Math.random()*(b-a+1))+a}
function reset(){birdY=280;vel=0;score=0;pipes=[];foods=[];shields=[];started=false;paused=false;over=false;shield=false;spawn=0;frame=0;bg=0;screen='intro';makePipe();}
function makePipe(){
 const center=rand(210,390),top=center-PIPE_GAP/2,bottom=center+PIPE_GAP/2;
 pipes.push({x:W,top,bottom,passed:false,shieldBroken:false});
 makeFood();
 if(Math.random()<.35)makeShield();
}
// Food is spawned beyond the pipe pair, not in the pipe gap.
// Its vertical position is independent, so the player can choose to collect or avoid it.
function makeFood(){
 const type=foodNames[rand(0,foodNames.length-1)];
 foods.push({x:W+PIPE_W+70,y:rand(75,470),type});
}
function makeShield(){shields.push({x:W+PIPE_W+150,y:rand(75,470)});}
function flap(){if(screen==='intro'){started=true;screen='playing';}if(screen==='playing'&&!paused&&!over)vel=-4.5;}
function togglePause(){if(screen==='playing'&&!over)paused=!paused;}
function rounded(x,y,w,h,r,fill,stroke){ctx.beginPath();ctx.roundRect(x,y,w,h,r);ctx.fillStyle=fill;ctx.fill();if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=2;ctx.stroke();}}
function background(){
 const g=ctx.createLinearGradient(0,0,0,H);g.addColorStop(0,'#41a5eb');g.addColorStop(1,'#afe1fa');ctx.fillStyle=g;ctx.fillRect(0,0,W,H);
 for(let i=0;i<5;i++){let x=(i*210-bg*.35)%(W+150);let y=75+(i%3)*65;ctx.fillStyle='rgba(255,255,255,.9)';ctx.beginPath();ctx.arc(x,y,20,0,Math.PI*2);ctx.arc(x+25,y-8,25,0,Math.PI*2);ctx.arc(x+55,y,20,0,Math.PI*2);ctx.fill();ctx.fillRect(x-5,y,65,15);}
 ctx.fillStyle='#7db9cd';ctx.beginPath();ctx.moveTo(0,380);ctx.lineTo(130,220);ctx.lineTo(260,380);ctx.lineTo(390,245);ctx.lineTo(560,390);ctx.lineTo(700,250);ctx.lineTo(850,390);ctx.lineTo(850,600);ctx.lineTo(0,600);ctx.fill();
 ctx.fillStyle='#64b969';ctx.beginPath();ctx.ellipse(180,490,330,150,0,0,Math.PI*2);ctx.ellipse(620,500,350,150,0,0,Math.PI*2);ctx.fill();
 ctx.fillStyle='#5abe46';ctx.fillRect(0,H-GROUND,W,GROUND);ctx.fillStyle='#916437';ctx.fillRect(0,H-15,W,15);
 for(let i=0;i<35;i++){let x=(i*27-bg*2)%W;ctx.strokeStyle='#2d8c32';ctx.beginPath();ctx.moveTo(x,H-GROUND);ctx.lineTo(x-4,H-GROUND-8);ctx.stroke();}
}
function pipePart(x,y,w,h,top){
 if(h<=0)return;
 ctx.fillStyle='#23913a';ctx.fillRect(x,y,w,h);ctx.fillStyle='#145f28';ctx.fillRect(x+w-12,y,12,h);ctx.fillStyle='#64d75f';ctx.fillRect(x+9,y,8,h);
 ctx.strokeStyle='#2d7d32';for(let yy=y+35;yy<y+h;yy+=65){ctx.beginPath();ctx.moveTo(x+25,yy);ctx.lineTo(x+w-17,yy);ctx.stroke();}
 let cy=top?y+h-20:y;ctx.fillStyle='#19732d';ctx.fillRect(x-7,cy,w+14,22);ctx.fillStyle='#50be4b';ctx.fillRect(x-4,cy+3,w+8,5);
}
function drawPipes(){for(const p of pipes){pipePart(p.x,0,PIPE_W,p.top,true);pipePart(p.x,p.bottom,PIPE_W,H-p.bottom-GROUND,false);}}
function drawSprite(key,x,y,w,h){let im=imgs[key];if(im&&im.complete&&im.naturalWidth)ctx.drawImage(im,x,y,w,h);}
function drawShield(x,y,size){ctx.beginPath();ctx.moveTo(x+size/2,y);ctx.lineTo(x+size-3,y+9);ctx.lineTo(x+size-7,y+size-12);ctx.lineTo(x+size/2,y+size);ctx.lineTo(x+7,y+size-12);ctx.lineTo(x+3,y+9);ctx.closePath();ctx.fillStyle='#1e82d2';ctx.fill();ctx.strokeStyle='#5adcff';ctx.lineWidth=3;ctx.stroke();ctx.strokeStyle='white';ctx.lineWidth=2;ctx.beginPath();ctx.moveTo(x+size/2,y+9);ctx.lineTo(x+size/2,y+size-12);ctx.moveTo(x+11,y+16);ctx.lineTo(x+size-11,y+16);ctx.stroke();}
function drawItems(){for(const f of foods)drawSprite(f.type,f.x,f.y,48,48);for(const s of shields)drawShield(s.x,s.y,42);}
function drawBird(){drawSprite(Math.floor(frame/10)%2?'bird2':'bird1',birdX,birdY,64,64);if(shield){ctx.beginPath();ctx.arc(birdX+32,birdY+32,39,0,Math.PI*2);ctx.strokeStyle='#5adcff';ctx.lineWidth=3;ctx.stroke();}}
function text(t,x,y,size=22,color='#fff',align='left',weight='bold'){ctx.font=`${weight} ${size}px Arial`;ctx.textAlign=align;ctx.fillStyle=color;ctx.fillText(t,x,y);}
function hud(){text('SCORE: '+score,22,34,22,'#172b3b');text('BEST: '+best,22,66,22,'#172b3b');if(shield){drawShield(20,82,32);text('SHIELD ACTIVE',60,106,16,'white');}}
function button(label,x,y,w,h,color){rounded(x,y,w,h,12,color,'rgba(255,255,255,.8)');text(label,x+w/2,y+h/2+7,18,'white','center');return{x,y,w,h};}
function panel(){ctx.fillStyle='rgba(8,22,38,.88)';ctx.fillRect(0,0,W,H);rounded(45,20,710,560,20,'rgba(10,25,40,.96)','#82c8dc');text('FOOD BIRD',400,78,46,'#ffe15a','center');text('A Flying and Food Collecting Adventure!',400,112,19,'#e5f0f7','center','normal');ctx.strokeStyle='#648da2';ctx.beginPath();ctx.moveTo(100,140);ctx.lineTo(700,140);ctx.stroke();text('HOW TO PLAY',125,176,24,'#ffdc5a');text('SPACE / UP / CLICK  -  Fly upward',130,215,18);text('ESC / P  -  Pause the game',130,246,18);text('Avoid the green pipes!',130,277,18);text('Collect food to change your movement.',130,308,18);text('Collect a shield to survive one pipe collision.',130,339,18);ctx.beginPath();ctx.moveTo(100,365);ctx.lineTo(700,365);ctx.stroke();text('FOOD EFFECTS',125,400,24,'#ffdc5a');const rows=[['APPLE','Strong upward boost','#ff7777'],['GRAPES','Small upward boost','#d19aff'],['BANANA','Strong downward boost','#ffe45e'],['BROCCOLI','Small downward boost','#9be78c']];rows.forEach((r,i)=>{text(r[0],135,435+i*27,17,r[2]);text('- '+r[1],275,435+i*27,17);});button('CLICK OR PRESS SPACE TO PLAY',210,535,380,40,'#41a95a');}
function overlay(title,subtitle,buttons){ctx.fillStyle='rgba(5,15,30,.78)';ctx.fillRect(0,0,W,H);rounded(180,115,440,370,20,'#142c42','#5adcff');text(title,400,185,42,'#ffd75a','center');text(subtitle,400,245,22,'white','center','normal');buttons.forEach((b,i)=>button(b,260,290+i*55,280,42,i===0?'#287eae':'#397e50'));}
function hit(a,b){return a.x<b.x+b.w&&a.x+a.w>b.x&&a.y<b.y+b.h&&a.y+a.h>b.y;}
function update(){
 if(screen!=='playing'||paused||over)return;
 vel+=gravity;birdY+=vel;bg+=1;frame++;spawn++;
 const bird={x:birdX+5,y:birdY+5,w:54,h:54};
 if(spawn>110){makePipe();spawn=0;}
 for(const p of pipes){
  p.x-=PIPE_SPEED;
  const top={x:p.x,y:0,w:PIPE_W,h:p.top},bottom={x:p.x,y:p.bottom,w:PIPE_W,h:H-p.bottom};
  if((hit(bird,top)||hit(bird,bottom))&&!p.shieldBroken){
   if(shield){shield=false;p.shieldBroken=true;}else over=true;
  }
  if(!p.passed&&p.x+PIPE_W<birdX){score++;p.passed=true;}
 }
 pipes=pipes.filter(p=>p.x>-PIPE_W-20);
 for(const f of foods){f.x-=PIPE_SPEED;if(hit(bird,{x:f.x+7,y:f.y+7,w:34,h:34})){vel=effects[f.type];score+=2;f.collected=true;}}
 foods=foods.filter(f=>f.x>-60&&!f.collected);
 for(const s of shields){s.x-=PIPE_SPEED;if(hit(bird,{x:s.x,y:s.y,w:42,h:42})){shield=true;score+=3;s.collected=true;}}
 shields=shields.filter(s=>s.x>-50&&!s.collected);
 if(birdY<0||birdY+64>H-GROUND)over=true;
 if(score>best){best=score;localStorage.setItem('foodBirdBest',String(best));}
}
function render(){
 background();drawPipes();drawItems();drawBird();hud();
 if(screen==='intro')panel();
 if(paused)overlay('PAUSED','YOUR SCORE: '+score,['RESUME GAME','RESTART GAME','QUIT TO INTRO']);
 if(over)overlay('GAME OVER!','YOUR SCORE: '+score,['PLAY AGAIN','BACK TO INTRO']);
}
function loop(t){update();render();requestAnimationFrame(loop);}
function canvasPoint(e){const r=canvas.getBoundingClientRect();return{x:(e.clientX-r.left)*W/r.width,y:(e.clientY-r.top)*H/r.height};}
canvas.addEventListener('pointerdown',e=>{
 canvas.focus();const p=canvasPoint(e);
 if(screen==='intro'){flap();return;}
 if(paused){
  if(p.y>=290&&p.y<345){paused=false;}
  else if(p.y>=345&&p.y<400){reset();screen='playing';}
  else if(p.y>=400&&p.y<455){reset();}
  return;
 }
 if(over){if(p.y>=290&&p.y<345){reset();screen='playing';}else if(p.y>=345&&p.y<400){reset();}return;}
 flap();
});
window.addEventListener('keydown',e=>{
 if(['Space','ArrowUp','Escape'].includes(e.code))e.preventDefault();
 if(e.code==='Space'||e.code==='ArrowUp'){if(!e.repeat)flap();}
 if(e.code==='Escape'||e.code==='KeyP'){togglePause();}
 if(e.code==='KeyR'&&(paused||over)){reset();screen='playing';}
});
reset();requestAnimationFrame(loop);
</script>
</body>
</html>
"""
game_html = game_html.replace("__IMAGES__", json.dumps(images))
components.html(game_html, height=665, scrolling=False)
st.caption("Best score is saved in this browser. For keyboard controls, click the game area once if the keys do not respond.")
