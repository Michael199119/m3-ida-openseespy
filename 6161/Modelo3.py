"""Modelo3 6161. Control modal y dinámico en kN, m, s."""
import motor
from motor import csv,json,o,Path,np,plt,E,fy,RY
L=3
viga_id='IPN400_6m'
col_id='HEB900_3m'
def seccion(viga):
    motor.configurar(motor.geo['IPN400' if viga else 'HEB900'],6 if viga else L)
    return motor.seccion(viga)
motor.configurar(motor.geo['HEB900'],L)
LpC,Izc,Iyc=motor.LpC,motor.Izc,motor.Iyc
motor.configurar(motor.geo['IPN400'],6)
LpV,K,Iyv=motor.LpV,motor.K,motor.Iyv
def imk():
    motor.configurar(motor.geo['IPN400'],6)
    return motor.imk()
def asignaciones(out):
    filas=[]
    for tag in sorted(o.getEleTags()):
        if 'truss' in o.eleType(tag).lower():continue
        n1,n2=o.eleNodes(tag)
        delta=np.subtract(o.nodeCoord(n2),o.nodeCoord(n1))
        assert np.isclose(np.linalg.norm(delta),L if delta[2] else 6)
        eje='XYZ'[np.argmax(abs(delta))]
        tipo=col_id if eje=='Z' else viga_id
        lp=motor.parametros[tipo]['Lp_m']
        pesos=o.eleResponse(tag,'integrationWeights')
        assert len(pesos)==6 and np.allclose([pesos[0],pesos[-1]],lp)
        for extremo,n,j in [('I',n1,1),('J',n2,6)]:
            filas.append([tag,round(o.nodeCoord(n2,3)/L),eje,n1,n2,extremo,n,j,tipo,lp])
    assert len(filas)==408 and sum(r[8]==viga_id for r in filas)==216
    with (out/'asignaciones.csv').open('w') as f:
        csv.writer(f).writerows([['Elemento','Piso','Eje','Nodo I','Nodo J','Extremo','Nodo','Sección','Tipo','Lp m']]+filas)
def rotulas():
    for tag in o.getEleTags():
        if 'truss' in o.eleType(tag).lower():continue
        n,m=o.eleNodes(tag)
        viga=o.nodeCoord(n,3)==o.nodeCoord(m,3)
        lp=LpV if viga else LpC
        for j,node in [(1,n),(6,m)]:
            P,Mz,My=o.eleResponse(tag,'section',j,'force')[:3]
            _,kz,ky=o.eleResponse(tag,'section',j,'deformation')[:3]
            th=lp*kz
            pl=th-Mz/K if viga else lp*(kz-Mz/(E*Izc))
            yield [tag,node,'IPN400' if viga else 'HEB900',P,Mz,My,kz,ky,th,pl,lp*(ky-My/(E*(Iyv if viga else Iyc)))]
def construir():
    # Escenario condicional D = m g, incluye acero. Sin aplicar cargas anteriores.
    nodal=json.loads(Path(__file__).with_name('nodal.json').read_text())
    datos=json.loads(Path(__file__).with_name('masas.json').read_text())
    o.wipe()
    o.model('basic','-ndm',3,'-ndf',6)
    ab,ac=seccion(True),seccion(False)
    # Eje y local vertical en ambas familias de vigas
    o.geomTransf('Linear',1,0,-1,0)
    o.geomTransf('Linear',2,1,0,0)
    o.geomTransf('PDelta',3,0,1,0)
    o.geomTransf('PDelta',4,1,0,0)
    grid=[(i,j) for i in range(4) for j in range(4)]
    g=9.80665

    masas=[]
    pesos=[]
    o.timeSeries('Linear',1)
    o.pattern('Plain',1,1)
    tag=0
    for k in range(7):
        for i,j in grid:
            n=nodo(k,i,j)
            o.node(n,6*i,6*j,L*k)
            if not k:
                o.fix(n,1,1,1,1,1,1)
        if not k:
            continue
        o.node(k+1000,9.0,9.0,k*L)
        o.fix(k+1000,0,0,1,1,1,0)
        o.rigidDiaphragm(3,k+1000,*[nodo(k,i,j) for i,j in grid])
        peso=0.
        for i,j in grid:
            n=nodo(k,i,j)
            tag+=1
            o.element('forceBeamColumn',tag,n-100,n,4 if j in (1,2) else 3,3,'-iter',60,1e-15)
            carga=g*nodal[str(100*k+4*i+j+1)]
            o.load(n,0,0,-carga,0,0,0)
            peso+=carga
            for eje,di,dj in [(1,1,0),(2,0,1)]:
                if i+di>3 or j+dj>3:
                    continue
                tag+=1
                if eje==1 and j in (1,2): o.element('Truss',tag,n,nodo(k,i+di,j+dj),ab,5)
                else: o.element('forceBeamColumn',tag,n,nodo(k,i+di,j+dj),eje,1,'-iter',60,1e-15)
        mass,inercia=datos[k-1]
        o.mass(1000+k,mass,mass,0,0,0,inercia)
        masas.append(mass)
        pesos.append(peso)
    if tag!=240 or not np.allclose(pesos,g*np.array(masas)):
        raise ValueError('Revisar geometría o áreas tributarias')
    return masas,pesos
def nodo(k,i,j):
    return 100*k+10*i+j+1


if __name__=='__main__':
    mass,W=construir()
    o.constraints('Transformation')
    o.numberer('RCM')
    o.system('UmfPack')
    o.test('NormDispIncr',1e-9,50)
    o.algorithm('Newton')
    o.integrator('LoadControl',.1)
    o.analysis('Static')
    if o.analyze(10):raise RuntimeError('Fallo gravitacional')
    o.loadConst('-time',0.)
    o.reactions()
    R=sum(o.nodeReaction(nodo(0,i,j),3) for i in range(4) for j in range(4))
    assert abs(R-sum(W))<1e-6
    M=np.array([o.nodeMass(n) for n in range(1001,1007)])[:,[0,1,5]]
    T=2*np.pi/np.sqrt(o.eigen('-fullGenLapack',18))
    P=[]
    for i in range(1,19):
        v=np.array([o.nodeEigenvector(n,i) for n in range(1001,1007)])[:,[0,1,5]]
        P.append(100*(M*v).sum(0)**2/((M*v*v).sum()*M.sum(0)))
    assert np.allclose(np.sum(P,0),100)
    x,y,_=np.argmax(P,axis=0)
    ref=json.loads(Path(__file__).with_name('modal_reference.json').read_text())['Tx_s']
    resultado=dict(masa_t=mass,reaccion_kN=R,Tx=T[x],Tx_original=ref,error_X_pct=100*(T[x]/ref-1),Ty_libre=T[y],participacion_X_pct=P[x][0])
    print(resultado)
    Path('modal3.json').write_text(json.dumps(resultado,indent=2))
