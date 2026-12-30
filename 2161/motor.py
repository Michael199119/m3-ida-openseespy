"""2161. Verificación sin IDA. Unidades kN, m, rad. Ver JUSTIFICACION.md."""
import json,csv
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import openseespy.opensees as o
E,F,L=199947980.,248211.28,3.
# Sección bruta. Ry se deja sin asignar hasta documentar grado y producto.
RY=None
def fy():
    return F if RY is None else F*RY
Av,Izv,Iyv,Jv,Zv=.00228,9.35e-6,5.47e-7,6.57e-8,136e-6
Ac,Izc,Iyc,Jc=.00781,5.696e-5,2.003e-5,5.97e-7
LpV,LpC=L/40,.5*.2
K=6*E*Izv/L
tp,tpc,tu=.035,.180,.080
def imk():
    My=fy()*Zv
    return [tp+(ratio-1)*My/K,tpc,tu,My,ratio,resid]
def seccion(viga):
    G=E/2.6
    if viga:
        # Ribeiro et al., corrección de flexibilidad solo en Mz.
        r=LpV/L
        if not 0<r<1/8:raise ValueError('Longitud de viga no admisible')
        b1=-6*(3*r-24*r*r+32*r**3)/(1-8*r)**2
        b2=3*(3-48*r+224*r*r-256*r**3)/(3-16*r)**2
        h=(1-8*r)/np.sqrt(12)
        x=np.array([0,8*r/3,.5-h,.5+h,1-8*r/3,1])
        weights=np.array([r,3*r,.5-4*r,.5-4*r,3*r,r])
        matriz=np.array([1-x,x])
        flex=(matriz*(weights/[6*r,b1,b2,b2,b1,6*r]))@matriz.T
        np.testing.assert_allclose(flex, np.array([[2,1],[1,2]])/6,atol=1e-12,rtol=0)
        lado=imk()
        lado[:3]=[v/LpV for v in lado[:3]]
        o.uniaxialMaterial('IMKBilin',11,K*LpV,*lado,*lado,*[l/LpV for l in lambdas],1,1,1,1,1)
        for tag,k in enumerate([b1*E*Izv,b2*E*Izv,E*Av,E*Iyv,G*Jv],12):
            o.uniaxialMaterial('Elastic',tag,k)
        for j in (11,12,13):
            o.section('Aggregator',j,14,'P',j,'Mz',15,'My',16,'T')
        o.beamIntegration('UserDefined',1,6,11,12,13,13,12,11,*x,*weights)
        return Av
    if not 0<LpC<L/8:raise ValueError('Longitud de columna no admisible')
    o.section('Elastic',4,E,Ac,Izc,Iyc,G,Jc)
    o.uniaxialMaterial('Steel02',5,fy(),E,*steel)
    o.section('Fiber',3,'-GJ',G*Jc)
    a0=H/2-T
    for y,b,a,n,m in [(-H/2,B,T,6,12),(a0,B,T,6,12),(-a0,W,2*a0,32,4)]:
        o.patch('rect',5,n,m,y,-b/2,y+a,b/2)
    u,v=np.polynomial.legendre.leggauss(16)
    for ang,wt in zip((u+1)*np.pi/4,v*np.pi/4):
        width=R*(1-np.sin(ang))
        area=wt*R*np.sin(ang)*width
        for a in (-1,1):
            for b in (-1,1):
                o.fiber(a*(a0-R*(1-np.cos(ang))),b*(W+width)/2,area,5)
    o.beamIntegration('HingeRadau',3,3,LpC,3,LpC,4)
    return Ac

def ensayo(v,p,r,step):
    o.wipe()
    o.model('basic','-ndm',3,'-ndf',6)
    A=seccion(v)
    o.node(1,0,0,0)
    o.node(2,L,0,0)
    o.fix(1,1,1,1,1,1,1)
    o.fix(2,0,0,0,1,0,0)
    o.geomTransf('Linear',1,0,0,1)
    o.element('forceBeamColumn',1,1,2,1,1 if v else 3,'-iter',60,1e-14)
    o.timeSeries('Linear',1)
    o.pattern('Plain',1,1)
    o.load(2,-p*A*fy(),0,0,0,0,0)
    o.constraints('Transformation')
    o.numberer('Plain')
    o.system('BandGeneral')
    o.test('NormDispIncr',1e-11,40)
    o.algorithm('Newton')
    o.integrator('LoadControl',.1)
    o.analysis('Static')
    if o.analyze(10):raise RuntimeError('axial')
    o.loadConst('-time',0.)
    o.pattern('Plain',2,1)
    o.sp(2,2,L)
    o.sp(2,3,-L*r)
    x=np.array(o.eleResponse(1,'integrationPoints'))
    w=np.array(o.eleResponse(1,'integrationWeights'))
    data=[]
    def leer(i):
        P,M,N=o.eleResponse(1,'section',1,'force')[:3]
        k=np.array([o.eleResponse(1,'section',j,'deformation')[1:3] for j in range(1,7)])
        t=np.array([o.nodeDisp(2,2),-o.nodeDisp(2,3)])/L
        err=max(abs(t-(w*(1-x/L))@k))
        o.reactions()
        eq=max(abs(M-o.nodeReaction(2,2)*L),abs(N+o.nodeReaction(2,3)*L),abs(P+p*A*fy()))
        data.append([i,*t,P,M,N,*k[0],w[0]*k[0,0],err,eq])
    leer(0)
    stats=[]
    for i,a in enumerate(([.005,.015,.03,.045,.045,.055] if v else [.005,.015,.03,.03]),1):
        start=len(data)-1
        for target in [a,-a,0]:
            dt=target-o.getTime()
            n=round(abs(dt)/step)
            o.integrator('LoadControl',dt/n)
            for _ in range(n):
                if o.analyze(1):raise RuntimeError((i,target,o.getTime()))
                leer(i)
        d=np.array(data[start:])
        work=np.sum(np.diff(d[:,1:3],axis=0)*(d[1:,4:6]+d[:-1,4:6])/2)
        stats.append(dict(amplitud_rad=a,Mz_max=float(d[:,4].max()),Mz_min=float(d[:,4].min()),trabajo_lateral_kJ=float(work)))
    d=np.array(data)
    s=dict(ciclos=stats,error_rad=max(d[:,9]),error_equilibrio_numerico=max(d[:,10]))
    if v:
        s['error_conversion_rad']=max(abs(d[:,1]-d[:,8]-d[:,4]/K))
        o.wipe()
        o.uniaxialMaterial('IMKBilin',99,K,*imk(),*imk(),*lambdas,1,1,1,1,1)
        o.testUniaxialMaterial(99)
        e=[]
        for row in d:
            o.setStrain(float(row[8]))
            e.append(abs(row[4]-o.getStress()))
        s['error_IMK_kNm']=max(e)
    return d,s
def configurar(row,longitud):
    global L,H,B,W,T,R,Av,Izv,Iyv,Jv,Zv,Ac,Izc,Iyc,Jc,K,LpC,LpV
    L=longitud
    H,B,W,T,R=[float(row[k])/1000 for k in ['d','b','tw','tf','r']]
    Av=Ac=float(row['A'])*1e-6
    Izv,Iyv,Jv=Izc,Iyc,Jc=[float(row[k])*1e-12 for k in ['I_f','I_d','J']]
    Zv=float(row['Z_f'])*1e-9
    K=6*E*Izv/L
    global tp,tpc,tu,ratio,resid,lambdas,steel
    key=f"{row['Perfil']}_{longitud:g}m"
    p=parametros[key]
    assert 0<p['Lp_m']<L/8
    if key.startswith('IPN'):
        LpV=p['Lp_m']
        tp,tpc,tu,ratio,resid,l1,l2,l3=[p[k] for k in 'tp_plastica Upc Uu Mc_My Mr_My LS LC LK'.split()]
        lambdas=[l1,l2,l3]
        if min(tp,tpc,*lambdas)<=0 or not 0<=resid<1<ratio or tu<=tp+ratio*fy()*Zv/K:
            raise ValueError('Revisar envolvente '+key)
    else:
        LpC=p['Lp_m']
        steel=[p[k] for k in 'b R0 cR1 cR2'.split()]
        if not(0<steel[0]<1 and steel[1]>0 and 0<steel[2]<1 and steel[3]>0):raise ValueError(key)
def cargar():
    base=Path(__file__).parent
    with open(base/'geometria.csv') as f: geo={a['Perfil']:a for a in csv.DictReader(f)}
    with open(base/'parametros.csv') as f:
        params={a['tipo']:{k:float(v) for k,v in a.items() if v and k!='tipo'} for a in csv.DictReader(f)}
    assert set(params)=={'IPN300_6m','HEB360_3m'} and set(geo)=={'HEB360','IPN300'}
    return geo,params
geo,parametros=cargar()
