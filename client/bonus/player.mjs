import * as THREE from '/assets/visual/vendor/three.mjs';
import {createActors,updateActors} from './motion.mjs';
import {createCamera,updateCamera} from './camera.mjs';
import {createEnvironment,createEffects,updateEffects} from './effects.mjs';

const duration=12, canvas=document.getElementById('screen'), quality=document.getElementById('quality'), error=document.getElementById('error');
const play=document.getElementById('play'), replay=document.getElementById('replay'), seek=document.getElementById('seek'), clock=document.getElementById('clock');
const buttons={a:document.getElementById('view-a'),b:document.getElementById('view-b')};
let renderer,scene,camera,actors,effects,time=0,view='a',playing=false,origin=0,request=0,ready=false,resizeObserver;
function fail(message){
  if(request)cancelAnimationFrame(request);request=0;playing=false;ready=false;
  [play,replay,seek,...Object.values(buttons)].forEach(el=>el.disabled=true);
  quality.textContent='High недоступен';canvas.dataset.quality='failed';error.hidden=false;
  error.textContent=message;
}
function draw(t){
  if(!ready)return;
  time=Math.min(duration,Math.max(0,Number(t)||0));
  updateActors(actors,time);updateEffects(effects,time,actors);updateCamera(camera,time,view);camera.updateMatrixWorld(true);
  renderer.render(scene,camera);
  const ms=Math.round(time*1000);seek.value=String(ms);clock.value='0:'+Math.floor(time).toString().padStart(2,'0')+' / 0:12';
  canvas.dataset.timeMs=String(ms);canvas.dataset.view=view;canvas.dataset.quality='high';canvas.dataset.state=playing?'playing':time===duration?'ended':'paused';
  play.textContent=playing?'❚❚ Пауза':time===duration?'▶ Повторить':'▶ Смотреть';
}
function pause(){if(request)cancelAnimationFrame(request);request=0;playing=false;draw(time)}
function frame(now){if(!playing)return;try{draw((now-origin)/1000);if(time>=duration){pause();return}request=requestAnimationFrame(frame)}catch(e){fail('Не удалось показать сцену в High. '+(e?.message||''))}}
function start(){if(!ready)return;if(time>=duration)time=0;playing=true;origin=performance.now()-time*1000;draw(time);request=requestAnimationFrame(frame)}
function resize(){if(!ready)return;const w=Math.max(2,canvas.clientWidth),h=Math.max(2,canvas.clientHeight);renderer.setPixelRatio(Math.min(2,window.devicePixelRatio||1));renderer.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix();draw(time)}
try{
  const context=canvas.getContext('webgl2',{alpha:false,antialias:true,depth:true,stencil:false,powerPreference:'high-performance'});
  if(!context)throw Error('Для этой сцены нужен WebGL2.');
  renderer=new THREE.WebGLRenderer({canvas,context,antialias:true,alpha:false});
  renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.02;
  renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFSoftShadowMap;
  scene=new THREE.Scene();scene.background=new THREE.Color(0x171d24);
  createEnvironment(THREE,scene);actors=createActors(THREE,scene);effects=createEffects(THREE,scene);camera=createCamera(THREE,16/9);
  if(!camera?.isPerspectiveCamera||!actors||!effects)throw Error('Некорректная конфигурация сцены.');
  ready=true;quality.textContent='HIGH · WEBGL2 · CINEMA';[play,replay,seek,...Object.values(buttons)].forEach(el=>el.disabled=false);
  play.addEventListener('click',()=>playing?pause():start());
  replay.addEventListener('click',()=>{pause();draw(0);start()});
  seek.addEventListener('input',()=>{const target=Number(seek.value)/1000;pause();draw(target)});
  for(const [key,button] of Object.entries(buttons))button.addEventListener('click',()=>{view=key;for(const [v,b]of Object.entries(buttons))b.setAttribute('aria-pressed',String(v===view));draw(time)});
  document.addEventListener('visibilitychange',()=>{if(document.hidden&&playing)pause()});
  canvas.addEventListener('webglcontextlost',event=>{event.preventDefault();fail('Потерян контекст WebGL2. Перезагрузите страницу для повторного просмотра High.')});
  resizeObserver=new ResizeObserver(resize);resizeObserver.observe(canvas);resize();draw(0);
}catch(e){fail('Не удалось запустить High: '+(e?.message||String(e)))}
