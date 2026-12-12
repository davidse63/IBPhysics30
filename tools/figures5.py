from math import *
from html import escape
from collections import defaultdict
figs=defaultdict(list)
N,T,R,B,G='#193950','#00786e','#b64523','#295fba','#879eab'
def t(x,y,s,c=N,z=17):
 return f'<text x="{x}" y="{y}" fill="{c}" font-size="{z}" text-anchor="middle">{escape(str(s))}</text>'
def path(d,c=N,dash=False,w=2):
 return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-dasharray="{"6 5" if dash else "none"}"/>'
def l(x,y,u,v,c=N,d=False):return path(f'M{x} {y}L{u} {v}',c,d)
def a(x,y,u,v,c=T):
 r=atan2(v-y,u-x)
 return l(x,y,u,v,c)+''.join(l(u,v,u-10*cos(r+b),v-10*sin(r+b),c) for b in [-.46,.46])
def dot(x,y,c=T,r=5):return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'
def box(x,y,w,h,c='#def1ef'):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" stroke="{N}"/>'
def row(*items):return ''.join(items)
def curve(pts,c=T):return path('M'+' L'.join(f'{x:.2f} {y:.2f}' for x,y in pts),c)
def axes(x,y,w,h):return a(x,y,x+w,y,N)+a(x,y,x,y-h,N)
def put(key,title,s):
 figs[key].append((title,f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 252" width="720" height="252" font-family="Arial,sans-serif"><title>{escape(title)}</title><rect width="720" height="252" fill="#f5f9fb"/>{s}</svg>'))
put('1.2','One velocity graph, two measurements',box(80,132,400,68)+path('M80 132 L480 64 V132 Z',R)+axes(80,200,470,170)+l(80,132,480,64,B)+t(87,22,'v (m/s)')+t(531,224,'t (s)')+t(61,137,2)+t(61,69,4)+t(480,223,4)+t(80,223,0)+t(272,171,'8 m displacement')+t(394,121,'+ 4 m',R)+t(613,65,'Rise = 2 m/s',R)+t(613,98,'Run = 4 s',R)+t(610,151,'Slope = 0.5 m/s²',B))
put('1.3','A photograph every second',curve([(60+100*i/10,204-17*(i/10)*(6-i/10)) for i in range(61)])+row(*(dot(60+100*i,204-17*i*(6-i))+l(60+100*i,204-17*i*(6-i),60+100*i,210,G,True)+t(60+100*i,234,f'{i} s') for i in range(7)))+a(360,51,410,51,B)+a(360,55,360,112,R)+t(458,55,'vₓ',B)+t(381,107,'g',R)+t(360,25,'Equal horizontal steps • zero vertical speed at the top')+row(*(a(x,119,x+50,119,B)+a(x,119,x,y,T) for x,y in [(160,85),(560,153)]))+t(360,183,'No drag'))
put('1.4','Choose the box, then isolate it',box(93,122,108,52)+l(35,174,293,174)+l(201,147,303,147)+t(148,154,'Box')+t(254,133,'rope')+t(158,208,'Rough floor')+a(312,146,354,146,G)+dot(502,131,N,7)+a(502,131,502,51)+a(502,131,502,211,R)+a(502,131,635,131,B)+a(502,131,420,131,R)+t(502,35,'Floor pushes up')+t(502,235,'Earth pulls down',R)+t(422,115,'Friction',R)+t(636,115,'Tension',B))
put('1.5','A displacement resolved east and north',a(125,191,525,191,B)+a(525,191,525,31,R)+a(125,191,525,31)+t(325,219,'10 m east',B)+t(601,114,'4 m north',R)+t(277,95,'10.8 m',T)+path('M205 191 A80 80 0 0 0 199.28 161.29')+t(247,177,'21.8°'))
put('1.7','The instant the string breaks',path('M322 138 A96 96 0 1 1 321.99 137',B)+dot(226,138)+l(226,138,322,138,G)+dot(322,138,R,8)+a(322,138,322,19)+a(322,138,231,138,R)+t(248,163,'Net force',R)+t(452,39,'Tangent at release',T)+t(511,115,'Before release, tension turns v')+t(511,149,'After release, no horizontal force')+t(511,183,'Top view • smooth table'))
put('2.1','Two stops with equal impulse',axes(75,205,562,178)+box(76,65,125,139,'#f9ddcf')+path('M76 135 H326 V205 H76 Z',T,False,3)+t(80,20,'|F| (N)')+t(650,228,'t (s)')+t(45,70,'600')+t(45,141,'300')+t(201,226,'0.1')+t(326,226,'0.2')+t(75,226,0)+t(480,67,'Short stop    600 N × 0.10 s',R)+t(480,108,'Airbag model    300 N × 0.20 s',T)+t(510,166,'Each area = 60 N·s'))
put('2.2','Sticking together at two mass ratios',row(*(t(176,y-40,'Before • target at rest')+t(148,y-12,'4 m/s',T,14)+box(50,y-25,60,44)+t(80,y+3,'1 kg')+a(115,y,185,y)+box(202,y-25,60*m,44)+t(202+30*m,y+3,f'{m} kg')+box(410,y-25,(m+1)*49,44)+t(410+(m+1)*24.5,y+3,f'{m+1} kg')+a(413+(m+1)*49,y,413+(m+1)*49+140/(1+m),y)+t(538,y-40,f'After • {4/(1+m):g} m/s')+t(532,y+42,f'K remaining = {100/(1+m):g}%',R) for m,y in [(1,69),(3,192)])))
put('2.3','Join momentum arrows head to tail',a(172,202,412,202,B)+a(412,202,412,22,R)+a(172,202,412,22)+t(292,229,'4 east',B)+t(465,111,'3 north',R)+t(225,95,'5 total',T)+t(586,172,'Units of kg·m/s')+t(586,208,'East →     North ↑')+t(288,189,'36.9°'))
def q(x,y,sign):return dot(x,y,R if sign=='+' else B,16)+t(x,y+6,sign,'white',20)
put('3.1','Contact with an identical neutral conductor',row(*(t(x,41,name)+dot(x-d,119,N,40)+dot(x+d,119,N,40)+t(x-d,125,s,'white',20)+t(x+d,125,v,'white',20)+t(x,207,n) for x,d,name,s,v,n in [(118,56,'1   Separate','−4e','0','Excess on left'),(360,40,'2   Touch','−2e','−2e','Electrons move →'),(602,56,'3   Separate','−2e','−2e','Equal shares')])))
put('3.1','Induction with a negative rod',row(*(t(x,35,n)+dot(x,122,N,45)+t(x,127,s,'white',19)+(box(x-88,72,22,100)+t(x-77,127,'−') if i<3 else '')+t(x,217,b) for i,(x,n,s,b) in enumerate([(100,'1   Approach','+    −','Polarize'),(277,'2   Ground','+','Electrons leave'),(459,'3   Disconnect','+','Rod still near'),(632,'4   Remove rod','+','Net positive')])))+a(322,122,357,122,R)+l(358,108,358,136)+t(342,99,'e⁻',R))
put('3.2','Where can two positive sources cancel?',l(80,146,640,146,G)+q(80,146,'+')+q(640,146,'+')+t(80,187,'+Q')+t(640,187,'+4Q')+dot(267,146)+a(267,135,377,135,B)+a(267,157,157,157,R)+t(310,113,'From +Q',B)+t(214,186,'From +4Q',R)+t(174,62,'r')+t(453,62,'2r')+path('M80 85 V72 H640 V85 M267 72 V85')+t(267,221,'Net E = 0'))
put('3.3','Same location, different test charge',row(*(a(80,y,630,y,G)+q(350,y,s)+a(350,y-31,end,y-31,c)+t(end,y-43,'Force',c)+t(655,y+5,'E') for y,s,end,c in [(90,'+',485,R),(202,'−',215,B)])))
put('3.4','Moving right through a 6 V drop',box(53,40,12,170)+box(345,40,12,170)+t(59,28,'+6 V')+t(351,28,'0 V')+a(80,122,331,122,G)+t(201,111,'E')+q(122,68,'+')+q(267,177,'−')+a(143,68,242,68,R)+a(246,177,147,177,B)+t(274,74,'F',R)+t(134,199,'F',B)+axes(434,190,225,155)+l(434,45,633,190,T)+t(409,42,'V')+t(663,214,'x')+t(355,237,'Same displacement      +e loses 6 eV      −e gains 6 eV'))
def plates():return box(96,35,528,7)+box(96,212,528,7)+t(355,25,'+    +    +    +    +    +    +    +')+t(355,243,'−    −    −    −    −    −    −    −')
put('3.5','A uniform field separates opposite charges',plates()+row(*(a(x,57,x,196,G) for x in range(140,600,100)))+a(18,127,96,127)+l(96,127,620,127,G,True)+row(*(curve([(96+5*i,127+k*.007*i*i) for i in range(105)],c)+t(659,133+k*75,s,c) for k,c,s in [(1,R,'+q'),(-1,B,'−q')]))+t(74,101,'v')+t(655,132,'E ↓'))



def ring(x,y,r,c=T):return path(f'M{x+r} {y}a{r} {r} 0 1 0 -{2*r} 0a{r} {r} 0 1 0 {2*r} 0',c)
put('4.1','Right hand rules • conventional current',ring(108,119,65)+ring(108,119,15,N)+dot(108,119,N)+a(120,54,96,54)+t(108,28,'Straight wire')+t(108,220,'I out • B circles')+ring(322,119,65,B)+a(334,54,310,54,B)+ring(322,119,15,N)+dot(322,119,N)+t(322,28,'Single loop')+t(322,220,'I circles • B out')+t(558,28,'Solenoid section')+row(*(t(x,83,'⊙',B,23)+t(x,175,'⊗',B,23) for x in range(460,666,40)))+a(448,120,668,120)+t(558,220,'B along the axis →'))
put('4.2','Into-page field × • same initial velocity',row(*(t(x,y,'×',G) for x in range(65,680,80) for y in range(32,245,48)))+q(175,128,'+')+q(493,128,'−')+a(194,128,277,128,B)+a(512,128,595,128,B)+a(175,110,175,47,R)+a(493,147,493,211,R)+path('M175 128 A95 95 0 0 0 270 33 M493 128 A95 95 0 0 1 588 223',T,True)+t(153,52,'F',R)+t(470,209,'F',R)+t(249,113,'v',B)+t(566,113,'v',B))
put('4.3','Positive charge • E down • B into the page',plates()+row(*(t(x,y,'×',G) for x in range(145,530,55) for y in [76,110,157,189]))+q(95,126,'+')+row(*(curve([(112+i*4,126+k*.006*i*i) for i in range(101)],c)+t(576,132+k*60,s,c) for k,c,s in [(-1,B,'v > E/B'),(0,T,'v = E/B'),(1,R,'v < E/B')]))+a(46,86,46,176,G)+t(45,69,'E'))
put('4.4','Parallel wires • compare the force on each',row(*(a(x-95,194,x-95,53,B)+a(x+95,194 if k==1 else 53,x+95,53 if k==1 else 194,B)+a(x-95,127,x-95+62*k,127,R)+a(x+95,127,x+95-62*k,127,R)+t(x,31,n)+t(x,226,w,R) for x,k,n,w in [(180,1,'Same current direction','Attract'),(540,-1,'Opposite directions','Repel')])))
put('4.5','View the closed loop from the magnet',row(*(t(x,29,n)+box(x-100,73,82,40)+t(x-59,99,'S     N')+ring(x+57,92,34)+t(x,179,f,T)+t(x,219,i,B) for x,n,f,i in [(119,'Approach','Induced B left','Counterclockwise'),(360,'Hold still','No flux change','No induced current'),(601,'Withdraw','Induced B right','Clockwise')]))+a(22,130,104,130,R)+a(584,130,502,130,R)+dot(176,92)+t(658,100,'×',T,26))
def rays(x,deg,out,name):
 s=l(x-108,122,x+108,122)+l(x,32,x,212,G,True)+t(x,21,name)+a(x-98*sin(radians(deg)),122-98*cos(radians(deg)),x,122,B)
 def arc(deg,sign,c):
  return curve([(x+sign*35*sin(radians(i)),122+sign*35*cos(radians(i))) for i in range(int(deg)+1)],c)
 s+=arc(deg,-1,B)+t(x-79,48,str(deg)+'°',B)
 if out is not None:s+=a(x,122,x+100*sin(radians(out)),122+100*cos(radians(out)))+arc(out,1,T)+t(x+74,207,str(out)+'°',T)
 else:s+=a(x,122,x+85,73,R)+t(x+65,58,'60°',R)
 return s
put('5.2','Angles from the dashed normal',rays(120,30,19.5,'Air to glass')+rays(360,41.8,90,'Glass to air')+rays(600,60,None,'Glass to air')+t(120,238,'Toward normal')+t(360,238,'Critical incidence')+t(600,238,'Total reflection'))
def lens(u):
 v=80*u/(u-80);x=370;y=130;h=30;X=x+v;Y=y+h*v/u
 s=l(37,y,688,y,G)+l(x,21,x,230,T)+a(x-u,y,x-u,y-h,N)+a(X,y,X,Y,R)+l(x-u,y-h,x,y-h,B)+l(x-u,y-h,x,y,T)
 for d in [-160,-80,80,160]:s+=l(x+d,125,x+d,135)+t(x+d,153,'2F' if abs(d)==160 else 'F')
 if v<0:s+=l(X,Y,x,y-h,B,True)+l(X,Y,x,y,T,True)+a(x,y-h,510,152.5,B)+a(x,y,510,217.5,T)
 else:s+=l(x,y-h,X,Y,B)+l(x,y,X,Y,T)
 return s+t(x-u,87 if v>0 else 36,'Object')+t(X,Y+(26 if v>0 else -15),'Image',R)+t(359,244,f'Object distance = {u/8:g} cm      f = 10 cm      Image distance = {v/8:g} cm')
put('5.3','Beyond 2F • real, inverted and smaller',lens(240))
put('5.3','Inside F • virtual, upright and larger',lens(48))
put('5.4','Unpolarized light through two polarizers',row(*(a(48,y,144,y) for y in [97,123,149]))+box(148,58,22,130)+box(391,58,22,130)+a(269,172,269,74,B)+a(269,74,269,172,B)+a(462,122,514,122)+a(578,147,665,97,R)+a(665,97,578,147,R)+t(159,36,'Vertical axis')+t(403,36,'60° from vertical')+t(87,222,'I₀')+t(268,222,'I₀ / 2',B)+t(602,222,'I₀ / 8',R))
put('5.5','Paths to the same point on the screen',path('M99 19 V66 M99 79 V171 M99 184 V235')+l(99,73,564,60,B)+l(99,178,564,60,T)+dot(564,60,R)+t(590,65,'P')+t(63,79,'S₁')+t(63,184,'S₂')+t(319,52,'r₁',B)+t(321,149,'r₂',T)+t(315,219,'Compare |r₂ − r₁| with λ')+row(*(box(622,y,44,12,'#ffe593' if y%40==14 else N) for y in range(14,240,20)))+t(578,143,'Screen'))
put('5.5','Add the displacements at a bright or dark fringe',row(*(curve([(x+i,112+26*sin(i*pi/60)) for i in range(241)],T)+curve([(x+i,112+k*26*sin(i*pi/60)) for i in range(241)],R if k<0 else T)+curve([(x+i,188+(1+k)*18*sin(i*pi/60)) for i in range(241)],B)+t(x+120,32,title)+t(x+120,64,desc)+t(x+120,244,result,B) for x,k,title,desc,result in [(58,1,'Bright • Δr = λ','Crests coincide','Sum • twice the amplitude'),(418,-1,'Dark • Δr = λ/2','Crest meets trough','Sum • zero')])))
put('6.2','Change one property of the light at a time',row(*(t(x,30,n)+box(x-103,158,206,23)+row(*(a(x-83+j*36,72,x-56+j*36,155,c) for j in range(m)))+row(*(a(x-56+j*36,152,x-35+j*36,108,T) for j in range(e)))+t(x,219,w) for x,n,c,m,e,w in [(120,'Below threshold',B,5,0,'No electrons'),(360,'Above threshold',R,2,2,'Emission'),(600,'Same f, brighter',R,5,5,'Same maximum K')])))
put('6.2','Maximum kinetic energy versus frequency',axes(103,193,544,161)+t(55,36,'Kₘₐₓ')+t(661,213,'f')+l(261,193,603,39,T)+dot(261,193,R)+t(261,222,'f₀ = φ/h',R)+t(179,131,'No emission')+path('M375 142 H527 V73.2',B,True)+t(453,165,'Δf',B)+t(552,114,'ΔK',B)+t(369,56,'Slope = h'))
put('6.3','Compton scattering from a free electron at rest',a(53,128,334,128,B)+dot(337,128)+a(337,128,475,33,T)+a(337,128,566,202,R)+t(157,106,'Incoming photon',B)+t(578,37,'Longer λ',T)+t(523,229,'Recoil electron',R)+t(241,184,'Collision'))
put('7.1','Thin foil • compare predictions with observations',box(333,15,13,212)+row(*(a(45,y,331,y,B) for y in [49,82,115,148,181]))+row(*(a(346,y,658,y) for y in [49,82,115]))+a(346,148,622,194)+a(338,181,201,226,R)+t(510,31,'Most pass straight')+t(515,221,'Some deflect')+t(111,230,'Rare return',R)+t(250,24,'α beam'))
put('7.2','Hydrogen emission lines • two routes to n = 2',row(*(l(51,y,298,y)+t(329,y+6,'n = '+str(n)) for y,n in [(36,4),(85,3),(210,2)]))+a(117,36,117,210,B)+a(217,85,217,210,R)+box(394,79,295,85,N)+path('M458 81 V162','#59bfff',False,6)+path('M626 81 V162','#ff7754',False,6)+t(458,193,'486 nm',B)+t(626,193,'656 nm',R)+t(538,48,'Wavelength increases →')+t(176,240,'Energy increases ↑'))
put('8.4','Binding energy per nucleon • schematic',axes(80,205,586,170)+curve([(80,205),(89,157),(100,83),(135,64),(209,47),(284,50),(440,61),(616,75)])+a(114,124,189,72,B)+a(603,100,433,83,R)+t(174,154,'Fusion',B)+t(532,129,'Fission',R)+t(222,29,'Iron region')+t(42,44,'BE/A')+t(646,232,'A')+t(388,181,'Higher BE/A means tighter binding'))
put('9.2','Heat a sealed rigid box • same number of particles',row(*(box(x,44,259,151)+t(x+129,28,label)+row(*(dot(x+i,44+j)+a(x+i,44+j,x+i+k*u,44+j+k*v,B) for i,j,u,v in [(32,31,18,8),(85,106,12,-19),(143,39,-15,14),(205,79,21,-11),(177,128,-28,-6),(48,71,-10,15)]))+t(x+129,224,caption) for x,k,label,caption in [(55,1,'300 K','Pressure P'),(405,2,'1200 K','Pressure 4P')])))

