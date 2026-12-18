/* QA-only game-area reference clock. The release never serves or imports this file.
 * A short binary strip gives each recorded viewport a common wall-clock reference.
 * data: 4 sync bits, 30 ms-since-epoch bits, XOR parity, 3 end bits. 4 pixels/cell.
 */
(() => {
 if(window!==window.top)return;
 const epoch=__EPOCH__, cols=38, step=4, h=8;
 let canvas,g;
 function run(){
  if(!document.body){requestAnimationFrame(run);return}
  if(!canvas||!canvas.isConnected){
   canvas=document.createElement('canvas');canvas.width=cols*step;canvas.height=h;
   Object.assign(canvas.style,{position:'fixed',left:'0px',bottom:'0px',width:cols*step+'px',height:h+'px',zIndex:'2147483647',pointerEvents:'none',opacity:'1',margin:'0',padding:'0',border:'none'});
   canvas.setAttribute('aria-hidden','true');canvas.dataset.referenceClock='local-qa-only';document.body.appendChild(canvas);g=canvas.getContext('2d',{alpha:false});
  }
  const rel=Math.max(0,Math.floor(performance.timeOrigin+performance.now()-epoch))%(2**30),bits=[];
  for(let n=29;n>=0;--n)bits.push((rel>>>n)&1);
  const all=[1,0,1,1,...bits,bits.reduce((a,b)=>a^b,0),0,1,0];
  for(let i=0;i<cols;i++){g.fillStyle=all[i]?'#fff':'#000';g.fillRect(i*step,0,step,h)}
  requestAnimationFrame(run);
 }
 requestAnimationFrame(run);
})();
