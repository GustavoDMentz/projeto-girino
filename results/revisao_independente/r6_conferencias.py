"""Revisor: conferencias avulsas de numeros do texto."""
import json,io,contextlib
from pathlib import Path
A=Path(__file__).resolve().parent; s4=(A/'r4_extras.py').read_text(); s4=s4[:s4.index("for v in('venda_m2'")]; exec(s4)
R=A.parents[1]; P=R/'data/processed'
d=pd.read_parquet(P/'painel_cidades.parquet'); d['t']=pd.PeriodIndex(d.tt,freq='Q'); print('esforco')
for v in('esf','esf_aluguel'):
    s=d.dropna(subset=[v+'_l',v+'_f']); r=reg(s,'y',[v+'_l',v+'_f'],['mun','tt'],'e','mun'); lin(v+' passado',r,0); lin(v+' futuro',r,1); r=tend(s,'y',[v+'_l',v+'_f']); lin(v+' tend cidade passado',r,0); lin(v+' tend cidade futuro',r,1)
rc=pd.DataFrame(json.load(open(R/'data/raw/sidra/rc_nasc.json'))); print(rc.iloc[0].to_dict()); rc=rc[1:]; rc['v']=pd.to_numeric(rc.V,errors='coerce'); vs=[c for c in rc if c.endswith('N')]; print(rc[rc.D3C.isin(['2003','2024','2025'])|rc.D2C.isin(['2003','2024','2025'])][vs+['V']].to_string())
src=(A/'r2_principal.py').read_text(); ns={'__file__':str(A/'r2_principal.py')}
with contextlib.redirect_stdout(io.StringIO()): exec(src[:src.index("for j in J:\n")],ns)
D=ns['D']; bt=ns['bt']; w=D.w.values
X=np.column_stack([np.ones(len(D)),np.log(D['pop']),D.urb2000,np.log(D.renda2000),D.aluguel2000,pd.get_dummies(D.uf,drop_first=True)]).astype(float); q_=np.sqrt(w)[:,None]
res=lambda v:v-X@np.linalg.lstsq(X*q_,v*q_[:,0],rcond=None)[0]
e=res(D.pagando2000.values); 
for c_ in('pagando2010','pagando2022'):
    v=D[c_].fillna(D[c_].mean()).values; r=res(v); print('corr parcial',c_,round((w*e*r).sum()/np.sqrt((w*e*e).sum()*(w*r*r).sum()),3))
h=w*e*e; h=pd.Series(h/h.sum(),D.index); nm=pd.read_parquet(P/'municipios.parquet').set_index('mun').nome; print('peso dos municipios na inclinacao b_t:',[(nm[i],round(x,3)) for i,x in h.nlargest(6).items()],'10 maiores',round(h.nlargest(10).sum(),2),'50 maiores',round(h.nlargest(50).sum(),2))
g=ns['g']
def inf(b,j,**k):
    ns['v']=b.values; exec('v=globals()["v"]',ns); i,y,Z=ns['monta'](j,ns['s'],**k); o,p,sd=ns['ri'](y,Z,np.column_stack([g.permutation(Z[:,0]) for _ in range(1999)])); return f'{o*100:.2f} (p={p:.3f})'
b=ns['b']; print('9-60 principal',inf(b,(9,60)),'| exposicao 2010:',{j:inf(bt(D.dropna(subset=["pagando2010"]),"pagando2010")[0],j) for j in('0-8','13-24','37-60')}, '9-60',inf(bt(D.dropna(subset=["pagando2010"]),"pagando2010")[0],(9,60)))
top=h.nlargest(10).index; print('sem os 10 municipios de maior alavancagem',{j:inf(bt(D[~D.index.isin(top)])[0],j) for j in ns['J']})
b2,sd,m,_,_=bt(D[D.uf!='SP']); print('sem SP',{j:inf(b2,j) for j in ns['J']})
