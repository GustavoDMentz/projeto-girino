"""Revisor: janela conjunta, calibracao do MDE e escalas."""
from pathlib import Path
A=Path(__file__).resolve().parent; src=(A/'r2_principal.py').read_text().split("out=[]\n")[0].replace("; out=[]",""); ns={'__file__':str(A/'r2_principal.py')}
i=(A/'r2_principal.py').read_text().index("for j in J:\n"); exec((A/'r2_principal.py').read_text()[:i],ns); globals().update(ns)
def p(j,s,**k):
    i,y,X=monta(j,s,**k); o,pv,sd_=ri(y,X,np.column_stack([g.permutation(X[:,0]) for _ in range(1999)])); return round(o*100,3),round(sd_*100,3),pv,len(y)
for w in((9,60),(13,60),(9,36),(13,36)): print('janela conjunta',w,p(w,s))
# injecao: soma efeito real a b com os residuos observados e mede poder
for ef in(-.0014,-.0036,-.005):
    i,y,X=monta('13-24',s); Q=np.linalg.qr(X[:,1:])[0]; r=y-X@np.linalg.lstsq(X,y,rcond=None)[0]; rej=0; n=400
    for _ in range(n):
        k=g.integers(0,len(r)); yy=ef*X[:,0]+np.roll(r,k)*g.choice([-1,1]); My=yy-Q@(Q.T@yy); P_=np.column_stack([X[:,0]]+[g.permutation(X[:,0]) for _ in range(299)]); M=P_-Q@(Q.T@P_); d=(M*My[:,None]).sum(0)/(M*M).sum(0); rej+=(1+(abs(d[1:])>=abs(d[0])).sum())/300<=.05
    print('poder 13-24 efeito',ef,round(rej/n,3))
