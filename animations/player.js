'use strict';
const $=id=>document.getElementById(id),video=document.querySelector('video'),seek=$('seek'),play=$('play'),speed=$('speed'),dir=$('directory'),list=$('list');
let index=0,active,scene,values=[],time=0,playing=false,hasFilm=false,duration=12,stamp=0,raf=0;
let videoUrl=''
function filmSource(id){
 if(!window.movies)return 'media/'+id+'.mp4'
 if(videoUrl)URL.revokeObjectURL(videoUrl)
 const bytes=Uint8Array.from(atob(movies[id]),ch=>ch.charCodeAt(0))
 videoUrl=URL.createObjectURL(new Blob([bytes],{type:'video/mp4'}))
 return videoUrl
}
function checked(k){try{return localStorage.getItem('motion30-'+k)==='yes'}catch{return false}}
function library(){
 let count=0,term=$('find').querySelector('input').value.trim().toLowerCase()
 list.replaceChildren()
 for(let l of lessons){
  if($('filter').value&&l.mode!==$('filter').value||$('chapter').value&&!l.id.startsWith($('chapter').value+'.')||!(l.id+' '+l.title).toLowerCase().includes(term))continue
  let a=document.createElement('a');a.href='#'+l.id;a.setAttribute('aria-current',active===l)
  a.innerHTML='<b>'+l.id+'</b><span>'+l.title+(checked(l.id)?' ✓':'')+'</span><small class="m'+l.mode+'">'+({'2':'2D','3':'3D','M':'3D + 2D'})[l.mode]+'</small>'
  a.onclick=e=>{e.preventDefault();go(l.id)};list.append(a);count++
 }
 $('total').textContent=count+' / 45';if(!count)list.textContent='No lessons match. Clear the search or change the filters.'
}
function paint(){
 ctx.fillStyle=N;ctx.fillRect(0,0,600,360);scene.draw(time,...values)
 seek.value=round(time*1000);$('time').textContent=fmt(time*duration)+' / '+fmt(duration)+' s'
 play.textContent=playing?'Pause':time>=.999?'Replay':'Play'
}
function stop(){
 playing=false;video.pause();cancelAnimationFrame(raf);if(active)paint()
}
function jump(t){
 stop();time=clamp(t);if(hasFilm&&video.readyState>=1)video.currentTime=min(time*duration,duration-.002);paint()
}
function frame(now){
 if(!playing)return
 if(hasFilm)time=clamp(video.currentTime/duration)
 else time=clamp(time+max(0,now-stamp)*Number(speed.value)/(1000*duration))
 stamp=now
 if(time>=1||hasFilm&&video.ended){time=1;stop();return}
 paint();raf=requestAnimationFrame(frame)
}
function toggle(){
 if(playing){stop();return}
 if(time>=.999)jump(0)
 playing=true;stamp=performance.now()
 if(hasFilm){video.playbackRate=Number(speed.value);video.play().catch(err=>{if(err.name!=='AbortError'){stop();$('phase').textContent='Open the video separately'}})}
 paint();raf=requestAnimationFrame(frame)
}
function params(){
 values=[];$('params').replaceChildren()
 scene.controls.forEach(([title,...opt],i)=>{
  const range=typeof opt[0]==='number',input=document.createElement(range?'input':'select'),label=document.createElement('label'),output=document.createElement('output')
  label.append(title,output,input);$('params').append(label);input.setAttribute('aria-label',title)
  if(range){input.type='range';input.min=opt[0];input.max=opt[1];input.step=opt[3]||1;input.value=opt[2]}
  else opt.forEach((name,j)=>input.add(new Option(name,j)))
  function update(){values[i]=Number(input.value);if(range)output.textContent=input.value}
  update();input.oninput=()=>{update();paint()}
 })
}
function enlarge(flag){
 $('lab').classList.toggle('big',flag)
 $('enlarge').textContent=flag?'Close':'Enlarge'
 $('enlarge').setAttribute('aria-pressed',flag)
 $('diagram').scrollLeft=0
}
$('enlarge').onclick=()=>enlarge(!$('lab').classList.contains('big'))
function loadLesson(id){
 enlarge(false)
 let n=lessons.findIndex(l=>l.id===id);if(n<0)n=lessons.findIndex(l=>l.id==='4.5')
 stop();index=n;active=lessons[n];scene=scenes[active.id];time=0
 duration=active.id==='4.2'?21.05:active.mode==='2'?12:10
 hasFilm=active.mode!=='2'
 $('title').innerHTML='<span>'+active.id+'</span>'+active.title
 document.title=active.id+' '+active.title+' | Physics 30'
 $('guide').hash='c'+active.id
 $('guide').textContent='Back to concept '+active.id
 $('counter').textContent=(index+1)+' / 45'
 $('prev').disabled=index===0;$('next').disabled=index===44
 $('advance').textContent=index===44?'Back to library':'Next lesson'
 $('question').innerHTML='<strong>Predict first. </strong>'+active.q
 $('answer').open=false;$('answer').querySelector('p').textContent=active.answer
 $('law').textContent=scene.law;$('note').textContent=scene.note
 $('done').checked=checked(active.id)
 $('screen').classList.toggle('solo',!hasFilm)
 $('movie').hidden=!hasFilm
 $('type').textContent=hasFilm?'Companion diagram':'Interactive model'
 $('phase').textContent=''
 if(hasFilm){
  $('lab').append($('coach'));video.src=filmSource(active.id);$('open').href=video.src
 }else{video.removeAttribute('src');$('screen').append($('coach'))}
 video.load();canvas.setAttribute('aria-label',active.title+'. '+scene.note)
 params();paint();library();window.scrollTo(0,0)
}
function go(id){if(location.hash!=='#'+id)history.pushState(null,'','#'+id);loadLesson(id)}
window.addEventListener('popstate',()=>loadLesson(location.hash.slice(1)))
$('prev').onclick=()=>{if(index>0)go(lessons[index-1].id)}
$('advance').onclick=$('next').onclick=()=>index<44?go(lessons[index+1].id):$('browse').click()
$('browse').onclick=()=>{stop();dir.scrollIntoView();$('find').querySelector('input').focus({preventScroll:true})}
$('done').onchange=()=>{try{localStorage.setItem('motion30-'+active.id,$('done').checked?'yes':'no')}catch{}library()}
play.onclick=toggle;seek.oninput=()=>jump(seek.value/1000)
$('reset').onclick=()=>{params();jump(0)}
speed.onchange=()=>video.playbackRate=Number(speed.value)
video.onloadedmetadata=()=>{if(hasFilm&&time&&!playing)video.currentTime=time*duration}
video.onended=()=>{if(hasFilm){time=1;stop()}}
video.onclick=toggle;canvas.onclick=toggle
document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()})
document.addEventListener('keydown',e=>{if(e.key==='Escape')enlarge(false);if(e.target.matches('input,select,button,a,summary'))return
 if(e.code==='Space'){e.preventDefault();toggle()}
 if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();jump(time+(e.key==='ArrowLeft'?-.025:.025))}
})
;['Foundations','Momentum','Electricity','Magnetism','Light','Photons','Atoms','Nuclear physics','IB extensions'].forEach((chapter,i)=>$('chapter').add(new Option(i+1+' · '+chapter,i+1)))
$('find').oninput=library
loadLesson(location.hash.slice(1))
