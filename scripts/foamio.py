import numpy as np, re
def _body(path):
    b=open(path,'rb').read()
    i=b.find(b'FoamFile'); j=b.find(b'}',i); hdr=b[i:j].decode('latin1')
    binary='binary' in re.search(r'format\s+(\w+)',hdr).group(1)
    return b, j+1, binary
def read_list_at(b,pos,binary,dtype,ncomp=1):
    m=re.compile(rb'\s*(\d+)\s*\(').match(b,pos) or None
    # find count then '('
    mm=re.compile(rb'(\d+)\s*\(').search(b,pos)
    n=int(mm.group(1)); s=mm.end()
    if binary:
        size=np.dtype(dtype).itemsize*ncomp*n
        arr=np.frombuffer(b[s:s+size],dtype=dtype).copy(); end=s+size+1
    else:
        e=b.find(b')\n',s) if ncomp==1 else None
        if ncomp==1:
            e=b.find(b')',s); arr=np.array(b[s:e].split(),dtype=dtype); end=e+1
        else:
            e=b.find(b'\n)',s); txt=b[s:e].replace(b'(',b' ').replace(b')',b' '); arr=np.array(txt.split(),dtype=dtype); end=e+2
    return (arr.reshape(n,ncomp) if ncomp>1 else arr), end
def read_labels(path):
    b,p,binary=_body(path); return read_list_at(b,p,binary,np.int32)[0]
def read_field(path,ncomp=1):
    """returns internal array and dict patch-> array or scalar"""
    b,p,binary=_body(path)
    i=b.find(b'internalField',p)
    if b[i:i+60].find(b'nonuniform')>=0:
        arr,end=read_list_at(b,i,binary,np.float64,ncomp)
    else:
        raise ValueError('uniform internal')
    bf={}
    j=b.find(b'boundaryField',end)
    for m in re.finditer(rb'\n    (\w+)\n    \{',b[j:]):
        name=m.group(1).decode(); s=j+m.end()
        e=b.find(b'\n    }',s); blk=b[s:e]
        k=blk.find(b'value')
        if k<0: bf[name]=None; continue
        if blk[k:k+40].find(b'nonuniform')>=0:
            a,_=read_list_at(b,s+k,binary,np.float64,ncomp); bf[name]=a
        else:
            mm=re.search(rb'uniform\s+\(?([-\d.eE+ ]+)\)?',blk[k:]); bf[name]=np.array(mm.group(1).split(),float)
    return arr,bf
def read_boundary(path):
    t=open(path,'rb').read().decode('latin1')
    out={}
    for m in re.finditer(r'\n    (\w+)\n    \{(.*?)\n    \}',t,re.S):
        nf=int(re.search(r'nFaces\s+(\d+)',m.group(2)).group(1)); sf=int(re.search(r'startFace\s+(\d+)',m.group(2)).group(1))
        out[m.group(1)]=(sf,nf)
    return out
