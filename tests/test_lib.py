import sys,importlib; from pathlib import Path
import numpy as np,pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src')); import lib
def serie(beta,seed,rho=.6,T=300):
    g=np.random.default_rng(seed); ix=pd.date_range('2001-01-01',periods=T,freq='MS'); s=np.where(g.random(T)<.12,g.choice([-.5,-.25,.25,.5],T),0.)
    u=np.zeros(T)
    for t in range(1,T): u[t]=rho*u[t-1]+g.normal(0,.002)
    ef=np.zeros(T)
    for t in range(T): ef[t]=beta*s[max(0,t-24):max(0,t-12)].sum()
    return pd.Series(u+ef,ix),pd.Series(s,ix)
def test_lp_recupera_efeito_no_horizonte_certo():
    r=[lib.lp(*serie(-.05,k),(13,24))[0] for k in range(25)]; z=[lib.lp(*serie(-.05,k),(0,8))[0] for k in range(25)]
    assert abs(np.mean(r)+.05)<.008 and abs(np.mean(z))<.008
def test_ri_tamanho_nominal():
    p=[]
    for k in range(120):
        c,e,n,X,y=lib.lp(*serie(0,k+500),(13,24)); p.append(lib.ri(X,y,B=199,seed=k)[0])
    assert np.mean(np.array(p)<.05)<.12
def test_inclinacao_fwl():
    g=np.random.default_rng(0); n=800; X=np.c_[np.ones(n),g.normal(size=(n,2))]; e=X[:,1]*.7+g.normal(size=n); w=g.uniform(1,5,n)
    Y=pd.DataFrame({t:1+.3*t*e+X[:,1]*2+g.normal(0,.01,n) for t in(1,2)}); b=lib.inclinacoes(Y,e,X,w); assert np.allclose(b,[.3,.6],atol=.005)
def test_twfe():
    g=np.random.default_rng(1); d=pd.DataFrame([(i,t) for i in range(60) for t in range(20)],columns=['i','t']); a=g.normal(size=60);b=g.normal(size=20)
    d['x']=g.normal(size=len(d))+a[d.i]; d['w']=1+a[d.i]**2; d['y']=.4*d.x+a[d.i]*3+b[d.t]+g.normal(0,.1,len(d)); r=lib.twfe(d,'y',['x'],'i','t','w'); assert abs(r.coef[0]-.4)<.02 and r.ep[0]<.02
def test_bh(): assert np.allclose(lib.bh([.01,.04,.03,.5]),[.04,.0533333,.0533333,.5])
def test_prestacao():
    h=importlib.util.spec_from_file_location
    i=.01; n=360; s=80000; ta=((1+i)**12-1)*100
    src=(lib.R/'src/06_habitacao.py').read_text(); a=src.index('PREM=dict'); b=src.index('def sidt'); ns={}; exec(src[a:b],ns)
    p=dict(ns['PREM'],mip_mes=0,dfi_mes_valor=0,tarifa=0); assert abs(ns['prest'](100000,ta,p)-(s/n+s*i))<1e-6 and abs(ns['prest'](100000,ta,p,'PRICE')-822.89)<.01
