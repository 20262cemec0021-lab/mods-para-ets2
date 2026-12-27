import sys,re,glob,os,math,struct
R=sys.argv[1]; bad=0
h=lambda s:struct.unpack('>f',bytes.fromhex(s))[0]
def rows(b): return [l for l in b.splitlines() if re.match(r'\s+\d+\s+?\(|\s+\d+\(',l)]
files={'/'+os.path.relpath(f,R) for f in glob.glob(R+'/**/*',recursive=True) if os.path.isfile(f)}
for f in sorted(files):
    t=open(R+f,errors='replace').read()
    if f.endswith('.pim'):
        s=n=0
        for p in t.split('Piece {')[1:]:
            nv=int(re.search(r'VertexCount: (\d+)',p)[1]); nt=int(re.search(r'TriangleCount: (\d+)',p)[1]); st=p.split('Stream {')
            F=lambda b:[[h(x) for x in re.findall('&([0-9a-f]{8})',l)] for l in rows(b)]
            V,N=F(st[1]),F(st[2]); T=[list(map(int,re.findall(r'\d+',l)))[1:4] for l in rows(p.split('Triangles {')[1].split('}')[0])]
            if len(V)!=nv or len(T)!=nt or max(map(max,T))>=nv: bad+=1;print('CONTAGEM',f,len(V),nv,len(T),nt)
            for a,b,c in T:
                u=[V[b][i]-V[a][i] for i in range(3)];w=[V[c][i]-V[a][i] for i in range(3)]
                x=(u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]); n+=1; s+=sum(x[i]*N[a][i] for i in range(3))<0
        print('%-55s orientacao ok %.1f%%'%(f,100*s/n))
    if f.endswith(('.sii','.pit')):
        if t.count('{')!=t.count('}'): bad+=1;print('CHAVES',f)
        for q in re.findall(r'"(/[^"]+)"',t):
            c=q.replace('.pmd','.pim').replace('.pmc','.pic')
            if f.endswith('.pit') : c=q+'.tobj'
            if re.search('l1113|vw_24250|vw24250',q) and c not in files: bad+=1;print('FALTA',f,q)
        for u in re.findall(r'^\w+ : ([\w.]+)$',t,re.M):
            for k in u.strip('.').split('.'):
                if len(k)>12: print('NOME LONGO',k,f); bad+=1
print('arquivos',len(files),'problemas',bad)
