"""Revisor: resultado principal (Copom x exposicao) do zero + inferencia alternativa. Usa cel.parquet do r1."""
import duckdb,pandas as pd,numpy as np
from pathlib import Path
R=Path(__file__).resolve().parents[2]; P=R/'data/processed'; O='/tmp/revisor_girino'
c=duckdb.connect(); c.execute("set memory_limit='1GB'; set threads=2")
meses=pd.date_range('2000-01-01','2025-12-01',freq='MS'); T=len(meses)
W=c.sql(f"select mun,ano::int a,(idade//5*5)::int f,sum(mulheres)::double w from '{P}/pop_fem.parquet' where idade between 15 and 49 group by all").df()
muns=np.sort(W.mun.unique()); mi=pd.Series(range(len(muns)),muns); F=list(range(15,50,5))
A=np.zeros((len(muns),7,27)); A[mi[W.mun].values,(W.f.values-15)//5,W.a.values-2000]=W.w.values
B=c.sql(f"select mun,(a-2000)*12+m-1 t,least(greatest(idade//5*5,15),45)::int f,sum(n)::int n from '{O}/cel.parquet' where idade between 10 and 54 group by all").df()
nac=np.zeros((7,T)); np.add.at(nac,((B.f.values-15)//5,B.t.values),B.n.values)
B=B[B.mun.isin(muns)]; N=np.zeros((len(muns),T)); np.add.at(N,(mi[B.mun].values,B.t.values),B.n.values)
E=np.zeros((len(muns),T))
for t in range(T):
    x=t-6; a0=max(x//12,0); f=(x%12)/12; w=A[:,:,a0]*(1-f)+A[:,:,min(x//12+1,26)]*f; E[:,t]=w@(nac[:,t]/w.sum(0))
ce=pd.read_parquet(P/'censo_mun.parquet').set_index('mun'); uf=pd.read_parquet(P/'municipios.parquet').set_index('mun').uf; po=pd.read_parquet(P/'pop_total.parquet').query('ano==2000').set_index('mun').pop_total
D=ce.join(uf,how='inner').join(po.rename('pop'),how='inner'); D['w']=pd.Series(A[:,:,10].sum(1),muns); D=D.dropna(subset=['pagando2000','renda2000','urb2000','aluguel2000','w']); D=D[D.w>0]; print('municipios',len(D))
def bt(D,exp='pagando2000'):
    w=D.w.values; e=D[exp].values; m=np.average(e,weights=w); sd=np.sqrt(np.average((e-m)**2,weights=w)); e=(e-m)/sd
    X=np.column_stack([np.ones(len(D)),np.log(D['pop']),D.urb2000,np.log(D.renda2000),D.aluguel2000,pd.get_dummies(D.uf,drop_first=True)]).astype(float); q=np.sqrt(w)[:,None]
    ix=mi[D.index].values; Y=np.where(E[ix]>0,N[ix]/np.where(E[ix]>0,E[ix],1),1.); Z=np.column_stack([e,X]); return pd.Series(np.linalg.lstsq(Z*q,Y*q,rcond=None)[0][0],meses),sd,m,e,w
b,sd,m,e,w=bt(D); print('dp',round(sd,4),'media',round(m,4)); pub=pd.read_csv(R/'results/tables/inclinacoes_mensais.csv',index_col=0,parse_dates=True).principal; print('max |b meu - publicado|',abs(b-pub).max(),'corr',np.corrcoef(b,pub)[0,1])
print('n efetivo de municipios (pesos)',round(w.sum()**2/(w**2).sum(),1))
cp=pd.read_csv(P/'copom_choques.csv',parse_dates=['data']); cp['mes']=cp.data.values.astype('datetime64[M]'); s=cp[cp.data>='2006'].groupby('mes').s_focus.sum().reindex(meses,fill_value=0.); s[:'2005-12']=np.nan; reu=pd.Series(meses.isin(cp.mes),meses)
z=cp[(cp.data>='2006')&cp.s_focus.notna()]; print('reunioes',len(z),'nao nulas',(z.s_focus.abs()>1e-9).sum(),'ate 2025',((z.s_focus.abs()>1e-9)&(z.data<'2026')).sum())
J={'0-8':(0,8),'9-12':(9,12),'13-24':(13,24),'25-36':(25,36),'37-60':(37,60)}
v=b.values
def med(t,a,z): return v[t+a:t+z+1].mean() if t+a>=0 and t+z<T else np.nan
def monta(j,s,d1=True,base=(-12,-1),nlag=3,fim=None):
    a,z=J[j] if isinstance(j,str) else j; L=[]
    for t in range(T):
        L.append([med(t,a,z)-med(t,*base),s.iloc[t]]+[s.iloc[t-k] if t>=k else np.nan for k in range(1,nlag+1)]+([med(t,-12,-1)-med(t,-24,-13)] if d1 else [])+[1.,t/120.]+[float(meses[t].month==k) for k in range(1,12)])
    M=pd.DataFrame(L,index=meses)['2006':fim].dropna(); return M.index,M[0].values,M.drop(columns=0).values
def nw(X,u,L):
    Z=X*u[:,None]; S=Z.T@Z
    for l in range(1,L+1): G=Z[l:].T@Z[:-l]; S=S+(1-l/(L+1))*(G+G.T)
    I=np.linalg.pinv(X.T@X); return np.sqrt((I@S@I)[0,0])
g=np.random.default_rng(20261231); out=[]
def ri(y,X,perm):
    Q=np.linalg.qr(X[:,1:])[0]; My=y-Q@(Q.T@y); f=lambda S:(lambda R:(R*My[:,None]).sum(0)/(R*R).sum(0))(S-Q@(Q.T@S)); o=f(X[:,:1])[0]; d=f(perm); return o,(1+(abs(d)>=abs(o)-1e-15).sum())/(len(d)+1),d.std()
def bloco(x,L):
    n=len(x); k=[np.arange(i,min(i+L,n)) for i in range(0,n,L)]; return x[np.concatenate([k[i] for i in g.permutation(len(k))])]
for j in J:
    i,y,X=monta(j,s); x=X[:,0]; mt=reu[i].values; n=len(x); se=nw(X,y-X@np.linalg.lstsq(X,y,rcond=None)[0],J[j][1]+3)
    iid=np.column_stack([g.permutation(x) for _ in range(1999)]); 
    def so_reu():
        q=x.copy(); q[mt]=g.permutation(x[mt]); return q
    reuP=np.column_stack([so_reu() for _ in range(1999)]); sin=np.column_stack([iid[:,k]*0+x*g.choice([-1,1],n) for k in range(1999)]); circ=np.column_stack([np.roll(x,k) for k in range(1,n)]); bl=np.column_stack([bloco(x,12) for _ in range(1999)])
    r=[ri(y,X,p) for p in (iid,reuP,sin,circ,bl)]; out.append(dict(janela=j,n=n,nz=int((abs(x)>1e-9).sum()),coef=r[0][0]*100,ep_nw=se*100,p_iid=r[0][1],ep_iid=r[0][2]*100,p_reunioes=r[1][1],p_sinal=r[2][1],p_circular=r[3][1],ep_circ=r[3][2]*100,p_bloco12=r[4][1]))
print(pd.DataFrame(out).round(3).to_string(index=False))
# sensibilidade do passo 2
al=[]
for nm,k in (('publicado',{}),('sem controle da variacao previa',dict(d1=False)),('base -24..-13',dict(base=(-24,-13))),('base -24..-1',dict(base=(-24,-1))),('6 defasagens',dict(nlag=6)),('0 defasagens',dict(nlag=0)),('sem 2025',dict())):
    r=dict(espec=nm)
    for j in J: i,y,X=monta(j,s,**k); o,p,q=ri(y,X,np.column_stack([g.permutation(X[:,0]) for _ in range(999)])); r[j]=f'{o*100:.2f} ({p:.2f})'
    al.append(r)
print(pd.DataFrame(al[:-1]).to_string(index=False))
for a,z in ((-12,-7),(-6,-1)):
    i,y,X=monta((a,z),s,d1=False,base=(-24,-13),nlag=0); o,p,q=ri(y,X,np.column_stack([g.permutation(X[:,0]) for _ in range(1999)])); print('pre-tendencia',a,z,round(o*100,3),'p',p)
# tamanho e poder da aleatorizacao iid com os choques REAIS: simula b ~ AR(12)+mes ajustado a b
from numpy.linalg import lstsq
Z=np.column_stack([np.ones(T-12)]+[v[12-k:T-k] for k in range(1,13)]+[np.arange(T-12)/120.]+[(meses.month[12:]==k)*1. for k in range(1,12)]); cf=lstsq(Z,v[12:],rcond=None)[0]; u=v[12:]-Z@cf; b0=v.copy(); S0=np.nan_to_num(s.values)
rej={(j,ef):0 for j in J for ef in (0,1)}; REP=300; ee={j:[] for j in J}
for r in range(REP):
    x=b0.copy(); er=g.choice(u,T)
    for t in range(12,T): x[t]=cf[0]+cf[1:13]@x[t-12:t][::-1]+cf[13]*(t-12)/120.+(cf[13+meses.month[t]] if meses.month[t]<12 else 0)+er[t]
    for j in J:
        v=x; i,y,X=monta(j,s) if r==0 or True else None; Q=np.linalg.qr(X[:,1:])[0]; My=y-Q@(Q.T@y); P_=np.column_stack([X[:,0]]+[g.permutation(X[:,0]) for _ in range(199)]); M=P_-Q@(Q.T@P_); d=(M*My[:,None]).sum(0)/(M*M).sum(0); rej[j,0]+=(1+(abs(d[1:])>=abs(d[0])).sum())/200<=.05; ee[j].append(d[0]*100)
print('rejeicao nominal 5% sob nulo AR(12), choques reais:',{j:round(rej[j,0]/REP,3) for j in J}); print('dp verdadeiro do estimador (simulado, %)',{j:round(np.std(ee[j]),3) for j in J})
