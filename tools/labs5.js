// Coordinates are in SVG units. Each lab owns its own controls.
for (const el of document.querySelectorAll('.lab5')) {
 const ink='#15374e',green='#00776b',red='#b23f20',blue='#2356b3',grey='#819aa7'
 const line=(x,y,u,v,c=ink,d='')=>`<line x1="${x}" y1="${y}" x2="${u}" y2="${v}" stroke="${c}" stroke-width="2.4" stroke-dasharray="${d||'none'}"/>`
 const arrow=(x,y,u,v,c=green)=>{let b=Math.atan2(v-y,u-x);return line(x,y,u,v,c)+[-.46,.46].map(i=>line(u,v,u-11*Math.cos(b+i),v-11*Math.sin(b+i),c)).join('')}
 const dot=(x,y,c=green,r=6)=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${c}"/>`
 const txt=(x,y,s,c=ink)=>`<text x="${x}" y="${y}" font-size="19" fill="${c}" text-anchor="middle">${s}</text>`
 const seq=(n,f)=>Array.from({length:n},(_,i)=>f(i)).join('')
 const plot=(n,f,c=green)=>`<polyline fill="none" stroke="${c}" stroke-width="3" points="${seq(n,i=>f(i).join(',')+' ')}"/>`
 const labs={
 '1.3':['Projectile flight','Compare complementary angles on level ground. Ignore air resistance.',[['Speed (m/s)',10,40,25],['Angle (°)',5,85,35]],(v,b)=>{
 let rad=b*Math.PI/180,u=v*Math.cos(rad),w=v*Math.sin(rad),t=2*w/9.81
 let point=t=>[44+3.25*u*t,292-3.25*t*(w-4.905*t)]
 return [line(44,292,601,292)+line(44,292,44,16)+txt(110,28,'Height (m)')+txt(514,322,'Distance (m)')+seq(4,i=>txt(44+130*i,318,i*40))+seq(3,i=>txt(21,232-65*i,20+20*i))+plot(101,i=>point(t*i/100))+seq(Math.floor(t)+1,i=>dot(...point(i),red,5)),`Flight ${t.toFixed(2)} s · Range ${(u*t).toFixed(1)} m · Peak ${(w*w/19.62).toFixed(1)} m. Red dots are 1 s apart.`] }],
 '3.2':['Electric field at P','Move the two sources along the line. Predict which field wins at the centre.',[['Left distance (m)',1,5,2,.25],['Right distance (m)',1,5,4,.25],['Right charge (nC)',-4,4,4]],(r,s,q)=>{
 let e=8.99/r**2,f=-8.99*q/s**2,v=e+f
 let vector=(y,k,c)=>Math.abs(k)<1e-7?dot(310,y,c):arrow(310,y,310+Math.sign(k)*235*Math.cbrt(Math.abs(k)/45),y,c)
 return [line(50,89,570,89,grey)+dot(310,89,ink)+txt(310,65,'P')+dot(310-50*r,89,red,13)+dot(310+50*s,89,q>0?red:q<0?blue:grey,13)+txt(310-50*r,37,'+1 nC')+txt(310+50*s,37,q+' nC')+vector(155,e,red)+vector(212,f,blue)+vector(270,v,green)+txt(128,143,'From left',red)+txt(128,199,'From right',blue)+txt(128,257,'Total',green)+txt(310,320,'Right is positive • lengths compressed'),`E = ${e.toFixed(2)} + (${f.toFixed(2)}) = ${v.toFixed(2)} N/C. ${Math.abs(v)<1e-7?'Fields cancel.':v>0?'Rightward.':'Leftward.'}`] }],
 '4.3':['Velocity selector','Predict the bend before moving the slider. A positive charge enters from the left.',[['Speed (km/s)',200,800,500,10],['E (V/m)',900,2100,1500,100]],(v,e)=>{
 let a=e/3,ratio=(v-a)/v
 // Exact crossed-field motion, scaled to the first part of a cycloid
 let xy=t=>[95+.91*(a*t+(v-a)*Math.sin(t)),160-.91*(v-a)*(1-Math.cos(t))]
 let pts=[]
 for(let i=0;i<260;i++){let p=xy(i*.01);if(p[0]>560||p[1]<53||p[1]>267)break;pts.push(p)}
 return [line(91,50,562,50)+line(91,270,562,270)+txt(310,32,'+ plate')+txt(310,294,'− plate')+seq(24,i=>txt(135+55*(i%8),94+66*Math.floor(i/8),'×',grey))+arrow(47,111,47,219,blue)+txt(47,91,'E',blue)+line(95,160,560,160,grey,'6 6')+dot(95,160,ink)+plot(pts.length,i=>pts[i],ratio>0?blue:ratio<0?red:green)+txt(310,326,'×  B = 3 mT into the page'),`Selected speed E/B = ${a.toFixed(1)} km/s. ${v===a?'Forces balance.':v>a?'Bends up. Magnetic force wins at entry.':'Bends down. Electric force wins at entry.'}`] }],
 '4.5':['Magnet and loop','Drag the north pole toward the loop, then stop. View current from the magnet side.',[['Magnet position',0,100,38]],(x)=>{
 let k=Math.sign(x-(el.last??x)); el.last=x
 clearTimeout(el.timer);if(k)el.timer=setTimeout(draw,460)
 let X=35+x*2.8
 return [line(X,142,X+72,142,blue)+`<rect x="${X}" y="117" width="72" height="50" fill="${blue}"/><rect x="${X+72}" y="117" width="72" height="50" fill="${red}"/><ellipse cx="500" cy="142" rx="26" ry="86" fill="none" stroke="${green}" stroke-width="6"/>`+txt(X+36,149,'S','white')+txt(X+108,149,'N','white')+txt(500,43,'Closed loop')+(k?arrow(500,255,500-95*k,255,red):'')+txt(310,303,k?'Induced field shown in red':'Magnet stationary'),k>0?'Approach · Rightward flux increases. Counterclockwise current.':k<0?'Withdrawal · Rightward flux decreases. Clockwise current.':'Steady flux · No induced emf. Ignore electrical transients.'] }],
 '5.3':['Converging lens','Move the object through 2F and F. Follow the rays and their dashed extensions.',[['Object distance (cm)',3,45,30]],u=>{
 let v=u===10?Infinity:10*u/(u-10),s=Math.min(280/Math.max(u,20),280/Math.abs(v||1)||14),h=Math.min(43,115*u/Math.abs(v)||43)
 let X=310-u*s,Y=156-h,D=310+v*s,H=156+h*v/u
 let end=v>0&&isFinite(v)?D:310+Math.min(255,118*u*s/h)
 let im=isFinite(v)?arrow(D,156,D,H,red)+(v<0?line(310,Y,D,H,blue,'6 5')+line(310,156,D,H,green,'6 5'):''):''
 return [line(12,156,608,156,grey)+line(310,18,310,297)+seq(4,i=>{let d=[-20,-10,10,20][i];return line(310+s*d,150,310+s*d,162)+txt(310+s*d,Math.abs(d)===20?211:184,Math.abs(d)===20?'2F':'F')})+arrow(X,156,X,Y,ink)+line(X,Y,310,Y,blue)+line(310,Y,end,Y+(end-310)*h/(10*s),blue)+line(X,Y,end,156+(end-310)*h/(u*s),green)+im+txt(310,324,'Black object • red image • f = 10 cm • auto scale'),isFinite(v)?`Image distance ${v.toFixed(1)} cm · M = ${(-v/u).toFixed(2)} · ${v>0?'Real, inverted':'Virtual, upright'}`:'Parallel outgoing rays. No finite image.'] }],
 '6.2':['Photoelectric emission','Compare frequency and intensity separately. The work function is 2.0 eV.',[['Frequency (THz)',300,1000,600,10],['Intensity (relative)',1,5,2]],(f,i)=>{
 let e=f*.0041356677,k=e-2,n=Math.round(4*i*600/f)
 return [line(35,185,585,185,ink)+txt(310,219,'Metal surface')+seq(n,j=>{let x=38+532*(j+.5)/n;return arrow(x-6,73,x,179,blue)+(k>0?arrow(x,178,x+10,177-76*Math.sqrt(k),red):'')})+txt(310,35,'Blue photons • red electron paths')+txt(310,277,'Photon arrival rate ∝ intensity / frequency')+txt(310,311,'Arrows show a sample, not an exact count'),`Photon energy ${e.toFixed(2)} eV. `+(k<0?'Below threshold. No emission.':`Maximum K = ${k.toFixed(2)} eV · Stopping voltage = ${k.toFixed(2)} V.`)]}],
 '8.2':['Background and decay','Change the background. Compare each measured rate to the dashed line.',[['Background (counts/min)',0,80,20,5],['Half-life (days)',1,6,3]],(b,h)=>{
 let y=t=>277-1.3*(b+100*2**(-t/h))
 return [line(69,277,574,277)+line(69,277,69,24)+txt(148,22,'counts/min')+line(69,277-b*1.3,574,277-b*1.3,red,'5 4')+plot(121,i=>[69+4*i,y(i/10)])+seq(5,i=>txt(69+120*i,302,i*3))+seq(4,i=>txt(40,283-65*i,50*i))+seq(Math.floor(12/h)+1,i=>dot(69+40*i*h,y(i*h),green,5))+txt(310,328,'Time (days)'),`At 0, ${h} and ${2*h} days expect ${b+100}, ${b+50} and ${b+25} counts/min. Background stays at ${b}.`]} ] }
 const [title,prompt,controls,render]=labs[el.dataset.lab]
 el.innerHTML=`<h4>${title}</h4><p>${prompt}</p><svg viewBox="0 0 620 340" role="img" aria-label="${title}"></svg>`+controls.map(([label,min,max,v,step])=>`<label>${label}<input type="range" aria-label="${label}" min="${min}" max="${max}" value="${v}" step="${step||1}"><b></b></label>`).join('')+'<output aria-live="polite"></output><button type="button">Reset</button>'
 const inputs=[...el.querySelectorAll('input')]
 function draw(){
 let [s,r]=render(...inputs.map(x=>Number(x.nextElementSibling.textContent=x.value)))
 el.querySelector('svg').innerHTML=s
 el.querySelector('output').textContent=r
 }
 el.oninput=draw
 el.querySelector('button').onclick=()=>{inputs.forEach(x=>x.value=x.defaultValue);delete el.last;draw()}
 draw()
}
