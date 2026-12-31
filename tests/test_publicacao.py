import re; from pathlib import Path
R=Path(__file__).resolve().parents[1]
def test_links_e_imagens_existem():
    for f in [R/'README.md',*(R/'docs').glob('*.md')]:
        for a in re.findall(r'(?:\]\(|src="|srcset=")(?!https?:|#)([^)"#]+)',f.read_text()): assert (f.parent/a).exists(),(f.name,a)
def test_ancoras_do_readme():
    s=(R/'README.md').read_text(); h={re.sub(r'[^\w\- ]','',t.lower()).strip().replace(' ','-') for t in re.findall(r'^#+ (.+)$',s,re.M)}
    for a in re.findall(r'\]\(#([^)]+)\)',s): assert a in h,a
def test_sem_caminhos_pessoais():
    for f in R.rglob('*'):
        if f.suffix in('.py','.md','.sh','.html','.json','.txt','.csv') and not {'.venv','data','proposta','pdf','logs'}&set(f.relative_to(R).parts) and f.name!='test_publicacao.py': assert not re.search(r'/home/\w|/mnt/dados',f.read_text(errors='ignore')),f
