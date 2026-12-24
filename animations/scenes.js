'use strict';
const scenes={}, def=(id,law,note,controls,draw)=>scenes[id]={law,note,controls,draw};
const {PI,sin,cos,abs,sqrt,min,max,atan2,asin,exp,round,floor,log2,hypot}=Math,TAU=PI*2,rad=PI/180;
const C='#53e6dc',Y='#ffcb63',R='#ff8474',B='#89b1ff',P='#cea5ff',G='#b0ed89',W='#f3fbff',M='#a7c1d7',D='#2a485e',F='#10293e',N='#091928';
const clamp=(u,a=0,b=1)=>min(b,max(a,u)),phase=(t,a,b)=>clamp((t-a)/(b-a)),fmt=(v,n=1)=>(abs(v)<1e-7?0:v).toFixed(n),mix=(a,b,t)=>a+(b-a)*t,repeat=(n,fn)=>{for(let i=0;i<n;i++)fn(i)},rnd=i=>{let x=sin(i*72.555+321)*54997;return x-floor(x)};
const canvas=document.querySelector('canvas'),ctx=canvas.getContext('2d');ctx.scale(2,2);ctx.lineJoin='round';ctx.lineCap='round';
function text(x,y,s,c=W,size=17,align='center',bold=500){ctx.font=bold+' '+size+'px "Segoe UI",Arial';ctx.textAlign=align;ctx.textBaseline='middle';ctx.fillStyle=c;ctx.fillText(s,x,y)}
function box(x,y,w,h,c=F,r=4){ctx.beginPath();ctx.roundRect(x,y,w,h,r);ctx.fillStyle=c;ctx.fill()}
function dot(x,y,r,c=C,outline=0){if(r<=0)return;ctx.beginPath();ctx.arc(x,y,r,0,TAU);if(outline){ctx.strokeStyle=c;ctx.lineWidth=outline;ctx.stroke()}else{ctx.fillStyle=c;ctx.fill()}}
function path(pts,c=C,w=2,dash=false,fill=''){ctx.beginPath();pts.forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y));if(fill){ctx.fillStyle=fill;ctx.fill()}ctx.strokeStyle=c;ctx.lineWidth=w;if(dash)ctx.setLineDash([6,6]);ctx.stroke();ctx.setLineDash([])}
function line(x,y,u,v,c=M,w=2,d=false){path([[x,y],[u,v]],c,w,d)}
function arrow(x,y,u,v,c=C,w=3){let a=atan2(v-y,u-x),h=min(12,hypot(u-x,v-y)*.44);if(h<1)return;line(x,y,u,v,c,w);for(let i of [-.46,.46])line(u,v,u-h*cos(a+i),v-h*sin(a+i),c,w)}
function curve(fn,c=C,w=3,n=120,until=1){path(Array.from({length:n+1},(_,i)=>fn(until*i/n)),c,w)}
function head(s,c=W){text(300,24,s,c,20,'center',650)}
function foot(s,c=Y){text(300,333,s,c,18,'center',600)}
function axes(x,y,w,h,xs,ys){arrow(x,y,x+w,y,M,1.7);arrow(x,y,x,y-h,M,1.7);text(x+w,y+19,xs,M,16,'right');text(x+8,y-h+1,ys,M,16,'left')}
function grid(x,y,w,h,n=8,m=4){repeat(n+1,i=>line(x+i*w/n,y,x+i*w/n,y+h,D,1));repeat(m+1,i=>line(x,y+i*h/m,x+w,y+i*h/m,D,1))}
function bead(x,y,s,c,r=17){dot(x,y,r,c);text(x,y,s,N,17,'center',700)}
function bar(x,y,w,h,v,c){box(x,y,w,h,D);if(v>0)box(x,y,w*clamp(v),h,c)}
function cart(x,y,c,s,w=72){box(x-w/2,y-34,w,32,c);for(let a of [-1,1]){dot(x+a*w*.27,y,7,M);dot(x+a*w*.27,y,3,N)}text(x,y-18,s,N,16,'center',650)}
function table(x,y,items){items.forEach(([s,c],i)=>{dot(x,y+i*29,5,c);text(x+14,y+i*29,s,W,17,'left')})}
function charge(x,y,q){bead(x,y,q>0?'+':'−',q>0?R:B)}
function field(x,y,w,h){repeat(6,i=>repeat(3,j=>text(x+i*w/5,y+j*h/2,'×','#597e99',20)))}
function spring(x,y,u,c=Y){path([[x,y],...Array.from({length:17},(_,i)=>[mix(x,u,(i+1)/18),y+(i%2?12:-12)]),[u,y]],c,2.5)}
function ray(x,y,u,v,t,c){line(x,y,u,v,c,2);dot(mix(x,u,t),mix(y,v,t),5,c)}
def('1.1','Bias ≈ mean − reference','Watch the white mean marker. Compare its offset from the centre with the spread of the individual readings.',[['Bias',0,45,30],['Scatter',4,38,16]],(t,b,s)=>{
 let n=1+floor(99*t),dx=0,dy=0;head('Repeated measurements')
 for(let x of [154,446]){for(let i=1;i<=4;i++)dot(x,166,25*i,D,2);line(x-110,166,x+110,166,D);line(x,56,x,276,D);dot(x,166,6,Y)}
 repeat(n,i=>{let u=s*(rnd(i+19)+rnd(i+61)-1),v=s*(rnd(i+69)+rnd(i+176)-1);dx+=u;dy+=v;dot(154+b+u,166+v,3.5,R);dot(446+u,166+v,3.5,C)})
 for(let x of [154+b,446]){dot(x+dx/n,166+dy/n,8,W,2.5)}
 text(154,294,'Offset = '+fmt(b+dx/n),R);text(446,294,'Offset = '+fmt(dx/n),C);foot(n+' readings   ·   Yellow target   /   White mean')
})
def('1.2','a = Δv / Δt     ·     Δx = area under v(t)','The triangle measures acceleration. The shaded area measures displacement. Pause at the end and shift the line upward.',[['Shift (m/s)',-2,1,0,.5],['Start (s)',0,3,0,.5]],(t,k,a)=>{
 let x=u=>70+111*u,y=u=>280-39*(2+k+.5*u),b=a+(4-a)*t
 grid(70,85,444,195,4,5);axes(70,280,504,224,'s','v (m/s)')
 repeat(5,i=>text(x(i),300,i,M));repeat(6,i=>text(48,280-i*39,i,M))
 path([[x(a),280],[x(a),y(a)],[x(b),y(b)],[x(b),280]],C,1,false,'#154a52')
 line(x(0),y(0),x(4),y(4),C,4);line(x(0),y(0),x(4),y(0),Y,2,true);line(x(4),y(0),x(4),y(4),Y,2,true);dot(x(b),y(b),6,W)
 head('Slope = 0.50 m/s²');foot('From '+fmt(a)+' to '+fmt(b)+' s    ·    Δx = '+fmt((b-a)*(2+k+.25*(a+b)),2)+' m')
})
def('1.3','x = vₓt     ·     vᵧ = 29.43 − 9.81t','Watch the equal horizontal steps. At three seconds the vertical velocity vanishes for an instant. Gravity continues downward.',[['Horizontal speed (m/s)',6,20,14]],(t,v)=>{
 let xy=u=>[47+v*u*4.1,275-4.1*(29.43*u-4.905*u*u)],u=6*t,[x,y]=xy(u)
 grid(47,70,492,205,12,5);axes(47,275,516,228,'x (m)','height (m)')
 curve(q=>xy(6*q),D,2);curve(q=>xy(6*q),C,3,90,t);repeat(7,i=>{if(i<=u)dot(...xy(i),4,W)})
 line(x,y,x,275,M,1,true);line(47,y,x,y,M,1,true);arrow(x,y,x+v*2.45,y,B);arrow(x,y,x,y-(29.43-9.81*u)*1.37,G);arrow(x+11,y,x+11,y+29,R);dot(x,y,7,Y)
 head('t = '+fmt(u,2)+' s    ·    vᵧ = '+fmt(29.43-9.81*u)+' m/s');foot('Blue vₓ     /     Green vᵧ     /     Red gravity',W)
})
def('1.4','N = mg − T sin θ','Follow the red weight arrow and the upward part of the pull. This free-body diagram assumes contact and no vertical acceleration.',[['Final rope angle (°)',0,70,50]],(t,a)=>{
 let h=t*a*rad,n=39.24-20*sin(h),f=.25*n
 head('4 kg sliding block   ·   T = 20 N');box(90,206,420,14,D);box(244,130,112,76,'#294c67')
 let x=300,y=168;arrow(x,y,x,y+107,R);arrow(x,y,x,y-n*2.72,C);arrow(x,y,x+54*cos(h),y-54*sin(h),Y);arrow(x,y,x-2.72*f,y,P);dot(x,y,5,W)
 text(236,83,'N = '+fmt(n)+' N',C,17,'right');text(300,293,'mg = 39.2 N',R);text(401,123,'T at '+fmt(a*t,0)+'°',Y);text(184,167,'Friction',P);foot('Upward pull = '+fmt(20*sin(h))+' N')
})
def('1.5','R² = x² + y²','Translate the second arrow without rotating it. Changing north to south changes the direction of the resultant.',[['Vertical step (m)',-4,4,4]],(t,v)=>{
 let p=phase(t,.2,.68),x=145+300*p,y=177,dy=-v*30
 grid(145,57,300,240,10,8);head('10 m east, then '+abs(v)+' m '+(v<0?'south':'north'))
 arrow(145,y,445,y,B,4);arrow(x,y,x,y+dy,R,4);dot(145,y,5,W)
 if(t>.68){let u=phase(t,.68,1);arrow(145,y,145+300*u,y+dy*u,C,4)}
 text(284,201,'10 m',B);text(x+45,y+dy/2,abs(v)+' m',R);foot('R = '+fmt(hypot(10,v))+' m     ·     '+fmt(atan2(abs(v),10)/rad)+'° '+(v<0?'south':'north')+' of east')
})
def('1.6','mgΔh = ½mv²','Compare the energy bars with the speed. Double the mass in your head. Would the speed at the same height change?', [['Drop height (m)',5,30,20]],(t,h)=>{
 let u=t*t,y=68+210*u;head('Free fall from rest   ·   No drag');line(60,278,220,278,M);line(138,68,138,278,D,2,true);dot(138,y-10,10,Y);text(72,161,fmt(h*(1-u))+' m',W)
 ;[['Potential',1-u,B],['Kinetic',u,C],['Speed',t,Y]].forEach(([s,v,c],i)=>{text(272,78+i*77,s,c,17,'left');text(542,78+i*77,fmt(v*100,0)+'%',W,17,'right');bar(272,98+i*77,270,15,v,c)})
 foot('Speed = '+fmt(sqrt(19.62*h)*t)+' m/s   ·   % of final speed')
})
def('1.7','Fᵣ = mv² / r','Before release, tension turns the velocity. After release, the puck moves along the tangent on a frictionless horizontal surface.',[['Release angle (°)',0,360,90,15]],(t,a)=>{
 let u=(a*rad)-PI*(1-phase(t,0,.65)),d=70*phase(t,.65,1),x=300+86*cos(u),y=180-86*sin(u)
 head(t<.65?'String attached':'String released');dot(300,180,86,D,2);dot(300,180,4,M)
 if(t<.65){line(300,180,x,y,M);arrow(x,y,x-64*cos(u),y+64*sin(u),R)}
 else line(x,y,x-d*sin(u),y-d*cos(u),C,2,true)
 x-=d*sin(u);y-=d*cos(u);arrow(x,y,x-33*sin(u),y-33*cos(u),G);dot(x,y,9,Y);foot('Green velocity   /   Red inward force',W)
})
def('1.8','v = fλ     ·     T = 1/f','The yellow point moves up and down at x = 1 m. Compare the horizontal units on the snapshot and the trace.',[['Frequency (Hz)',1,3,2,.5]],(t,f)=>{
 let u=2*t,y=(x,a)=>sin(TAU*f*(x/4-a))*41
 head('Wave speed = 4 m/s');axes(55,114,505,55,'position (m)','');axes(55,252,505,55,'time (s)','')
 curve(p=>[55+p*480,114+y(4*p,u)],C);curve(p=>[55+p*480,252+y(1,p*2)],Y,3,180,t)
 dot(175,114+y(1,u),6,Y);dot(55+t*480,252+y(1,u),6,Y);text(300,181,'At x = 1 m',M)
 foot('λ = '+fmt(4/f,2)+' m     ·     T = '+fmt(1/f,2)+' s')
})

def('2.1','|J| = |Favg| Δt','Compare equal initial momenta. The area gives the magnitude of the braking impulse. Its sign is negative for forward-positive motion.',[['Soft stop (s)',.12,.3,.2,.02]],(t,h)=>{
 let u=.3*t;head('Braking force magnitude   ·   Each stop removes 60 N·s')
 ;[[.1,R,'Hard'],[h,C,'Soft']].forEach(([d,c,name],i)=>{
 let x=48+i*287,f=60/d,y=275-f*.23,s=min(1,u/d)
 line(x,107,x+215,107,D);cart(x+38+140*d/.3*(2*s-s*s),100,c,name)
 axes(x,275,237,155,'s','N');box(x,y,700*d*s,275-y,c+'55',0);path([[x,y],[x+700*d,y],[x+700*d,275]],c)
 text(x+112,130,fmt(f,0)+' N',c);text(x+700*d,293,fmt(d,2),M,15);text(x+100,243,fmt(60*s,0)+' N·s',W)})
 foot('Elapsed time = '+fmt(u,2)+' s')
})
def('2.2','Σp before = Σp after','Select sticking or separation. The two bars use the same scale and show signed momentum. Assume no external impulse.',[['Event','Stick together','Separate from rest'],['Target mass (kg)',1,5,3]],(t,k,m)=>{
 let u=phase(t,.4,1),v=4/(1+m),x=266,y=338,p=0,q=0
 if(k){x-=156*u;y+=156*u/m;p=t>.4?-3:0;q=-p}
 else{x-=190*(1-phase(t,0,.4));x+=285*u*v/4;y+=285*u*v/4;p=t<.4?4:v;q=t<.4?0:m*v}
 head(k?'Internal push from rest':'1 kg enters at 4 m/s');line(35,147,565,147,D);cart(x,139,C,'1 kg');cart(y,139,Y,m+' kg')
 line(300,175,300,286,M);[p,q].forEach((a,i)=>{let end=300+a*45;arrow(300,208+49*i,end,208+49*i,i?Y:C,5);text(end+(a<0?-33:33),208+49*i,fmt(a,2),i?Y:C)})
 foot('Total momentum = '+fmt(p+q)+' kg·m/s')
})
def('2.3','p = √(pₓ² + pᵧ²)     ·     v = p / M','Follow the two carts to the collision. Move one momentum arrow to the tip of the other without changing its length or direction.',[['North momentum',-3,3,3]],(t,p)=>{
 let a=phase(t,0,.36),b=phase(t,.36,.66),d=phase(t,.66,1),x=153,y=180
 head('Two carts stick   ·   Momenta in kg·m/s')
 if(t<.36){dot(x-120*(1-a),y,11,C);dot(x,y+108*Math.sign(p)*(1-a),11,Y)}
 else{line(x,y,x+95*d,y-95*d*p/4,W,2,true);dot(x+95*d,y-95*d*p/4,14,W)}
 line(291,65,291,288,D);let X=343,A=46
 arrow(X,y,X+4*A,y,C);arrow(X+4*A*b,y,X+4*A*b,y-p*A,Y)
 if(d>0)arrow(X,y,X+4*A*d,y-p*A*d,R)
 text(435,199,'4 east',C);text(150,292,'Combined mass 2.5 kg',M,16)
 foot('Speed = '+fmt(hypot(4,p)/2.5,2)+' m/s    ·    '+fmt(atan2(p,4)/rad)+'° from east')
})
def('2.4','Ktotal + Uspring = constant','Two equal masses compress an ideal spring. Add a common drift and compare the kinetic energy remaining at maximum compression.',[['Drift (m/s)',0,1,1,.25]],(t,v)=>{
 let a=PI*phase(t,.25,.75),r=99-45*sin(a)+90*max(0,abs(t-.5)-.25)*PI,x=300+(t-.5)*141.37*v
 let K=4*cos(a)**2+v*v,U=4*sin(a)**2
 head(t<.25?'Approach':t>.75?'Separate':abs(t-.5)<.03?'Maximum compression':t<.5?'Compress':'Rebound')
 line(23,149,577,149,D);cart(x-r,141,C,'1 kg');cart(x+r,141,Y,'1 kg');spring(x-r+36,123,x-r+36+126-90*sin(a))
 ;[['Kinetic',K,C],['Elastic',U,Y]].forEach(([s,u,c],i)=>{text(105,208+50*i,s,c);bar(173,199+50*i,290,18,u/(4+v*v),c);text(521,208+50*i,fmt(u,2)+' J',W)})
 foot('Total = '+fmt(K+U,2)+' J')
})
def('3.1','Net charge = Σq','The film disconnects Earth first. Dots show representative charge, not an exact count. In the diagram, swap the order to test whether electrons can return. Red marks a deficit of electrons.',[['Disconnect first','Ground','Rod']],(t,k)=>{
 let stage=floor(min(3,t*4)),ground=stage==1||stage==2&&k,rod=stage<2||stage==2&&!k
 head(['Polarize','Connect Earth',k?'Remove rod':'Disconnect Earth','Final charge'][stage])
 let x=rod?108:32
 box(x,90,41,158,B);repeat(4,i=>text(x+20,111+38*i,'−',N,22));dot(300,166,87,D);dot(300,166,87,M,2)
 let n=stage==0?0:stage==1?round(6*phase(t,.25,.49)):k?round(6*(1-phase(t,.5,.74))):6
 repeat(6,i=>{let a=(i-2.5)*.41
 if(rod||!k||stage==2&&i<n)text(300-69*cos(a),166+69*sin(a),'+',R,23)
 if(stage==0||stage==1&&i>=n)text(300+69*cos(a),166+69*sin(a),'−',B,23)})
 if(stage==3&&!k){dot(300,166,85,D);repeat(6,i=>text(300+68*cos(i*PI/3),166+68*sin(i*PI/3),'+',R,24))}
 if(ground){path([[387,166],[495,166],[495,240]],W);repeat(3,i=>line(465+8*i,240+i*9,525-8*i,240+i*9,W));let u=(4*t)%1;dot(387+108*(stage==1?u:1-u),166,6,B);text(485,281,'Earth',M)}
 foot(stage==3?(k?'Neutral':'Positive'):'Electrons transferred out = '+n)
})
def('3.2','E = k|Q| / r²','Point P travels between two positive sources. Watch the opposing arrows. Both use the same scale within each frame.',[['Right charge (Q)',1,9,4]],(t,q)=>{
 let zero=1/(1+sqrt(q)),z=t<.5?mix(.13,zero,phase(t,0,.4)):mix(zero,.85,phase(t,.6,1)),x=56+488*z,l=1/z**2,r=q/(1-z)**2,s=127/max(l,r)
 head('P is '+fmt(z,3)+' D from +Q');line(56,111,544,111,M);charge(56,111,1);charge(544,111,1);dot(x,111,7,Y)
 text(56,71,'+Q');text(544,71,'+'+q+'Q');text(x,139,'P',Y)
 arrow(300,192,300+l*s,192,C,4);arrow(300,228,300-r*s,228,R,4);arrow(300,278,300+(l-r)*s,278,Y,4)
 table(36,193,[['Left source',C]]);table(36,228,[['Right source',R]]);table(36,278,[['Net field',Y]])
 foot(abs(l-r)<.0001?'Fields cancel':'Net field points '+(l>r?'right':'left'))
})
def('3.3','F = qE     ·     E is normal to an equipotential','The cyan arrows show the field of a fixed positive source. The yellow force reverses when the test charge changes sign.',[['Test charge','Auto flip','Positive','Negative']],(t,k)=>{
 let q=k===0?(t<.5?1:-1):k===1?1:-1
 head('Same point   ·   Same source');[48,96,132].forEach(r=>dot(217,178,r,D,2))
 repeat(8,i=>{let a=i*PI/4;arrow(217+32*cos(a),178+32*sin(a),217+130*cos(a),178+130*sin(a),C,2)})
 charge(217,178,1);charge(349,178,q);arrow(349,147,349+88*q,147,Y,4)
 dot(217+96*cos(t*TAU),178+96*sin(t*TAU),5,W)
 table(408,226,[['Field E',C],['Force F',Y],['Constant V',W]])
 foot(q>0?'Positive q   ·   Force outward':'Negative q   ·   Force inward')
})
def('3.4','ΔU = qΔV     ·     Eₓ = −ΔV / Δx','Move the particle slowly with an external force. Both trials have the same electric field. The potential energy depends on the sign of q.',[['Charge','Electron','Proton']],(t,k)=>{
 head('Uniform field points right');let x=107+386*t,q=k?1:-1
 box(79,56,9,89,R);box(512,56,9,89,B);text(44,99,'6 V',R);text(556,99,'0 V',B)
 ;[76,119].forEach(y=>arrow(101,y,499,y,C,2));charge(x,98,q)
 for(let [i,label,c] of [[0,'V (V)',B],[1,'ΔU (eV)',Y]]){
 let a=59+i*288,b=i?(k?193:280):193,d=i?(k?280:193):280
 line(a,280,a+210,280,D);line(a,193,a,280,D);line(a,b,a+209,d,c,3);dot(a+209*t,mix(b,d,t),7,W)
 text(a+100,169,label,c);text(a+104,301,fmt(i?-6*t*q:6-6*t),c)}
 foot('ΔV = '+fmt(-6*t)+' V    ·    ΔU = '+fmt(-6*t*q)+' eV')
})
def('3.5','t = L / vₓ     ·     |y| = |q|Et² / (2m)','In flight, neglect gravity. For a suspended drop, compare weight with the upward electric force on a negative charge.',[['Model','Positive beam','Negative beam','Suspended drop'],['Speed factor',1,2,1,.25]],(t,k,v)=>{
 box(62,62,476,9,R);box(62,289,476,9,B);repeat(8,i=>arrow(87+61*i,86,87+61*i,275,D))
 if(k===2){head('Vertical equilibrium');let x=300;dot(x,180,13,B);arrow(x,167,x,94,C,4);arrow(x,193,x,266,Y,4);text(361,105,'|q|E',C);text(350,245,'mg',Y);dot(x,180,20+7*sin(4*PI*t),M,1);foot('Balanced forces   ·   Zero acceleration');return}
 let u=min(1,v*t),xy=a=>[69+462*a,180+(k?-1:1)*93*a*a/(v*v)]
 head('Field down   ·   Horizontal entry');line(69,180,531,180,M,1,true);curve(xy,C,3,80,u);charge(...xy(u),k?-1:1)
 foot('Exit time × '+fmt(1/v,2)+'     ·     Deflection × '+fmt(1/v**2,2))
})

def('4.1','Wire  B ∝ I / r     ·     Coil  B ≈ μ₀nI','Gold shows conventional current and cyan shows magnetic field. Compare the end view of the wire with the loop. A dot points toward you.',[['Diagram current','As shown','Reverse']],(t,k)=>{
 let j=min(2,floor(3*t)),d=k?-1:1
 head(['Straight wire   ·   End view','One current loop   ·   End view','Solenoid   ·   Side view'][j])
 if(j<2){let col=j?Y:C
 for(let r of j?[105]:[67,113]){dot(300,174,r,col,3);let a=-d*t*TAU*2;dot(300+r*cos(a),174+r*sin(a),7,W);arrow(300+20*d,174-r,300-20*d,174-r,col)}
 bead(300,174,d>0?'•':'×',j?C:Y,20)
 foot((j?'B':'Current')+(d>0?' out of page   ·   Counterclockwise':' into page   ·   Clockwise'))}
 else{repeat(8,i=>{bead(104+56*i,101,d>0?'•':'×',Y);bead(104+56*i,248,d>0?'×':'•',Y)})
 arrow(300-231*d,174,300+231*d,174,C,5);foot('Inside the coil   ·   Field to the '+(d>0?'right':'left'))}
})
def('4.2','r = mv⊥ / (|q|B)     ·     Pitch = |v∥| T','The clip freezes the particle while the view turns. In the side projection, adjust the speed along B while holding the circular motion fixed.',[['Parallel speed ×',0,2,1,.25],['Perpendicular speed ×',0,1,1,.25]],(t,v,w)=>{
 head('Side projection   ·   Three turns');arrow(53,185,558,185,B);text(552,160,'B',B)
 let pos=p=>[92+204*v*p,185+92*w*cos(6*PI*p)]
 curve(pos,D,2,200);curve(pos,C,4,200,t);dot(...pos(t),9,Y)
 for(let i=0;i<=3;i++)dot(...pos(i/3),4,W)
 foot(v===0&&w===0?'At rest':!v?'Circular path seen edge-on':!w?'Straight motion along B':'Distance per turn × '+fmt(v,2)+'   ·   Radius × '+fmt(w,2))
})
def('4.3','Selected speed = E / B','The film shows a balanced positive charge. In the entry diagram E points down and B points into the page. Compare 3 mT with 4 mT at the same speed.',[['B (mT)',3,4,4],['Speed (km/s)',200,600,400,25],['Particle','Positive','Negative']],(t,b,v,k)=>{
 let a=1200/b,q=k?-1:1,h=q*(v-a)
 head('E = 1,200 V/m   ·   Selected speed '+a+' km/s');box(46,65,508,8,R);box(46,277,508,8,B);field(78,102,445,145)
 let pos=u=>{let z=min(1.25,Math.acos(clamp(1-80/(.65*max(1,abs(h))),-1,1)))*u;return [62+.65*(a*z+(v-a)*sin(z)),175-.65*h*(1-cos(z))]}
 line(62,175,544,175,D,2,true);curve(pos,W,3,120,t);let [x,y]=pos(t)
 arrow(61,175,61,175+45*q,R,4);arrow(61,175,61,175-45*q*v/a,C,4);charge(x,y,q)
 text(300,303,'At entry    ·    Red electric   /   Cyan magnetic',M,16)
 foot(!h?'Straight through':h>0?'Initially bends up':'Initially bends down')
})
def('4.4','F / L = μ₀ |I₁ I₂| / (2πd)','Gold arrows show conventional current. Use the blue field from the other wire to determine each red force. The film reverses the right current.',[['Diagram','Follow clip','Both up','Both down','Opposite']],(t,k)=>{
 let a=k===2?-1:1,b=k===3||k===0&&t>=.6?-1:a,d=a*b
 head('Parallel wires   ·   Front view')
 for(let [x,q,s,m] of [[185,a,1,b],[415,b,-1,-a]]){
 line(x,66,x,288,D,11);arrow(x,177+106*q,x,177-106*q,Y,4)
 dot(x,177-q*((t*350)%200-100),6,W)
 bead(x+40*s,226,m>0?'•':'×',B,14);arrow(x,149,x+s*d*83,149,R,4)}
 text(300,297,'Blue = field of the other wire',M,16);foot(d>0?'Same direction   ·   Attract':'Opposite directions   ·   Repel')
})
def('4.5','Average emf = −N ΔΦ / Δt','The film uses the red north pole. Green dots trace conventional current. Cyan shows the induced field. Keep looking from the magnet toward the loop.',[['Pole in the diagram','North','South']],(t,k)=>{
 let i=t<49/150?1:t<98/150?0:t<149/150?-1:0,d=i*(k?-1:1)
 head(i===1?'Approach':i===-1?'Withdraw':'Hold still')
 dot(300,178,104,Y,5)
 if(d){repeat(8,j=>{let a=TAU*j/8-d*t*9.8;dot(300+104*cos(a),178+104*sin(a),7,G)})
 arrow(300+24*d,74,300-24*d,74,G,4);bead(300,161,d>0?'•':'×',C,18)}
 text(300,207,d?(d>0?'B toward you':'B away'):'Steady flux',C);foot(!d?'No induced current':d>0?'Counterclockwise current':'Clockwise current')
})
def('5.1','E × B gives the direction of travel','The cyan electric field and gold magnetic field oscillate in phase. Look at one point as the wave passes. Both arrows reverse together.',[['Wave direction','Right','Left']],(t,k)=>{
 let d=k?-1:1,p=(min(t,1/3)+max(0,t-2/3))*2
 head('A plane wave in vacuum');line(46,169,554,169,M)
 let fn=u=>[54+492*u,169-85*sin(TAU*(2*u-d*p))]
 curve(fn,C,3);repeat(13,i=>{let [x,y]=fn(i/12);arrow(x,169,x,y,C,2);if(abs(y-169)>10)text(x,279,(169-y)*d>0?'•':'×',Y,24)})
 arrow(300-d*74,57,300+d*74,57,W);foot('Cyan E   /   Gold B    ·    Dot out, cross in',Y)
})
def('5.2','n₁ sin i = n₂ sin r','All angles are measured from the dashed normal. Slow down near 41.8° for glass to air. At the critical angle the transmitted ray grazes the surface.',[['Direction','Glass to air','Air to glass'],['Final angle (°)',20,80,65,1]],(t,k,a)=>{
 let i=a*phase(t,0,.92)*rad,s=sin(i)*(k?1/1.5:1.5),r=asin(min(1,s)),x=300,y=176
 box(28,k?176:48,544,128,F);line(28,y,572,y,M);line(x,44,x,302,M,2,true)
 head((k?'Air to glass':'Glass to air')+'   ·   i = '+fmt(i/rad)+'°')
 arrow(x-126*sin(i),y-126*cos(i),x,y,B);arrow(x,y,x+126*sin(i),y-126*cos(i),Y)
 if(s<=1)arrow(x,y,x+126*sin(r),y+126*cos(r),C,4)
 text(81,86,k?'Air':'Glass',M);text(81,255,k?'Glass':'Air',M)
 foot(s>1?'Total internal reflection':'Refraction angle = '+fmt(r/rad)+'°',s>1?Y:C)
})
def('5.3','1/f = 1/dₒ + 1/dᵢ     ·     M = −dᵢ/dₒ','The film focuses parallel rays at F. In the ray diagram, move the object across F. Dashed lines show extensions behind the lens.',[['Object (cm)',4,40,15]],(t,u)=>{
 let v=u===10?Infinity:10*u/(u-10),s=min(245/max(u,20),isFinite(v)?245/abs(v):12),h=min(43,isFinite(v)?107*u/abs(v):43)
 let x=300-u*s,y=176-h,z=300+v*s,H=176+h*v/u,a=phase(t,0,.38),b=phase(t,.38,.86)
 head('Converging lens   ·   f = 10 cm');line(29,176,571,176,M);line(300,53,300,293,C,5)
 for(let j of [-2,-1,1,2]){let X=300+j*10*s;dot(X,176,4,M);text(X,abs(j)==2?225:198,abs(j)==2?'2F':'F',M,14)}
 arrow(x,176,x,y,W);line(x,y,mix(x,300,a),y,B);line(x,y,mix(x,300,a),mix(y,176,a),G)
 let w=isFinite(v)&&v>0?v*s:min(250,110*u*s/h)
 line(300,y,300+w*b,y+w*b*h/(10*s),B);line(300,176,300+w*b,176+w*b*h/(u*s),G)
 if(v<0&&t>.68){line(300,y,z,H,B,1.6,true);line(300,176,z,H,G,1.6,true)}
 if(isFinite(v)&&t>.84)arrow(z,176,z,H,R)
 foot(!isFinite(v)?'Parallel rays   ·   No finite image':(v>0?'Real':'Virtual')+'   ·   dᵢ = '+fmt(v)+' cm   ·   M = '+fmt(-v/u,2))
})
def('5.4','I = ½ I₀ cos² θ','For unpolarized input the first sheet transmits half. The second selects the field component along its gold axis. Intensity depends on the square of that projection.',[['Diagram','Follow clip','0°','60°','90°']],(t,k)=>{
 let a=(k?[0,0,60,90][k]:60*phase(t,0,.5)+30*phase(t,.66,.99))*rad,v=.5*cos(a)**2
 head('Angle between axes = '+fmt(a/rad,0)+'°');dot(154,175,107,D,3);line(154,69,154,281,C,3)
 for(let i of [-1,1])arrow(154,175,154+103*sin(a)*i,175-103*cos(a)*i,Y)
 ;[['Incident',1,W],['After sheet 1',.5,C],['After sheet 2',v,Y]].forEach(([s,n,c],i)=>{text(306,87+71*i,s,c,17,'left');bar(306,106+71*i,235,13,n,c)})
 foot('Output = '+fmt(v*100,2)+'% of incident intensity')
})
def('5.5','Bright  Δr = mλ     ·     Dark  Δr = (m + ½)λ','Crests spread from two coherent slits. The diagram shows two contributions at one screen point and their sum. Equal and opposite displacements cancel.',[['Path difference (λ)',0,3,1.5,.25],['Frequency ×',1,2,1]],(t,z,k)=>{
 let d=z*k,f=(x,u)=>sin(TAU*(2*x*k-2*t*k+u)),x=99
 head('Path difference = '+fmt(d,2)+' wavelengths')
 ;[0,1,2].forEach(i=>{let y=93+i*82;line(x,y,553,y,D);text(51,y,['S₁','S₂','Sum'][i],[C,Y,W][i]);curve(a=>[x+a*450,y-26*(i===0?f(a,0):i===1?f(a,d):f(a,0)+f(a,d))],[C,Y,W][i])})
 foot('Relative intensity = '+fmt(cos(PI*d)**2*100,0)+'% of maximum')
})

def('6.1','Eγ = hf     ·     Photon rate = P / hf','Both beams have the same power and photon speed. Count arrivals during the same time interval. Each gold photon carries twice the energy of a cyan one.',[['Beam power ×',1,3,1]],(t,p)=>{
 head('Same power, same observation time')
 for(let j of [0,1]){let y=116+113*j,n=8*p/(j+1),c=j?Y:C
 box(72,y-26,28,52,D);box(469,y-32,9,64,M);line(105,y,467,y,D)
 repeat(n,i=>{let u=(t+i/n)%1;dot(105+355*u,y,5,c)})
 text(33,y,j?'2f':'f',c,23);text(530,y,floor(t*n)+' hits',c,17)
 text(284,y-34,j?'Energy 2hf':'Energy hf',c);bar(106,y+28,354,9,floor(t*n)/n,c)}
 foot('Energy received in each full interval = '+(8*p)+' hf')
})
def('6.2','Kmax = hf − φ     ·     eVstop = Kmax','Keep frequency fixed and increase intensity. Next, lower frequency below the threshold. The graph has no measured kinetic energy below threshold.',[['Frequency (THz)',300,950,650,10],['Intensity ×',1,4,2]],(t,f,i)=>{
 let e=.0041356677*f-2,n=round(4*i*600/f);head('Metal work function = 2.00 eV')
 box(28,234,229,30,'#35546c')
 repeat(n,j=>{let a=(t*3+j/n)%1,x=39+205*((j*.618)%1);if(a<.5)dot(x,70+324*a,5,B);else if(e>0)dot(x+(a-.5)*55,232-210*(a-.5)*sqrt(e),5,Y)})
 text(139,282,'Metal surface',M);axes(311,253,253,186,'f (THz)','Kmax (eV)')
 let x=u=>311+u*.244,y=u=>253-74*u
 line(x(2/.0041356677),253,x(980),y(.0041356677*980-2),C,3);text(429,277,'f₀',C);line(x(f),255,x(f),74,D,2,true)
 if(e>0)dot(x(f),y(e),7,Y)
 foot(e>0?'Kmax = '+fmt(e,2)+' eV    ·    Vstop = '+fmt(e,2)+' V':'Below threshold   ·   No electrons emitted')
})
def('6.3','Δλ = (h / mₑc)(1 − cos θ)','The white incoming momentum equals the vector sum of the outgoing photon and the electron. The dashed arrow translates the recoil vector to close the triangle.',[['Angle (°)',0,180,60,5]],(t,a)=>{
 let h=a*rad,f=1/(2-cos(h)),u=130*f*cos(h),v=-130*f*sin(h),x=215,y=164,p=phase(t,.32,.84)
 head('Free electron initially at rest   ·   λᵢ = 2.43 pm')
 if(t<.32){arrow(70,y,x,y,W);dot(mix(70,x,t/.32),y,7,Y);dot(x,y,8,R)}
 else{arrow(x,y,x+130,y,W);arrow(x,y,x+u*p,y+v*p,C,4);arrow(x,y,x+(130-u)*p,y-v*p,R,4);if(t>.84)line(x+u,y+v,x+130,y,Y,2,true)}
 table(415,107,[['Incident',W],['Photon',C],['Electron',R]])
 text(294,292,'θ = '+a+'°',M);foot('Δλ = '+fmt(2.43*(1-cos(h)),2)+' pm')
})
def('7.1','F ∝ 1 / r²','The detector ring exaggerates rare close encounters. The red path is a head-on encounter. Compare a glancing approach with a direct hit in the enlarged model.',[['Offset',0,74,16,2]],(t,a)=>{
 head('Alpha particle   ·   Repulsive force');let pts=[],x=-245,y=-a,vx=1,vy=0
 repeat(1200,()=>{let r=hypot(x,y);vx+=.5*14*x/r**3;vy+=.5*14*y/r**3;x+=.5*vx;y+=.5*vy;if(x>=-265&&x<=264&&abs(y)<118)pts.push([300+x,177+y])})
 let n=round(t*(pts.length-1)),q=pts[n],r=hypot(q[0]-300,q[1]-177)
 line(48,177-a,554,177-a,D,2,true);bead(300,177,'+',R,14);path(pts.slice(0,n+1),C,3)
 dot(...q,7,Y);let s=clamp(48000/r**2,0,48)/r;arrow(...q,q[0]+(q[0]-300)*s,q[1]+(q[1]-177)*s,R)
 foot(a===0?'Head-on encounter   ·   Turn back':'Offset '+a+'   ·   Smaller offsets bend more')
})
def('7.2','|ΔE| = hf = hc / λ','Match each energy gap to its spectral line. In absorption the atom must start on the lower level and the photon must supply the required energy.',[['Transition','Emission','Absorption'],['Upper level',3,4,4]],(t,k,n)=>{
 let ys={2:264,3:128,4:70},x=164,v=k?phase(t,.48,.98):phase(t,.05,.55),a=ys[k?2:n],z=ys[k?n:2],c=n===3?R:B
 head('Hydrogen   ·   '+(k?'Absorb':'Emit')+' a photon')
 for(let m of [2,3,4]){line(54,ys[m],270,ys[m],M);text(90,ys[m]-17,'n = '+m,M)}
 arrow(x,a,x,mix(a,z,v),c,4);dot(x,mix(a,z,v),7,W)
 box(327,80,239,157,F);let p=n===3?513:387;line(p,95,p,221,c,t>.48?7:2);text(p,262,n===3?'656 nm':'486 nm',c)
 let u=k?phase(t,0,.48):phase(t,.55,1);if(k?t<.48:t>=.55)dot(mix(k?p:178,k?178:p,u),mix(k?160:z,k?a:160,u),6,c)
 foot('Photon energy = '+fmt(13.6*(1/4-1/(n*n)),2)+' eV')
})
def('7.3','λ = h / p','Each dot is one detection. The pattern comes from many trials. The curve shows a probability model across the screen, not a particle path.',[['Momentum ×',1,2,1,.25]],(t,p)=>{
 let f=x=>exp(-x*x/19000)*cos(x*p*PI/78)**2,n=round(t*650),j=0
 head(n+' detections   ·   Screen view');box(38,54,524,117,F)
 for(let i=0;j<n&&i<9000;i++){let x=rnd(i*3)*510-255;if(rnd(i*3+1)<f(x)){dot(300+x,62+99*rnd(i*3+2),2.15,C);j++}}
 line(44,291,555,291,M);curve(u=>[46+508*u,291-89*f((u-.5)*508)],Y,2.6,450)
 foot('Relative wavelength = '+fmt(1/p,2)+'   ·   Peak spacing follows λ')
})
def('8.1','Conserve total A and total charge','Read A as the total number of nucleons and Z as the number of protons. Follow an alpha emission and then a beta-minus transition.',[['Starting nucleus','Uranium-238','Radium-226']],(t,k)=>{
 let m=k?226:238,z=k?88:92,a=phase(t,.14,.42),b=phase(t,.61,.91)
 head(t<.5?'Step 1   ·   Alpha decay':'Step 2   ·   Beta-minus decay')
 let n=t<.14?0:t<.61?1:2
 let name=(k?['Ra','Rn','Fr']:['U','Th','Pa'])[n]
 dot(186,171,94,D);text(186,142,name,W,35,'center',700);text(186,185,'A = '+(m-(n?4:0)),C,21);text(186,216,'Z = '+(z-[0,2,1][n]),Y,21)
 if(a){bead(225+211*a,159-60*a,'α',Y,21);if(a==1)text(439,139,'A = 4, Z = 2',M)}
 if(b){bead(222+209*b,197+17*b,'e⁻',B,20);text(215+216*b,227+44*b,'Antineutrino',G)}
 foot(n===0?'Parent nucleus':n===1?'Two protons and two neutrons leave':'A neutron becomes a proton')
})
def('8.2','R(t) = B + (R₀ − B) × 2^(−t/T)','Read the dashed background first. The curve is the expected rate. Gold dots are simulated readings from one-minute counts.',[['Background',0,60,20,5],['Half-life (days)',1,4,3]],(t,b,h)=>{
 let X=u=>66+40*u,Y1=v=>280-1.22*v,r=u=>b+100*2**(-u/h)
 head(fmt(12*t)+' days   ·   Mean '+fmt(r(12*t))+' counts/min');axes(66,280,502,234,'','counts/min');text(312,300,'',M)
 for(let i=0;i<=150;i+=50)text(41,Y1(i),i,M,14)
 for(let i=0;i<=12;i+=3)text(X(i),297,i,M,15)
 line(66,Y1(b),550,Y1(b),R,2,true);curve(u=>[X(u*12),Y1(r(u*12))],C,3,150,t)
 repeat(floor(24*t)+1,i=>{let v=r(i/2);dot(X(i/2),Y1(max(0,v+sqrt(v)*(rnd(i)+rnd(i+31)+rnd(i+76)-1.5)*1.8)),4,Y)})
 dot(X(12*t),Y1(r(12*t)),6,C);foot('Background = '+b+'    ·    Net = '+fmt(r(12*t)-b))
})
def('8.3','Magnetic force = |q|vB sin θ','B points into the page. Compare the paths. Each path uses its own time scale. The absorber settings illustrate relative detector signals.',[['View','Magnetic field','Paper','Aluminium','Thick lead']],(t,k)=>{
 head(k?'Transmission   ·   Schematic signals':'Radiation in a magnetic field')
 if(!k){field(60,74,460,211);let a=t*1.8;let ends=[[64+1250*sin(.36*t),176-1250*(1-cos(.36*t))],[64+103*sin(a),176+103*(1-cos(a))],[64+440*t,176]]
 ;[u=>[64+1250*sin(.36*u),176-1250*(1-cos(.36*u))],u=>[64+103*sin(1.8*u),176+103*(1-cos(1.8*u))],u=>[64+440*u,176]].forEach((fn,i)=>{let c=[Y,B,C][i];curve(fn,c,3,100,t);dot(...ends[i],6,c)})
 foot('Gold α     /     Blue β⁻     /     Cyan γ',W)}
 else{box(259,55,30*k,238,D);[Y,B,C].forEach((c,i)=>{let y=95+i*77,v=[[0,.92,.98],[0,.04,.84],[0,0,.22]][k-1][i];text(54,y,['α','β⁻','γ'][i],c,22);repeat(10,j=>{let x=83+327*((t*1.7+j*.1)%1);if(x<260||j<round(v*10))dot(x,y,4,c)});bar(435,y-8,117,16,v,c)});foot('Actual transmission depends on energy and thickness')}
})
def('8.4','Total binding energy = A × (BE/A)','Compare the summed binding energies for the whole reaction. The graph shows the general trend. The bars use rounded energies. A free neutron contributes no binding energy.',[['Example','D + T fusion','Heavy nucleus splitting']],(t,k)=>{
 head('Binding energy per nucleon');axes(62,274,501,221,'mass number A','MeV per nucleon')
 let val=k?[7.6,8.5]:[10.7/5,28.3/5],u=phase(t,.2,.82)
 let points=[[66,271],[78,246],[91,200],[106,122],[153,111],[200,92],[310,99],[395,106],[531,117]]
 path(points,M,3);text(227,70,'Iron region',M,15)
 let start=k?[531,117]:[78,246],end=k?[310,99]:[106,122]
 arrow(...start,...end,C,3);dot(mix(start[0],end[0],u),mix(start[1],end[1],u),7,Y)
 text(318,148,k?'Illustrative split   ·   236 nucleons':'D + T → He-4 + neutron',W)
 let n=k?236:5
 ;[['Before',val[0],B],['After',val[1],C]].forEach(([label,e,c],i)=>{let y=186+34*i;text(212,y,label,c,16,'right');bar(231,y-7,170,14,e/9*(i?u:1),c);if(!i||u===1)text(411,y,fmt(e*n)+' MeV',W,16,'left')})
 foot(t<.82?'Bars show total binding energy':'Energy released ≈ '+fmt((val[1]-val[0])*n)+' MeV')
})
def('8.5','Steady chain reaction   ·   k = 1','In this simplified model k is the average number of subsequent fissions per fission. Compare energy per event separately from energy per unit mass.',[['Model','Steady','Growing','Dying out','Fusion']],(t,k)=>{
 if(k===3){head('Fusion   ·   Binding energy increases');let a=phase(t,.12,.56),b=phase(t,.56,1)
 if(t<.56){bead(88+183*a,171,'D',B,23);bead(512-183*a,171,'T',Y,25)}else{bead(300-72*b,171,'He',C,32);bead(300+215*b,171,'n',W,14)}
 foot(t<.56?'Deuterium + tritium':'Helium-4 + neutron   ·   17.6 MeV released');return}
 head(['One successor per event','Two successors per event','No successor after the first event'][k])
 let ctr=(i,j)=>[78+i*142,61+(j+.5)*220/(k===1?2**i:1)]
 for(let i=0;i<4;i++){let n=k===1?2**i:k===2&&i?0:1;repeat(n,j=>{let [x,y]=ctr(i,j),a=clamp(t*3.2-i+1)
 if(i&&a>0){let [u,v]=ctr(i-1,floor(j/2));line(u,v,mix(u,x,a),mix(v,y,a),C);dot(mix(u,x,a),mix(v,y,a),4,W)}
 if(a===1)dot(x,y,10,Y)})
 text(78+i*142,299,t*3.2>=i?n:'–',M)}
 foot('Fissions in successive generations')
})
def('8.6','u = +⅔ e     ·     d = −⅓ e','Follow a neutron through beta-minus decay. Count the quark charges, then include the electron and electron antineutrino to check the entire reaction.',[],t=>{
 let b=t>=.5;head(b?'Proton and emitted particles':'Neutron   ·   udd')
 dot(212,169,107,D,3)
 ;[['u',R],['d',B],b?['u',R]:['d',B]].forEach(([ch,c],i)=>{let a=-PI/2+TAU*i/3;bead(212+61*cos(a),169+61*sin(a),ch,c,30)})
 let p=phase(t,.5,.92)
 if(b){bead(258+186*p,150-42*p,'e⁻',Y,21);text(264+183*p,196+34*p,'Antineutrino',G)}
 else{dot(159,199,32+6*sin(5*PI*t)**2,Y,2);text(436,171,'d changes to u',Y)}
 foot(b?'Total charge = +1e − 1e + 0 = 0':'Total charge = +⅔ e − ⅓ e − ⅓ e = 0')
})

def('9.1','Q = mcΔT     ·     Q = mL during a phase change','Gold dots follow energy through the spoon. Cyan shows convection, white shows escaping vapour and red represents radiation. Compare energy loss with heating at constant pressure.',[['Diagram','Open cup','Lidded cup','Heating curve']],(t,k)=>{
 if(k===2){head('Heating a pure substance at constant pressure');axes(63,276,486,216,'energy added','temperature')
 let f=u=>[69+455*u,267-290*(min(u,.29)+max(0,u-.68))]
 curve(f,D,4);curve(f,C,4,120,t);dot(...f(t),8,Y);text(289,152,'Phase change',Y)
 foot(t>=.29&&t<=.68?'Energy rises while temperature stays fixed':'Within a phase, temperature rises');return}
 head(k?'A tight lid limits evaporation':'Heat can leave by several routes')
 box(188,142,199,112,D);path([[181,113],[181,261],[394,261],[394,113]],M,8)
 if(k)box(163,100,249,15,W)
 line(264,232,138,67,W,7)
 repeat(6,i=>{let a=(2*t+i/6)%1;dot(264-126*a,232-165*a,5,Y);dot(297+62*cos(a*TAU),197-42*sin(a*TAU),5,C)
 if(!k)dot(263+i*20,134-78*a,4,W)})
 repeat(3,i=>curve(u=>[403+130*u,150+i*38+6*sin(17*u-28*t)],R,2))
 text(90,165,'Conduction',Y);text(461,113,'Radiation',R);text(289,288,'Convection',C)
 foot(k?'Wall losses continue':'Evaporation carries energy away')
})
def('9.2','PV = NkT     ·     vᵣₘₛ ∝ √T','The film switches from 300 K to 1,200 K at fixed volume. The molecules are shown in slow motion. Compare the temperature, typical speed and pressure ratios.',[['Diagram','Follow clip','300 K','600 K','1,200 K']],(t,k)=>{
 let a=k?[0,1,2,4][k]:t<.5?1:4,b=sqrt(a)
 head('Fixed volume   ·   Same gas and particle count')
 ;[['Temperature',a,Y],['RMS speed',b,C],['Pressure',a,B]].forEach(([s,v,c],i)=>{let y=96+i*70;text(154,y,s,c,17,'right');bar(173,y-8,292,16,v/4,c);text(527,y,'× '+fmt(v,2),W)})
 let u=k?t*b:min(t,.5)+max(0,t-.5)*2
 dot(72+455*(1-abs(2*((u*2)%1)-1)),286,8,a>1?Y:C)
 foot('Temperature = '+a*300+' K')
})
def('9.3','I = V / R     ·     Parallel branches share voltage','Watch both endpoints of each resistor. Bending a wire cannot change which nodes it connects. Compare the two branch currents.',[['R₂ (Ω)',3,12,6],['Battery (V)',6,18,12]],(t,r,v)=>{
 head('Parallel resistors   ·   Supply '+v+' V');let a=sin(PI*t)**2
 box(268,274,64,37,D);text(300,293,'+   −',W,23)
 path([[268,293],[86,293],[86,178]],R,3);path([[332,293],[514,293],[514,178]],B,3)
 for(let j of [0,1]){let y=j?211:101,x=300+(j?106:-100)*a,m=j?r:6,c=j?Y:C
 path([[86,178],[86,y],[x-43,y]],R,3);path([[514,178],[514,y],[x+43,y]],B,3)
 box(x-43,y-17,86,34,c);text(x,y,m+' Ω',N,18,'center',600)
 text(x,y-38,fmt(v/m,2)+' A',c);dot(86,178,7,R);dot(514,178,7,B)
 repeat(4,i=>{let p=91+418*((t*v/m+i/4)%1);if(abs(p-x)>48)dot(p,y,4,W)})}
 foot('Total current = '+fmt(v/6+v/r,2)+' A')
})
def('9.4','L = nλ / 2     ·     fₙ = nv / (2L)','The thin waves travel in opposite directions. Time is scaled to two cycles per run. The thick line is their sum. Switch to a moving source and compare wavefront spacing ahead and behind.',[['Mode','Standing wave','Moving source'],['Harmonic',1,5,3]],(t,k,n)=>{
 if(k){head('Source moves right   ·   Constant wave speed');repeat(11,i=>{let a=t-i/10;if(a>0)dot(216+9.4*i,175,139*a,C,1.6)});dot(216+94*t,175,9,Y);arrow(230+94*t,175,282+94*t,175,Y);foot('Closer crests ahead   ·   Higher observed frequency');return}
 head('Harmonic '+n+'   ·   Fixed ends');line(50,175,550,175,D)
 for(let sign of [-1,1])curve(u=>[50+500*u,175-48*sin(n*PI*u+sign*TAU*2*t)],sign===1?B:Y,1.6)
 curve(u=>[50+500*u,175-96*sin(n*PI*u)*cos(TAU*2*t)],C,4,200)
 repeat(n+1,i=>dot(50+500*i/n,175,6,R));foot((n-1)+' internal nodes   ·   Red dots stay fixed')
})
def('9.5','g = GM / r²     ·     Fᵦ = ρgVdisplaced','The red arrow points toward the focus and green shows velocity. Compare equal time steps on the ellipse. Switch to the separate buoyancy example to see displaced volume.',[['Diagram','Orbit','Buoyancy']],(t,k)=>{
 if(k){head('Object lowered slowly into water');box(59,139,482,155,D);let y=46+125*t,h=clamp(y+89-139,0,89);box(241,y,118,89,Y);box(241,y+89-h,118,h,C);arrow(300,y+44,300,y+44-h*.98,W,4);foot('Submerged = '+fmt(100*h/89,0)+'%    ·    Buoyant force ∝ displaced volume');return}
 function pt(u){let l=PI+TAU*u,e=l;repeat(8,()=>e-=(e-.5*sin(e)-l)/(1-.5*cos(e)));return [300+143*cos(e),176-143*sqrt(.75)*sin(e),e]}
 head('Orbit seen face-on   ·   Equal time intervals')
 curve(pt,D,3,240);repeat(24,j=>dot(...pt(j/24).slice(0,2),3,M));let [x,y,e]=pt(t),r=1-.5*cos(e),a=1/r
 dot(371.5,176,15,Y);dot(x,y,8,C);arrow(x,y,x-34*sin(e)*a,y-34*sqrt(.75)*cos(e)*a,G);arrow(x,y,x+21*(371.5-x)*a**3/143,y+21*(176-y)*a**3/143,R)
 foot('Distance = '+fmt(r,2)+' a   ·   a is the semi-major axis')
})
def('9.6','Mean absorbed flux = (1 − α) S / 4','The gold rim outlines the cross-section facing the Sun. The energy budget averages over the whole sphere. In the spectrum view, higher temperatures shift the peak to shorter wavelengths.',[['Model','Solar balance','Star spectrum'],['Albedo (%)',0,100,30,5]],(t,k,p)=>{
 if(k){let T=3000+5000*t,l=2898000/T
 head('Blackbody   ·   '+round(T)+' K');axes(58,277,502,211,'wavelength (nm)','relative intensity')
 let f=u=>{let x=max(.01,1800*u/l);return [58+490*u,277-163*(exp(4.965)-1)/(x**5*(exp(4.965/x)-1))]}
 curve(f,Y,3,260);dot(...f(l/1800),6,W);foot('Peak wavelength = '+round(l)+' nm');return}
 head('Intercept sunlight, then average over the sphere')
 dot(139,163,73,Y);text(139,164,'πR²',N,25,'center',700);arrow(229,163,343,163,M)
 for(let j=0;j<4;j++){let x=415+j%2*101,y=107+floor(j/2)*111;dot(x,y,46,D);dot(x,y,46*sqrt(clamp(4*t-j)*(1-p/100)),C)}
 text(139,271,'One disk',M);text(467,294,'Surface area = 4πR²',M)
 foot('Absorbed mean = '+fmt((1-p/100)/4,3)+' S')
})
