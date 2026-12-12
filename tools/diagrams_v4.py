"""Purpose-built teaching figures. Coordinates are schematic unless axes state values."""
import math
from reportlab.graphics.shapes import Drawing, Line, Rect, Circle, Ellipse, String, PolyLine
from reportlab.lib.colors import HexColor, white
from reportlab.pdfbase.pdfmetrics import stringWidth

INK=HexColor('#183d4c');TEAL=HexColor('#227f75');RED=HexColor('#bc573a');BLUE=HexColor('#376caa');PALE=HexColor('#edf5f5');GOLD=HexColor('#af7b16')

def text(d,x,y,s,size=10,color=INK):
    d.add(String(x,y,s,fontName='KevinArial',fontSize=size,fillColor=color))
def line(d,x1,y1,x2,y2,color=INK,width=1.4,dash=None):
    d.add(Line(x1,y1,x2,y2,strokeColor=color,strokeWidth=width,strokeDashArray=dash))
def arrow(d,x1,y1,x2,y2,color=TEAL,width=1.7):
    line(d,x1,y1,x2,y2,color,width);a=math.atan2(y2-y1,x2-x1)
    for q in (-.45,.45):line(d,x2,y2,x2-7*math.cos(a+q),y2-7*math.sin(a+q),color,width)
def dot(d,x,y,r=6,color=TEAL,label=None):
    d.add(Circle(x,y,r,fillColor=color,strokeColor=color))
    if label:text(d,x-3,y-3,label,9,white)
def box(d,x,y,w,h,label=None,color=PALE):
    d.add(Rect(x,y,w,h,fillColor=color,strokeColor=HexColor('#a7bec1'),strokeWidth=.8))
    if label:text(d,x+8,y+h-17,label,11)
def curve(d,points,color=TEAL,width=2):d.add(PolyLine(points,strokeColor=color,strokeWidth=width,fillColor=None))
def axes(d,x,y,w,h,xlabel,ylabel):
    arrow(d,x,y,x+w,y,INK);arrow(d,x,y,x,y+h,INK);text(d,x+w-60,y-18,xlabel,9);text(d,x-15,y+h+5,ylabel,9)
def title(d,s):text(d,5,d.height-17,s,11)

def diagrams():
    out={}
    def save(subject,cid,d,caption):out.setdefault((subject,cid),[]).append((d,caption))
    P='Physics';C='Chemistry'

    d=Drawing(499,202);title(d,'ACCURACY AND PRECISION ANSWER DIFFERENT QUESTIONS')
    for cx,kind,pts in [(83,'Precise, biased',[(22,18),(25,19),(23,23),(28,22)]),(249,'Scattered, near centre',[(-22,5),(13,21),(-4,-19),(17,-13)]),(415,'Precise, near centre',[(-3,1),(1,3),(4,-2),(-2,-3)])]:
        for r in (15,30,45):d.add(Circle(cx,105,r,fillColor=None,strokeColor=HexColor('#b5c7cb')))
        line(d,cx-48,105,cx+48,105,color=HexColor('#b5c7cb'));line(d,cx,57,cx,153,color=HexColor('#b5c7cb'))
        for dx,dy in pts:dot(d,cx+dx,105+dy,3,RED)
        text(d,cx-65,34,kind,10)
    text(d,10,8,'Centre = reference value. Dots = repeated readings; the drawing is an analogy, not measurement data.',9)
    save(P,'1.1',d,'Read the spread and the centre separately. A tight cluster can be consistently wrong. Use repeats to investigate random spread, and a reference/calibration check to investigate systematic bias.')

    d=Drawing(499,221);title(d,'PROJECTILE: ONE MOTION, TWO COMPONENT ACCOUNTS')
    arrow(d,38,33,475,33,INK);arrow(d,38,33,38,193,INK)
    pts=[(55+360*t,55+400*t*(1-t)) for t in [j/80 for j in range(81)]];curve(d,pts)
    for t in (.15,.5,.85):
        x,y=55+360*t,55+400*t*(1-t);dot(d,x,y,4)
        arrow(d,x,y,x+49,y,BLUE)
        vy=45*(1-2*t)
        if vy:arrow(d,x,y,x,y+vy,TEAL)
        arrow(d,x+9,y-8,x+9,y-38,RED)
    text(d,198,181,'At the top: vy=0, vx remains',10);text(d,254,52,'Red arrows: acceleration g downward',9,RED)
    text(d,50,10,'No air resistance: ax=0; ay=-g. Blue horizontal velocity arrows are equal.',9)
    save(P,'1.3',d,'Follow the same flight in two directions: horizontal velocity stays constant while vertical velocity changes. Gravity still acts at the top. Use the vertical equation to find time, then reuse that time horizontally.')

    d=Drawing(499,218);title(d,'FREE-BODY DIAGRAM: FORCES ON ONE CHOSEN BLOCK')
    line(d,30,78,465,78);box(d,215,78,62,43,'block')
    arrow(d,246,122,246,184,BLUE);text(d,259,167,'normal N',10,BLUE)
    arrow(d,246,78,246,17,RED);text(d,259,26,'weight mg',10,RED)
    arrow(d,278,100,402,100,TEAL);text(d,327,113,'pull F',10,TEAL)
    arrow(d,215,100,130,100,GOLD);text(d,108,114,'friction f',10,GOLD)
    text(d,15,152,'Vertical balance: N=mg',10);text(d,15,133,'only for this horizontal setup.',9)
    text(d,325,47,'Horizontal: F-f=ma',10);text(d,325,29,'Do not draw an extra ma force.',9)
    save(P,'1.4',d,'Choose the block before drawing arrows. The four arrows are interactions acting on it; ma describes the effect of their resultant. Arrow lengths here are schematic. Use separate horizontal and vertical equations.')

    d=Drawing(499,200);title(d,'ENERGY CAN CHANGE STORE WITHOUT DISAPPEARING')
    for x,heading,h,k,u in [(42,'Top: at rest',100,0,0),(208,'Half the height',50,50,0),(374,'Bottom: moving',0,100,0)]:
        text(d,x-15,157,heading,10)
        box(d,x,35,46,105,color=white)
        if h:d.add(Rect(x+1,36,44,h,fillColor=BLUE,strokeColor=None))
        if k:d.add(Rect(x+1,36+h,44,k,fillColor=TEAL,strokeColor=None))
    text(d,20,10,'Blue: gravitational potential. Green: kinetic. Equal totals assume negligible drag/friction.',9)
    save(P,'1.6',d,'Compare total bar heights, then the coloured parts. During a loss-free fall, the decrease in gravitational potential energy becomes kinetic energy. If drag matters, add an internal-energy/transfer account instead of silently losing energy.')

    d=Drawing(499,204);title(d,'UNIFORM CIRCULAR MOTION: SPEED CONSTANT, DIRECTION CHANGES')
    d.add(Circle(176,102,66,fillColor=None,strokeColor=INK));dot(d,176,102,3,INK)
    dot(d,242,102,5);arrow(d,242,102,242,165,BLUE);arrow(d,237,102,183,102,RED)
    text(d,255,151,'velocity: tangent',10,BLUE);text(d,279,96,'resultant force: inward',10,RED)
    text(d,280,66,'F_inward = mv^2/r',11);text(d,280,45,'Not an extra force on the diagram.',9)
    text(d,10,11,'Tension, friction, gravity or other actual interactions can supply the inward resultant.',9)
    save(P,'1.7',d,'At the marked instant, velocity is tangent while acceleration and resultant force point toward the centre. Their different directions explain how speed can stay constant while velocity changes. First identify which real forces supply the inward components.')

    d=Drawing(499,208);title(d,'WAVE SNAPSHOT AND TIME TRACE: SAME SHAPE, DIFFERENT AXES')
    for x,xlab,mark in [(35,'position x','wavelength lambda'),(285,'time t','period T')]:
        axes(d,x,91,184,74,xlab,'displacement')
        curve(d,[(x+v,91+40*math.sin(2*math.pi*v/130)) for v in range(171)],TEAL)
        line(d,x,91,x,41,color=HexColor('#9fb6bd'),dash=[3,3]);line(d,x+130,91,x+130,41,color=HexColor('#9fb6bd'),dash=[3,3])
        arrow(d,x,46,x+130,46);text(d,x+8,26,mark,9)
    text(d,9,7,'Left: all positions at one instant. Right: one position followed through time.',9)
    save(P,'1.8',d,'Read the horizontal axis first. One full spatial repeat is wavelength; one full time repeat is period. Use v=f lambda for pattern propagation, rather than treating a particle displacement graph as the path of the travelling wave.')

    d=Drawing(499,204);title(d,'STICKING COLLISION: MOMENTUM AND KINETIC ENERGY ARE DIFFERENT')
    text(d,20,161,'BEFORE',11);box(d,30,84,55,42,'1 kg');arrow(d,90,105,153,105);text(d,98,124,'4 m/s',10)
    box(d,182,84,55,42,'1 kg');text(d,178,69,'at rest',10)
    text(d,303,161,'AFTER: stuck together',11);box(d,316,84,93,42,'2 kg');arrow(d,414,105,462,105);text(d,420,124,'2 m/s',10)
    text(d,20,38,'p: 1(4)+1(0)=4 kg m/s',10);text(d,295,38,'p: 2(2)=4 kg m/s',10)
    text(d,20,18,'K before=8 J',10,BLUE);text(d,295,18,'K after=4 J; 4 J changes store',10,RED)
    save(P,'2.2',d,'Compare both totals: momentum is unchanged for the two-block system when external impulse is negligible, but kinetic energy decreases. The missing kinetic energy becomes deformation/internal energy and other transfers; it is not destroyed.')

    d=Drawing(499,195);title(d,'FIELD DIRECTION IS DEFINED USING A POSITIVE TEST CHARGE')
    for x in (55,135,215,295,375):arrow(d,x,112,x+57,112,HexColor('#9fb6bd'))
    dot(d,142,112,11,RED,'+');dot(d,326,112,11,BLUE,'-')
    arrow(d,155,131,225,131,RED);text(d,123,154,'positive q: F along E',10,RED)
    arrow(d,314,87,244,87,BLUE);text(d,278,58,'negative q: F opposite E',10,BLUE)
    text(d,180,27,'E points right everywhere shown; F=qE.',10)
    save(P,'3.3',d,'Separate the field from the force. The field arrows do not reverse when you replace the test particle; a negative particle experiences force opposite those arrows. Use the sign of q after establishing the field direction.')

    d=Drawing(499,210);title(d,'UNIFORM PLATES: FIELD AND POTENTIAL ARE RELATED, NOT IDENTICAL')
    for x,label in [(45,'+ plate'),(190,'- plate')]:line(d,x,63,x,165,INK,3);text(d,x-17,177,label,9)
    for y in (85,115,145):arrow(d,58,y,178,y)
    text(d,61,42,'E points from + to -',9)
    axes(d,282,65,180,100,'distance x','potential V')
    curve(d,[(288,150),(447,75)],BLUE)
    text(d,17,12,'Uniform plates: |E|=|Delta V|/d. For a positive charge, Delta U=q Delta V.',9)
    save(P,'3.4',d,'Follow a positive charge to the right: potential and electric potential energy decrease. In a uniform region the potential graph has constant slope, while the field is constant. A negative charge has the opposite potential-energy change.')

    d=Drawing(499,200);title(d,'MAGNETIC BENDING: APPLY THE CHARGE SIGN AFTER THE CROSS PRODUCT')
    for x in range(85,440,60):
        for y in (55,100,145):line(d,x-3,y-3,x+3,y+3,INK);line(d,x-3,y+3,x+3,y-3,INK)
    dot(d,180,100,9,RED,'+');arrow(d,193,100,265,100,BLUE);arrow(d,180,110,180,165,RED)
    dot(d,335,100,9,BLUE,'-');arrow(d,348,100,420,100,BLUE);arrow(d,335,90,335,35,BLUE)
    text(d,12,11,'Crosses: B into the page. Both velocities point right. Magnetic force does no work on either particle.',9)
    text(d,201,159,'F up',10,RED);text(d,351,42,'F down',10,BLUE)
    save(P,'4.2',d,'For positive charge, rightward velocity crossed with an into-page field gives upward force. Reverse the charge and the force reverses. The force is perpendicular to velocity, so a magnetic field alone bends the path without changing speed.')

    d=Drawing(499,210);title(d,'LENZ LAW: OPPOSE THE CHANGE IN FLUX')
    box(d,25,86,100,45,'S        N',color=HexColor('#f3e7df'));arrow(d,135,109,194,109);text(d,129,132,'approach',9)
    d.add(Ellipse(271,109,12,43,fillColor=None,strokeColor=TEAL,strokeWidth=3))
    arrow(d,198,109,326,109,HexColor('#a3b7bd'));text(d,201,43,'Applied flux to the right increases',9)
    arrow(d,307,166,225,166,RED);text(d,213,184,'Induced field points left',10,RED)
    text(d,342,125,'Near face becomes N',10);text(d,342,104,'It repels the approaching N.',9)
    text(d,13,12,'To choose current direction, view the loop from the magnet: its near face is N, so current is anticlockwise.',9)
    save(P,'4.5',d,'First identify the applied flux change, then the induced field needed to oppose that change. Only then use the loop right-hand rule for current. This is a side-view schematic; when the magnet retreats, the required induced field reverses.')

    d=Drawing(499,232);title(d,'REFRACTION: MEASURE ANGLES FROM THE NORMAL')
    box(d,25,34,449,86,color=HexColor('#e2f0f5'));line(d,25,120,474,120)
    line(d,227,35,227,199,color=HexColor('#9ab0b8'),dash=[4,3]);text(d,237,191,'normal',9)
    arrow(d,108,198,227,120,BLUE);arrow(d,227,120,281,39,TEAL)
    text(d,58,165,'air: lower n',10);text(d,310,73,'glass: higher n',10)
    text(d,174,157,'theta1',9,BLUE);text(d,235,80,'theta2',9,TEAL)
    text(d,13,10,'Here theta2<theta1: the ray bends toward the normal. Frequency stays the same.',9)
    save(P,'5.2',d,'Locate the boundary and draw its perpendicular normal. In this lower-to-higher-index example the transmitted ray is closer to the normal. Use the ray-normal angles in Snell law; a surface angle would need converting.')

    d=Drawing(499,370);title(d,'CONVERGING LENS: ACTUAL RAYS VERSUS BACKWARD EXTENSIONS')
    for base,do,heading in [(270,150,'Object outside f: real, inverted image'),(90,45,'Object inside f: virtual, upright image')]:
        xc=268;f=80;objx=xc-do;h=27;di=f*do/(do-f);imx=xc+di;imy=base-h*di/do
        text(d,8,base+(67 if do>f else 85),heading,10);line(d,20,base,480,base,color=HexColor('#98b0b8'))
        line(d,xc,base-39,xc,base+40,TEAL,2)
        text(d,xc+8,base+44,'lens',8,TEAL)
        for fx in (xc-f,xc+f):line(d,fx,base-4,fx,base+4);text(d,fx-4,base-15,'F',8)
        arrow(d,objx,base,objx,base+h,INK)
        line(d,objx,base+h,xc,base+h,BLUE)
        # Extend rays far enough to show their physical direction after the lens.
        right=450;yr=base+h-(right-xc)*h/f;yc=base+h-(right-objx)*h/do
        if do>f:right=imx;yr=imy;yc=imy
        arrow(d,xc,base+h,right,yr,BLUE);line(d,objx,base+h,xc,base,RED)
        redright=min(right,objx+(base+h-33)*do/h);redy=base+h-(redright-objx)*h/do
        arrow(d,xc,base,redright,redy,RED)
        if do<f:
            line(d,imx,imy,xc,base+h,BLUE,dash=[3,3]);line(d,imx,imy,xc,base,RED,dash=[3,3])
        arrow(d,imx,base,imx,imy,GOLD);text(d,objx-22,base-27,'object',8);text(d,imx-19,min(base,imy)-14,'image',8,GOLD)
    text(d,8,4,'Solid lines: physical light paths. Dashed lines: backward extensions. Paraxial thin-lens model.',9)
    save(P,'5.3',d,'Trace the two rays from the object tip. Outside the focal length, outgoing rays actually meet and form a real image. Inside the focal length, only backward extensions meet: the image is virtual. The gold arrow marks the predicted image, not a light ray.')

    d=Drawing(499,206);title(d,'TWO-SLIT INTERFERENCE: PATH DIFFERENCE CONTROLS PHASE')
    line(d,99,45,99,167,INK,3)
    for y in (84,132):d.add(Rect(94,y-5,10,10,fillColor=white,strokeColor=None));dot(d,99,y,3,TEAL)
    dot(d,385,143,4,RED);line(d,102,132,385,143,BLUE);line(d,102,84,385,143,TEAL)
    text(d,30,131,'slit 1',9);text(d,30,82,'slit 2',9);text(d,394,145,'P',11)
    text(d,161,169,'Compare the two lengths, not just their angles.',10)
    text(d,151,59,'Delta path = m lambda: bright',10,BLUE)
    text(d,151,38,'Delta path = (m+1/2)lambda: dark',10,RED)
    text(d,10,10,'These bright/dark conditions assume initially in-phase coherent sources; complete darkness also needs equal amplitudes.',8.5)
    save(P,'5.5',d,'Two paths feed the same point P. An extra whole wavelength preserves phase; an odd half-wavelength reverses it. Determine the path difference before choosing a bright/dark condition. The schematic rays do not encode a measured wavelength.')

    d=Drawing(499,213);title(d,'PHOTOELECTRIC EFFECT: PHOTON ENERGY AND PHOTON COUNT')
    for x,heading,color,emit in [(15,'Below threshold',BLUE,False),(267,'Above threshold',RED,True)]:
        box(d,x,69,212,29,'metal surface');text(d,x+8,174,heading,11)
        for k in range(3):arrow(d,x+20+45*k,146,x+40+45*k,104,color)
        if emit:
            for k in range(2):dot(d,x+57+61*k,116,3,INK);arrow(d,x+57+61*k,120,x+72+61*k,155,TEAL)
        text(d,x+8,44,'hf < work function' if not emit else 'K_max = hf - work function',10)
    text(d,10,12,'At fixed above-threshold frequency, more photons can give more electrons, but not larger K_max.',9)
    save(P,'6.2',d,'Each incoming arrow represents one photon. First ask whether a single photon has enough energy to free an electron. In the ordinary single-photon model, adding more below-threshold photons does not replace the missing energy per photon.')

    d=Drawing(499,227);title(d,'ENERGY LEVELS: PHOTON ENERGY IS A DIFFERENCE BETWEEN LEVELS')
    for y,label in [(43,'E1=-5 eV'),(108,'E2=-3 eV'),(173,'E3=-1 eV')]:line(d,92,y,367,y,INK);text(d,375,y-3,label,10)
    arrow(d,150,49,150,102,BLUE);text(d,18,82,'absorb',9,BLUE);text(d,20,65,'2 eV',10,BLUE)
    arrow(d,232,167,232,49,RED);text(d,246,134,'emit 4 eV',10,RED)
    text(d,19,12,'Illustrative bound levels: E3 to E1 has the larger gap, so its emitted photon has the shorter wavelength.',9)
    save(P,'7.2',d,'An upward transition needs energy input; a downward transition emits energy. Subtract level values, rather than using the absolute energy of one level. These illustrative levels explain the method and are not a hydrogen data table.')

    d=Drawing(499,270);title(d,'NUCLEAR DECAY: COUNT NUCLEONS AND FOLLOW THE PROCESS')
    for x,label in [(10,'ALPHA'),(177,'BETA-MINUS'),(344,'GAMMA')]:box(d,x,47,153,184,label)
    def cluster(x,y,n):
        for j in range(n):dot(d,x+(j%4)*13,y-(j//4)*13,5,RED if j<n/2 else TEAL)
    cluster(48,184,8);text(d,28,148,'A=8, Z=4',9);arrow(d,83,138,83,119)
    cluster(31,99,4);cluster(103,99,4);text(d,23,78,'daughter',8);text(d,104,78,'alpha',8)
    dot(d,202,176,10,TEAL,'n');arrow(d,219,176,271,176);dot(d,291,176,10,RED,'p')
    arrow(d,231,161,231,126,BLUE);dot(d,231,111,6,BLUE,'-');text(d,247,108,'electron',8)
    text(d,190,79,'+ antineutrino',9)
    cluster(389,181,4);arrow(d,408,159,408,121);cluster(389,98,4)
    curve(d,[(430,176),(438,181),(446,176),(454,171),(462,176)],RED);text(d,428,150,'photon',8)
    text(d,359,78,'same A and Z',9)
    text(d,16,27,'Red nucleons: protons. Green nucleons: neutrons. Cluster positions are counting aids, not nuclear geometry.',8.5)
    text(d,16,9,'Alpha: A-4, Z-2. Beta-minus: A unchanged, Z+1. Gamma: lower nuclear energy.',9)
    save(P,'8.1',d,'Track A and Z independently. Alpha removes four nucleons including two protons; beta-minus converts a neutron to a proton; gamma changes nuclear energy. Then balance the complete decay equation, including all required emitted particles.')

    d=Drawing(499,222);title(d,'HALF-LIFE WITH BACKGROUND: HALVE THE SAMPLE CONTRIBUTION')
    axes(d,48,42,405,145,'half-lives','count rate')
    line(d,48,65,449,65,color=GOLD,dash=[4,3]);text(d,290,50,'constant background = 20',9,GOLD)
    pts=[(48+90*t,42+(100*2**(-t)+20)*1.05) for t in [i/40 for i in range(177)]];curve(d,pts)
    for t,value in [(0,120),(1,70),(2,45),(3,32.5)]:
        x=48+90*t;y=42+value*1.05;dot(d,x,y,3,RED);text(d,x+6,y+4,str(value),9);text(d,x-3,24,str(t),9)
    text(d,13,7,'Measured = sample + background. The sample starts at 100 and halves: 100, 50, 25, 12.5.',9)
    save(P,'8.2',d,'Subtract background first. The measured readings 120 and 70 are separated by one half-life because their sample parts are 100 and 50. Halving the total measured rate would give the wrong time. The smooth curve represents expected averages, not exact event timing.')

    d=Drawing(499,244);title(d,'ONE HOT CUP CAN COOL BY SEVERAL PROCESSES AT ONCE')
    box(d,193,69,109,97,color=HexColor('#e0eef2'));d.add(Rect(198,74,99,65,fillColor=HexColor('#edc5af'),strokeColor=None))
    line(d,302,94,325,94,INK,3);line(d,325,94,325,145,INK,3);line(d,325,145,302,145,INK,3)
    line(d,231,126,275,198,INK,5);arrow(d,244,146,267,184,BLUE)
    text(d,289,204,'spoon: conduction',9,BLUE)
    arrow(d,211,143,180,191,TEAL);arrow(d,180,191,135,174,TEAL);text(d,22,196,'warm air rises:',9,TEAL);text(d,22,180,'natural convection',9,TEAL)
    for y in (92,110,128):curve(d,[(337,y),(349,y+5),(361,y),(373,y-5),(385,y),(397,y+5)],RED)
    text(d,352,66,'radiation to surfaces',9,RED)
    for x in (225,249,273):dot(d,x,174,3,GOLD);arrow(d,x,180,x+5,215,GOLD)
    text(d,156,216,'vapour',9,GOLD)
    text(d,27,35,'Escaping vapour also carries energy: evaporation is phase change plus mass transfer.',9)
    text(d,27,15,'Conduction through the cup wall and convection from that wall are consecutive stages of one path.',8.5)
    save(P,'9.1',d,'Locate each path instead of assigning the whole cup one label. The spoon conducts, moving air convects, and surfaces exchange radiation. Vapour leaving the liquid adds evaporative cooling. Do not add the wall-conduction rate to its downstream convection rate as if they were separate steady losses.')

    d=Drawing(499,217);title(d,'CIRCUIT CONNECTIONS: TRACE NODES, NOT THE SHAPE OF THE DRAWING')
    text(d,32,172,'SERIES: one current path',11)
    line(d,35,125,65,125);box(d,65,113,54,24,'R1');line(d,119,125,146,125);box(d,146,113,54,24,'R2');line(d,200,125,226,125)
    text(d,35,72,'Same current through R1 and R2.',9);text(d,35,52,'Voltage drops add.',9)
    text(d,276,172,'PARALLEL: same two nodes',11)
    for y in (100,143):line(d,287,y,330,y);box(d,330,y-12,58,24,'R');line(d,388,y,448,y)
    line(d,287,100,287,143);line(d,448,100,448,143);dot(d,287,121,3,RED);dot(d,448,121,3,BLUE)
    text(d,277,72,'Same voltage across both branches.',9);text(d,277,52,'Branch currents add at a junction.',9)
    text(d,12,12,'Dots identify two nodes. Redrawing wires without changing node connections does not change the circuit.',9)
    save(P,'9.3',d,'For series, follow one uninterrupted branch through both components. For parallel, confirm that both ends connect to the same pair of nodes. Then choose same-current or same-voltage reasoning; appearance alone can be misleading.')

    d=Drawing(499,218);title(d,'STANDING WAVES: BOUNDARIES SELECT ALLOWED PATTERNS')
    for y,n in [(143,1),(71,2)]:
        line(d,45,y,449,y,color=HexColor('#a8bdc0'))
        for sign in (-1,1):curve(d,[(45+x,y+sign*23*math.sin(n*math.pi*x/400)) for x in range(401)],TEAL)
        for j in range(n+1):dot(d,45+400*j/n,y,3,RED)
        text(d,61,y+29,'Fundamental: L=lambda/2' if n==1 else 'Second harmonic: L=lambda',10)
    text(d,13,12,'Fixed-end string: red nodes stay still. The two curves are opposite extremes of the same oscillating pattern.',9)
    save(P,'9.4',d,'Count half-wavelength sections between fixed ends. The fundamental has one, the second harmonic has two. The pictured curves are two instants, not two separate strings. Do not apply this fixed-fixed pattern unchanged to a closed-open air column.')

    # Chemistry: particles, processes and structure.
    d=Drawing(499,178);title(d,'MOLES CONNECT MEASURABLE MASS TO PARTICLE AND REACTION COUNTS')
    for x,lab in [(13,'mass m'),(190,'amount n'),(367,'particles N')]:box(d,x,76,116,42,lab)
    arrow(d,134,97,182,97);text(d,142,121,'divide by M',9);arrow(d,310,97,358,97);text(d,307,121,'multiply by N_A',9)
    text(d,29,41,'For a reaction: convert to moles first, apply the coefficient ratio, then convert to the requested unit.',9)
    text(d,29,17,'Equal moles need not have equal masses: molar mass depends on the substance.',9)
    save(C,'0.2',d,'Keep the substance label attached to each amount. Coefficients compare moles of different substances; they do not directly compare grams. Use this same chain for reaction heat, titration and electrolysis calculations.')

    d=Drawing(499,202);title(d,'HYDROGEN BONDING IS BETWEEN PARTICLES; COVALENT BONDS ARE WITHIN')
    for ox,oy in [(137,112),(329,112)]:
        dot(d,ox,oy,15,RED);text(d,ox-5,oy-4,'O',12,white)
        for hx,hy in [(ox-34,oy-29),(ox+35,oy-29)]:line(d,ox,oy,hx,hy,INK,2);dot(d,hx,hy,10,BLUE);text(d,hx-4,hy-3,'H',10,white)
    line(d,172,83,314,110,TEAL,2,dash=[4,3]);text(d,195,123,'hydrogen bond',10,TEAL)
    text(d,31,43,'Solid O-H bonds: inside each water molecule.',10);text(d,31,21,'Dashed H...O attraction: between the two molecules.',10)
    save(C,'0.5',d,'Identify which particles separate during boiling: the water molecules remain molecules. Intermolecular attractions are overcome without normally breaking the O-H skeleton. A dashed hydrogen bond is not a second covalent O-H bond.')

    d=Drawing(499,194);title(d,'CHOOSE THE REACTING SYSTEM BEFORE ASSIGNING THE HEAT SIGN')
    for x,exo in [(20,True),(275,False)]:
        box(d,x,61,199,95,'surroundings');box(d,x+51,83,100,39,'reaction',color=white)
        if exo:arrow(d,x+152,103,x+192,103,RED)
        else:arrow(d,x+192,103,x+152,103,BLUE)
        text(d,x+5,37,'Exothermic: Delta H < 0' if exo else 'Endothermic: Delta H > 0',10)
    text(d,10,11,'Arrow = energy transfer relative to the reacting system; the surroundings have the opposite energy change.',9)
    save(C,'1.1',d,'Use the inner reaction as the system in both panels. Energy leaving it gives negative reaction enthalpy under the constant-pressure model; energy entering gives positive enthalpy. A rising water temperature can therefore accompany an exothermic reaction.')

    d=Drawing(499,224);title(d,'CALORIMETRY: THE REACTION AND THERMOMETER DO NOT NAME THE SAME SYSTEM')
    box(d,164,55,160,124,'water / solution');box(d,203,77,77,43,'reaction',color=HexColor('#f3e3d7'))
    line(d,301,138,301,192,INK,5);text(d,321,180,'thermometer',10)
    arrow(d,205,99,177,99,RED);arrow(d,279,99,312,99,RED)
    text(d,18,39,'Ideal balance: q_reaction + q_solution + q_calorimeter = 0.',10)
    text(d,18,16,'If solution and container warm, their q values are positive; the reaction q is negative.',9)
    save(C,'1.3',d,'The thermometer reports temperature of the measured surroundings, not reaction enthalpy directly. Account for every material absorbing energy, then reverse the sign to find reaction heat. The simple drawing assumes negligible heat leakage; real leakage is a model limitation.')

    d=Drawing(499,213);title(d,'HESS LAW: DIFFERENT ROUTES, SAME INITIAL AND FINAL STATES')
    for x,y,s in [(45,123,'A'),(233,57,'B'),(422,123,'C')]:box(d,x-19,y-17,44,36,s)
    arrow(d,77,134,396,134,BLUE);text(d,193,154,'direct: -100 kJ',10,BLUE)
    arrow(d,78,111,213,66,TEAL);text(d,87,57,'step 1: +40 kJ',9,TEAL)
    arrow(d,261,66,401,111,TEAL);text(d,300,57,'step 2: -140 kJ',9,TEAL)
    text(d,70,18,'+40 + (-140) = -100 kJ. A, B and C represent complete specified chemical states.',10)
    save(C,'1.5',d,'Follow either arrow route from A to C. This is a route map, not a graph of energy heights. Enthalpy depends on endpoints, so route changes add to the same total. For real auxiliary equations, reverse signs and scale coefficients before adding; these illustrative values show the logic.')

    d=Drawing(499,193);title(d,'REDOX AGENT NAMES DESCRIBE WHAT THEY DO TO A PARTNER')
    box(d,20,92,146,44,'Zn loses 2e-');box(d,321,92,160,44,'Cu2+ gains 2e-');arrow(d,175,114,311,114)
    text(d,224,133,'2 electrons',10)
    text(d,24,60,'Zn: oxidized',11,RED);text(d,24,38,'the reducing agent',10,RED)
    text(d,326,60,'Cu2+: reduced',11,BLUE);text(d,326,38,'the oxidizing agent',10,BLUE)
    text(d,14,10,'Zn + Cu2+  ->  Zn2+ + Cu. Electron loss and gain must be equal.',10)
    save(C,'2.1',d,'Follow the electron transfer before naming the agents. Zinc reduces copper ions by giving electrons, so zinc is the reducing agent even though zinc itself is oxidized. Name the reacting species, not the product left afterward.')

    d=Drawing(499,188);title(d,'HALF-REACTIONS: MATCH ELECTRONS BEFORE CANCELLING')
    text(d,18,140,'One MnO4- reduction needs 5 electrons.',11)
    for j in range(5):dot(d,55+j*36,100,9,BLUE,'-')
    arrow(d,239,100,303,100);box(d,318,78,150,45,'Mn(+7) to Mn(+2)')
    text(d,18,53,'Five Fe2+ oxidations supply those 5 electrons:',10)
    text(d,18,27,'5 Fe2+  ->  5 Fe3+ + 5e-',11,RED)
    save(C,'2.3',d,'One permanganate ion needs five electrons in the stated acidic Mn2+ product model, while each Fe2+ supplies one. Multiply the iron half-reaction by five. Then combine the fully atom/charge-balanced equations and cancel electrons; changing coefficients does not multiply electrode potentials.')

    d=Drawing(499,289);title(d,'GALVANIC Zn/Cu CELL: ELECTRONS OUTSIDE, IONS INSIDE')
    for x,metal,solution in [(27,'Zn anode (-)','Zn2+ solution'),(296,'Cu cathode (+)','Cu2+ solution')]:
        box(d,x,65,172,119,color=HexColor('#e8f2f5'));box(d,x+49,102,24,108,color=HexColor('#b2c0c4'));text(d,x,229,metal,11);text(d,x+12,79,solution,10)
    line(d,88,210,88,250);line(d,88,250,358,250);line(d,358,250,358,210);arrow(d,164,250,287,250,INK);text(d,179,263,'electron flow',10)
    # Bridge schematic: separate from the external metallic path.
    line(d,173,141,173,198,TEAL,6);line(d,173,198,320,198,TEAL,6);line(d,320,198,320,141,TEAL,6)
    text(d,200,211,'salt bridge',9,TEAL);arrow(d,239,198,193,198,RED);text(d,197,178,'anions',9,RED)
    arrow(d,259,198,306,198,BLUE);text(d,264,178,'cations',9,BLUE)
    text(d,20,38,'Anode: Zn -> Zn2+ + 2e-',10);text(d,275,38,'Cathode: Cu2+ + 2e- -> Cu',10)
    text(d,20,12,'Ion arrows refer to this metal/metal-ion cell: they maintain compartment charge balance.',9)
    save(C,'3.1',d,'Trace two complementary paths. Electrons leave zinc through the wire and are consumed at copper. Salt-bridge ions compensate charge changes in the solutions. Electrons do not travel through the salt bridge as they do through the metallic wire.')

    d=Drawing(499,235);title(d,'MOLTEN NaCl ELECTROLYSIS: NO WATER COMPETES')
    box(d,120,47,255,117,'molten NaCl');box(d,152,88,21,102,color=HexColor('#b8c5c9'));box(d,324,88,21,102,color=HexColor('#b8c5c9'))
    box(d,208,184,85,31,'DC source',color=white);line(d,162,190,162,201);line(d,162,201,208,201);line(d,293,201,335,201);line(d,335,201,335,190)
    text(d,71,208,'cathode (-)',10);text(d,363,208,'anode (+)',10)
    dot(d,237,106,13,BLUE,'+');arrow(d,221,106,179,106,BLUE);text(d,221,81,'Na+',9)
    dot(d,275,141,13,RED,'-');arrow(d,291,141,318,141,RED);text(d,268,119,'Cl-',9)
    text(d,12,26,'Reduction: Na+ + e- -> Na',10);text(d,265,26,'Oxidation: 2Cl- -> Cl2 + 2e-',10)
    text(d,12,8,'The power source drives the reaction. In aqueous NaCl, water changes the possible cathode chemistry.',9)
    save(C,'3.4',d,'Start with the medium: the molten salt contains mobile ions but no water solvent. Positive sodium ions are reduced at the negative cathode; chloride is oxidized at the positive anode. The labels oxidation/anode and reduction/cathode stay fixed even though the signs differ from a galvanic cell.')

    d=Drawing(499,223);title(d,'EQUILIBRIUM: EQUAL RATES DO NOT MEAN EQUAL CONCENTRATIONS')
    for x,lab in [(35,'reaction rate'),(285,'concentration')]:axes(d,x,51,180,120,'time',lab)
    curve(d,[(35+v,100+65*math.exp(-v/37)) for v in range(170)],RED)
    curve(d,[(35+v,100-49*math.exp(-v/37)) for v in range(170)],BLUE)
    curve(d,[(285+v,150-60*(1-math.exp(-v/37))) for v in range(170)],RED)
    curve(d,[(285+v,60+15*(1-math.exp(-v/37))) for v in range(170)],BLUE)
    text(d,72,183,'forward / reverse approach equal rates',8.5);text(d,295,183,'concentrations reach different plateaus',8)
    text(d,12,11,'Illustrative closed-system curves: microscopic exchange continues when macroscopic composition stops changing.',9)
    save(C,'4.1',d,'Read what is on each vertical axis. Left: forward and reverse rates become equal and nonzero. Right: concentrations become constant but need not match. Equilibrium is a balance of processes, not an equal split of material.')

    d=Drawing(499,225);title(d,'COMPRESSION: DISTINGUISH THE INSTANT JUMP FROM THE LATER SHIFT')
    axes(d,53,48,405,132,'time','concentration')
    line(d,216,48,216,182,color=HexColor('#94aeb5'),dash=[4,3]);text(d,187,194,'volume halved',9)
    # Initial A=50, B=20 in common scaled units; volume halving gives A=100, B=40.
    # Fixed K=20/50^2 gives the physical shift root of (40+x)/(100-2x)^2=K.
    shift=(4.2-math.sqrt(4.2**2-4*.032*40))/(2*.032)
    curve(d,[(53,98),(215,98),(216,148)]+[(216+t,148-2*shift*(1-math.exp(-t/30))) for t in range(1,232)],BLUE)
    curve(d,[(53,68),(215,68),(216,88)]+[(216+t,88+shift*(1-math.exp(-t/30))) for t in range(1,232)],RED)
    text(d,64,109,'A',10,BLUE);text(d,65,55,'B',10,RED);text(d,282,158,'then shift toward B',9)
    text(d,13,12,'Model: 2A(g) <=> B(g), fixed temperature. Both concentrations jump first; K stays fixed.',9)
    save(C,'4.3',d,'Compression first raises both gas concentrations because the same moles occupy less volume. Subsequent reaction favours the side with fewer gas molecules. Do not interpret the initial vertical jump as chemical reaction occurring instantaneously; the curve is schematic.')

    d=Drawing(499,212);title(d,'AN ICE TABLE IS A STOICHIOMETRIC ACCOUNT, NOT THREE UNRELATED ROWS')
    text(d,148,172,'N2 + 3H2 <=> 2NH3',12)
    for x,lab,change in [(30,'N2','-x'),(205,'H2','-3x'),(380,'NH3','+2x')]:
        box(d,x,74,89,59,lab);text(d,x+24,89,change,13)
    arrow(d,130,105,186,105);arrow(d,304,105,363,105)
    text(d,18,39,'If x=0.10 mol/L reacts: N2 falls 0.10; H2 falls 0.30; NH3 rises 0.20 mol/L.',9)
    text(d,18,16,'Use the same x for one reaction extent. Reverse shift reverses all three signs.',9)
    save(C,'4.4',d,'Use the coefficients to connect every change. You may choose the amount of N2 consumed as x, but H2 and NH3 changes must then be -3x and +2x. Add those changes to the initial row before inserting equilibrium concentrations into K.')

    d=Drawing(499,196);title(d,'PROTON TRANSFER: CONJUGATE PARTNERS DIFFER BY ONE H+')
    text(d,22,123,'HA  +  H2O',16);arrow(d,182,128,299,128);text(d,320,123,'A-  +  H3O+',16)
    text(d,206,150,'H+ moves',10,RED)
    line(d,27,84,340,84,BLUE,dash=[4,3]);text(d,94,62,'HA / A- : conjugate acid-base pair',10,BLUE)
    line(d,117,48,437,48,TEAL,dash=[4,3]);text(d,154,26,'H2O / H3O+ : conjugate base-acid pair',10,TEAL)
    save(C,'5.1',d,'Track the transferred proton, not an electron. HA donates it and becomes A-; water accepts it and becomes H3O+. Conjugate partners are found across the equation and differ by one proton, with the corresponding one-unit charge change.')

    d=Drawing(499,314);title(d,'STRONG / WEAK AND CONCENTRATED / DILUTE ARE INDEPENDENT AXES')
    for x,y,strong,count,lab in [(18,166,True,8,'strong, more concentrated'),(267,166,True,3,'strong, more dilute'),(18,36,False,8,'weak, more concentrated'),(267,36,False,3,'weak, more dilute')]:
        box(d,x,y,213,105);text(d,x+7,y+86,lab,10)
        for j in range(count):
            px=x+20+(j%4)*48;py=y+20+(j//4)*30
            # One ionized formula unit is shown as two separated species, HA as a linked pair.
            ionized=strong or j==0
            if not ionized:line(d,px,py,px+18,py,INK,2)
            dot(d,px,py,5,BLUE);dot(d,px+22 if ionized else px+18,py,6,RED)
            if ionized:text(d,px-2,py-2,'+',7,white);text(d,px+20,py-2,'-',7,white)
    text(d,10,8,'Equal box volumes. Blue +: H3O+ symbolically; red -: A-. Linked pair: HA. Counts are schematic.',8.5)
    save(C,'5.2',d,'First compare left with right for total analytical amount per equal volume; then compare upper with lower for extent of ionization. Strong means essentially complete ionization in the model, not automatically a high concentration. The illustrative counts do not impose a fixed percentage ionization on dilution.')

    d=Drawing(499,211);title(d,'SALT DISSOLUTION AND ION HYDROLYSIS ARE DIFFERENT STEPS')
    box(d,13,114,132,46,'NaA solid');arrow(d,151,136,223,136);text(d,171,158,'dissolve',9)
    text(d,240,132,'Na+(aq) + A-(aq)',15)
    arrow(d,339,113,339,85)
    text(d,151,59,'A- + H2O <=> HA + OH-',13,TEAL)
    text(d,17,22,'Na+ is a spectator here. Extensive dissolution can coexist with only slight A- reaction with water.',9)
    save(C,'5.5',d,'Separate making dissolved ions from their later reactions. A soluble sodium salt can dissociate extensively; its weak-acid conjugate base then reacts partly with water to form OH-. Calling the solution weakly basic does not mean most solid formula units stay undissolved.')

    d=Drawing(499,224);title(d,'A BUFFER USES UP ADDED STRONG ACID BEFORE RE-ESTABLISHING EQUILIBRIUM')
    for x,ha,a,lab in [(20,3,3,'Before addition'),(276,4,2,'After 1 H+ consumed')]:
        box(d,x,67,200,113,lab)
        for j in range(ha):dot(d,x+22+j*35,132,10,TEAL);text(d,x+15+j*35,129,'HA',7,white)
        for j in range(a):dot(d,x+22+j*35,92,10,BLUE);text(d,x+16+j*35,89,'A-',8,white)
    arrow(d,227,124,267,124,RED);text(d,233,146,'+ H+',9,RED)
    text(d,72,38,'A- + H+ -> HA. The ratio changes: 3/3 becomes 2/4.',10)
    text(d,14,13,'Schematic reaction accounting, not a microscopic equilibrium snapshot. Buffer capacity is finite.',9)
    save(C,'5.8',d,'The conjugate base consumes the added H+, so one A- becomes HA. The solution still has both components, but their ratio changes and pH changes slightly. Count the strong-reagent reaction first; if a buffer component is exhausted, select a new model.')

    d=Drawing(499,218);title(d,'STRUCTURAL ISOMERS: SAME FORMULA, DIFFERENT CONNECTIVITY')
    text(d,33,153,'CH3 - CH2 - CH2 - CH3',14,BLUE);text(d,73,123,'butane',10)
    text(d,287,153,'CH3',14,TEAL);text(d,365,153,'CH',14,TEAL);text(d,431,153,'CH3',14,TEAL)
    line(d,326,158,358,158,TEAL);line(d,392,158,424,158,TEAL);line(d,370,147,370,125,TEAL);text(d,354,105,'CH3',14,TEAL);text(d,310,77,'2-methylpropane',10)
    text(d,15,38,'Both are C4H10. In the right structure, the central carbon connects to three other carbons.',10)
    text(d,15,14,'Rotating the left drawing cannot change its carbon connections into those on the right.',9)
    save(C,'6.3',d,'Count atoms, then compare neighbours. Both molecules contain four carbons and ten hydrogens, but their carbon skeletons differ. A new drawing direction alone is not an isomer; a different connection pattern is.')

    d=Drawing(499,265);title(d,'FUNCTIONAL GROUPS: LOOK FOR THE COMPLETE BOND PATTERN')
    def skeleton(positions,y,color):
        for x,atom in positions:text(d,x-5,y-5,atom,16,color)
        for (xa,_),(xb,_) in zip(positions,positions[1:]):line(d,xa+16,y,xb-12,y,color)
    text(d,22,220,'ALCOHOL',10);skeleton([(35,'R'),(100,'O'),(155,'H')],160,TEAL)
    text(d,274,220,'CARBOXYLIC ACID',10);skeleton([(283,'R'),(337,'C'),(394,'O'),(450,'H')],160,RED)
    for x in (334,340):line(d,x,174,x,188,RED)
    text(d,332,196,'O',16,RED)
    text(d,22,124,'ESTER',10);skeleton([(35,'R'),(91,'C'),(147,'O'),(205,'R2')],52,BLUE)
    for x in (88,94):line(d,x,66,x,80,BLUE)
    text(d,86,88,'O',16,BLUE)
    text(d,274,124,'HALOALKANE',10);skeleton([(288,'R'),(360,'X')],52,GOLD);text(d,275,29,'X = a halogen',9)
    text(d,12,9,'R/R2 represent carbon-containing groups. A C=O plus neighbouring O has different chemistry from an alcohol OH.',8.5)
    save(C,'6.4',d,'Read bonds as well as letters. The acid OH is attached to a carbonyl carbon; it is not classified as an alcohol OH. An ester has a carbon-containing group beyond the bridging oxygen. Use this pattern to choose naming, properties and reaction families.')

    d=Drawing(499,240);title(d,'ESTER FORMATION: KEEP TRACK OF THE TWO CARBON SKELETONS')
    text(d,12,174,'CH3-C(=O)-OH',14,BLUE);text(d,177,174,'+',14);text(d,212,174,'HO-CH2-CH3',14,TEAL)
    text(d,31,148,'ethanoic acid',10,BLUE);text(d,237,148,'ethanol',10,TEAL)
    arrow(d,170,132,310,132);arrow(d,310,120,170,120);text(d,177,102,'equilibrium reaction',9)
    product_x=36
    for fragment,color in [('CH3-C(=O)-',BLUE),('O-',INK),('CH2-CH3',TEAL),('  +  H2O',INK)]:
        text(d,product_x,69,fragment,15,color);product_x+=stringWidth(fragment,'KevinArial',15)
    acid_end=36+stringWidth('CH3-C(=O)','KevinArial',15)
    alkyl_start=36+stringWidth('CH3-C(=O)-O-','KevinArial',15)
    alkyl_end=alkyl_start+stringWidth('CH2-CH3','KevinArial',15)
    line(d,36,54,acid_end,54,BLUE,3);line(d,alkyl_start,54,alkyl_end,54,TEAL,3)
    text(d,38,29,'acid-derived carbonyl side',9,BLUE);text(d,275,29,'alcohol-derived group',9,TEAL)
    save(C,'6.8',d,'Locate the ester link C(=O)-O first. Its carbonyl-containing side identifies the acid-derived name; the group beyond the bridging oxygen identifies the alcohol-derived alkyl name. The carbon skeletons remain traceable, and water is the small coproduct in this model.')

    d=Drawing(499,235);title(d,'ADDITION POLYMERIZATION: OPEN C=C, KEEP THE SIDE GROUP ATTACHED')
    text(d,25,158,'n',17,BLUE);text(d,62,158,'CH2',17,BLUE);text(d,145,158,'CH',17,BLUE)
    line(d,103,163,138,163,BLUE);line(d,103,169,138,169,BLUE);line(d,150,151,150,130,BLUE);text(d,143,110,'Cl',14,BLUE)
    arrow(d,185,155,259,155)
    text(d,278,158,'[',17,TEAL);line(d,291,163,302,163,TEAL);text(d,310,158,'CH2',17,TEAL);line(d,354,163,389,163,TEAL)
    text(d,400,158,'CH',17,TEAL);line(d,434,163,449,163,TEAL);text(d,454,158,']n',17,TEAL);line(d,406,151,406,130,TEAL);text(d,399,110,'Cl',14,TEAL)
    text(d,21,53,'The former double-bond carbons become part of the chain backbone.',10)
    text(d,21,29,'Chlorine remains on the same carbon; it does not move into the backbone.',10)
    text(d,21,9,'Repeat-unit brackets mark continuation. The elementary addition model has no small-molecule coproduct.',9)
    save(C,'6.9',d,'Match each monomer carbon to its position in the repeat unit. One part of the double bond is replaced by links to neighbouring units. Recover the monomer by restoring C=C between those backbone carbons while preserving the chlorine substituent.')
    return out
