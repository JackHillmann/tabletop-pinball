import struct, math
def load(f):
    d=open(f,'rb').read();n=struct.unpack('<I',d[80:84])[0]
    return [struct.unpack('<12f',d[84+i*50:84+i*50+48])[3:] for i in range(n)]
def ray(T,o,dv):
    hits=[]
    for t in T:
        a=t[0:3];b=t[3:6];c=t[6:9]
        e1=[b[i]-a[i] for i in range(3)];e2=[c[i]-a[i] for i in range(3)]
        p=[dv[1]*e2[2]-dv[2]*e2[1],dv[2]*e2[0]-dv[0]*e2[2],dv[0]*e2[1]-dv[1]*e2[0]]
        det=sum(e1[i]*p[i] for i in range(3))
        if abs(det)<1e-9: continue
        inv=1/det;s=[o[i]-a[i] for i in range(3)];u=inv*sum(s[i]*p[i] for i in range(3))
        if u<0 or u>1: continue
        q=[s[1]*e1[2]-s[2]*e1[1],s[2]*e1[0]-s[0]*e1[2],s[0]*e1[1]-s[1]*e1[0]]
        v=inv*sum(dv[i]*q[i] for i in range(3))
        if v<0 or u+v>1: continue
        tt=inv*sum(e2[i]*q[i] for i in range(3)); hits.append(round(tt,2))
    return sorted(set(hits))
import sys
k=math.radians(65); KD=(0,-math.cos(k),math.sin(k)); KE=(0,math.sin(k),math.cos(k))
# bracket: FLIP = 180 about X -> (x,-y,-z). M4 holes (world) from Fusion: A (13.1,45.5,-80.9), B (13.1,23.5,-66.2)
B=load('stl/saucer_bracket.stl')
for nm,(y,z) in (('A',(45.5,-80.9)),('B',(23.5,-66.2))):
    print('bracket hole',nm,'ray hits along x:',ray(B,(0,-y,-z),(1,0,0)))
    print('   ray 3 mm off-centre (should hit wall at 13.1..18.1):',ray(B,(0,-y+3.5,-z),(1,0,0)))
# cup slots: ray down z through slot centre x=6.7, y=5 -> should hit nothing (slot open through)
C=load('stl/saucer_cup.stl')
for x in (6.7,-6.7): print('cup slot x',x,'ray down hits:',ray(C,(x,5,50),(0,0,-1)))
print('cup strip x 0 y 5 ray hits (solid expected):',ray(C,(0,5,50),(0,0,-1)))
# fork STL: x unchanged; finger x extents near the top
F=load('stl/saucer_fork.stl')
zs=[t[i] for t in F for i in (2,5,8)]; zt=max(zs); zb=min(zs)
xs=sorted(set(round(t[i],2) for t in F for i in (0,3,6) if [t[2],t[5],t[8]][(0,3,6).index(i)]>zt-3))
print('fork height',round(zt-zb,2),'finger x near top:',min(xs),max(xs))
# fork axis in print coords: cap bottom centre. find centroid x,y of bottom-face verts
bot=[(t[i],t[i+1]) for t in F for i in (0,3,6) if abs(t[i+2]-zb)<0.01]
cx=sum(p[0] for p in bot)/len(bot); cy=sum(p[1] for p in bot)/len(bot)
print('fork axis ray up from bottom (rod hole -> pocket -> ceiling):',ray(F,(cx,cy,zb-1),(0,0,1))[:6])
print('fork ray at 4.3 mm off axis (floor hit expected ~1.8, pocket up to ~12.3):',ray(F,(cx+3.0,cy,zb-1),(0,0,1))[:6])
