"""Planilha ods do Painel -> JSON dos alunos (fica em privado/, NÃO vai ao GitHub).
Uso: python3 extrair.py planilha.ods privado/alunos.json"""
import re,sys,html
from xml.etree import ElementTree as ET
ns={'t':'urn:oasis:names:tc:opendocument:xmlns:table:1.0','x':'urn:oasis:names:tc:opendocument:xmlns:text:1.0','o':'urn:oasis:names:tc:opendocument:xmlns:office:1.0'}
T='{%s}'%ns['t'];O='{%s}'%ns['o']
def load():
    r=ET.parse('content.xml').getroot();out={}
    for tb in r.iter(T+'table'):
        rows=[]
        for tr in tb.iter(T+'table-row'):
            rr=[]
            for c in tr:
                if c.tag not in(T+'table-cell',T+'covered-table-cell'):continue
                n=int(c.get(T+'number-columns-repeated','1'))
                v=c.get(O+'value'); 
                if v is None: v=''.join(''.join(p.itertext()) for p in c.findall('x:p',ns)) or None
                else: v=float(v)
                rr+= [v]*min(n,60)
            rep=int(tr.get(T+'number-rows-repeated','1'))
            if any(x is not None for x in rr): rows+= [rr]*min(rep,5)
        out[tb.get(T+'name')]=rows
    return out

import sys,os,json,zipfile,tempfile
DISC={'FIL':'Filosofia','SOC':'Sociedade, Pensamento e Geopolítica','EDU':'Educação Digital e Midiática','ETI':'Ética e Meio Ambiente','PEN':'Pensamento Computacional'}
def col(h,u):
    for nome in (f'{u}ª un. · Nota da unidade',f'{u}ª un. · Nota',f'{u}ª un. · Conceito'):
        if nome in h: return h.index(nome)
def main(ods,saida):
    zipfile.ZipFile(ods).extract('content.xml','.')
    alunos={}
    for aba,rows in load().items():
        turma,sig=aba.split('-');h=rows[0]
        cols=[col(h,u) for u in (1,2,3)]
        for r in rows[1:]:
            mat=str(int(r[1]));a=alunos.setdefault(mat,{'nome':r[2],'itens':[]})
            v=[(r[c] if c is not None else None) for c in cols]
            if all(x is None for x in v): continue
            a['itens'].append({'turma':turma,'disc':DISC.get(sig,sig),'un':v})
    json.dump(alunos,open(saida,'w'),ensure_ascii=False)
    print(len(alunos),'alunos')
if __name__=='__main__':
    t=tempfile.mkdtemp();os.chdir(t);main(os.path.abspath(sys.argv[1]) if False else sys.argv[1],sys.argv[2])
