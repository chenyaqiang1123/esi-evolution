"""Offline descriptive precision/weight ablation of fixed class summaries.
Same data as exp001_notes.py; not independent replication or autonomous learning.
"""
import csv
import hashlib
import json
import platform
from pathlib import Path
import numpy as np
import sklearn
from sklearn.datasets import load_digits

BITS=(1,2,4,8)
WEIGHTS=(0.,.2,.5,.8,80/84)
SWAPS=(0,2,4,10)
SEEDS=range(30)


def encode(centers, bits, count):
    levels=2**bits-1
    q=np.rint(np.clip(centers,0,16)/16*levels).astype(np.uint8).reshape(-1)
    packed=np.packbits(((q[:,None] >> np.arange(bits-1,-1,-1)) & 1).astype(np.uint8).ravel())
    return bytes([bits]+[count]*10)+packed.tobytes()


def decode(note):
    bits=note[0]
    assert bits in BITS and len(note)==11+80*bits
    q=np.unpackbits(np.frombuffer(note[11:],dtype=np.uint8)).reshape(640,bits)
    return (q @ (2**np.arange(bits-1,-1,-1))).reshape(10,64)*16/(2**bits-1)


def acc(test,labels,centers):
    pred=((test[:,None,:]-centers[None,:,:])**2).sum(axis=-1).argmin(axis=1)
    return float((pred==labels).mean())


def run():
    data=load_digits(); x=data.data; y=data.target
    rows=[]
    for seed in SEEDS:
        rng=np.random.default_rng(seed)
        ix=[rng.permutation(np.flatnonzero(y==c)) for c in range(10)]
        old=np.stack([a[:80] for a in ix]); new=np.stack([a[80:84] for a in ix]); test=np.concatenate([a[84:] for a in ix])
        assert len(set(old.ravel()) & set(test))==0 and len(set(new.ravel()) & set(test))==0
        assert len(set(old.ravel()) & set(new.ravel()))==0
        proto=x[old].mean(axis=1); exemplar=x[old[:,0]]; current=x[new].mean(axis=1)
        reset=acc(x[test],y[test],current)
        for swaps in SWAPS:
            perm=np.arange(10)
            for i in range(0,swaps,2): perm[i],perm[i+1]=perm[i+1],perm[i]
            for bits in BITS:
                p=encode(proto[perm],bits,80); e=encode(exemplar[perm],bits,1)
                assert len(p)==len(e)==11+80*bits
                p_dec=decode(p); e_dec=decode(e)
                for w in WEIGHTS:
                    a=acc(x[test],y[test],w*p_dec+(1-w)*current)
                    b=acc(x[test],y[test],w*e_dec+(1-w)*current)
                    if w==0: assert a==b==reset
                    rows.append(dict(seed=seed,bits=bits,bytes=len(p),swapped_classes=swaps,weight=w,reset=reset,prototype=a,exemplar=b,delta_proto=a-reset,delta_exemplar=b-reset))
    summaries=[]
    for bits in BITS:
        for swaps in SWAPS:
            for w in WEIGHTS:
                sub=[r for r in rows if (r['bits'],r['swapped_classes'],r['weight'])==(bits,swaps,w)]
                vals=np.array([r['delta_proto'] for r in sub])
                summaries.append(dict(bits=bits,bytes=sub[0]['bytes'],swapped_classes=swaps,weight=w,n_splits=len(sub),**{k:float(np.mean([r[k] for r in sub])) for k in ('reset','prototype','exemplar','delta_proto','delta_exemplar')},proto_delta_sd=float(vals.std(ddof=1)),positive_splits=int((vals>0).sum())))
    return dict(dataset='sklearn load_digits',dataset_sha256=hashlib.sha256(np.asarray(x,dtype='<f8').tobytes()+np.asarray(y,dtype='<i8').tobytes()).hexdigest(),runtime=dict(python=platform.python_version(),numpy=np.__version__,sklearn=sklearn.__version__),design='Fixed 64 features; same 30 overlapping splits as prior study; induced historical label swaps; equal byte ceiling and fixed shared mixing weights; no energy measurement or new independent test data.',rows=rows,summary=summaries)

if __name__=='__main__':
    result=run()
    print(json.dumps(result,indent=2,allow_nan=False))
