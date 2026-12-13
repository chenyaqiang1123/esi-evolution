"""Static cross-estimator evaluation of externally prepared numeric dataset summaries.
Exploratory, not autonomous learning or a medical validation.
"""
import csv, hashlib, json, platform
from pathlib import Path
import numpy as np
import sklearn
from sklearn.datasets import load_wine, load_breast_cancer
from sklearn.cluster import KMeans
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import GaussianNB
from sklearn.tree import DecisionTreeClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import balanced_accuracy_score
from threadpoolctl import threadpool_limits

SEEDS=range(30)
KS=(1,4)
MODELS={'logistic':lambda:LogisticRegression(C=1,max_iter=2000),
        'gaussian_nb':GaussianNB,
        'tree':lambda:DecisionTreeClassifier(max_depth=4,random_state=0)}

def serialize(x,y):
    # Fixed dataset schema supplied externally; 1 label byte + float32 features per row.
    return b''.join(bytes([int(c)])+np.asarray(v,dtype='<f4').tobytes() for v,c in zip(x,y))

def deserialize(blob,d):
    size=1+4*d
    assert len(blob)%size==0
    return (np.stack([np.frombuffer(blob[i+1:i+size],dtype='<f4') for i in range(0,len(blob),size)]).astype(float),
            np.array([blob[i] for i in range(0,len(blob),size)]))

def run():
    rows=[]; metadata={}
    with threadpool_limits(limits=1):
        for name,loader in [('wine',load_wine),('wdbc',load_breast_cancer)]:
            data=loader(); x=np.asarray(data.data,dtype=float); y=data.target; d=x.shape[1]; classes=np.unique(y)
            # fixed class-balanced source and current subsets; all other records held out
            nold=30 if name=='wine' else 120; nnew=5 if name=='wine' else 10
            metadata[name]={'n':len(y),'features':d,'classes':len(classes),'old_per_class':nold,'new_per_class':nnew,'sha256':hashlib.sha256(x.astype('<f8').tobytes()+y.astype('<i8').tobytes()).hexdigest()}
            for seed in SEEDS:
                rng=np.random.default_rng(seed); ix=[rng.permutation(np.flatnonzero(y==c)) for c in classes]
                old=np.concatenate([a[:nold] for a in ix]); new=np.concatenate([a[nold:nold+nnew] for a in ix]); test=np.concatenate([a[nold+nnew:] for a in ix]); assert len(set(np.r_[old,new,test]))==len(y)
                # All receiver models use scaling learned from current records only; no source scalers transmitted.
                scale=StandardScaler().fit(x[new]); testx=scale.transform(x[test]); current=scale.transform(x[new]); source=StandardScaler().fit(x[old]); sx=source.transform(x[old]); labels=y[old]
                def evaluate(model_name,extra=None):
                    xx,yy=current,y[new]
                    if extra is not None:
                        a,b=extra; xx=np.concatenate([xx,scale.transform(a)]); yy=np.r_[yy,b]
                    pred=MODELS[model_name]().fit(xx,yy).predict(testx)
                    return float(balanced_accuracy_score(y[test],pred)),float(np.mean(y[test]==pred))
                reset={m:evaluate(m) for m in MODELS}; full={m:evaluate(m,(x[old],y[old])) for m in MODELS}
                for k in KS:
                    proto=[]; exemplar=[]; cys=[]
                    for c in classes:
                        mask=labels==c
                        km=KMeans(n_clusters=k,n_init=10,random_state=seed).fit(sx[mask]); proto.extend(source.inverse_transform(km.cluster_centers_)); exemplar.extend(x[old[mask][:k]]); cys.extend([c]*k)
                    p=serialize(proto,cys); e=serialize(exemplar,cys); assert len(p)==len(e)==len(classes)*k*(1+4*d)
                    pn=deserialize(p,d); en=deserialize(e,d)
                    for m in MODELS:
                        a=evaluate(m,pn); b=evaluate(m,en)
                        rows.append(dict(dataset=name,seed=seed,k=k,model=m,bytes=len(p),test_n=len(test),reset=reset[m][0],prototype=a[0],exemplar=b[0],full=full[m][0],reset_accuracy=reset[m][1],prototype_accuracy=a[1],exemplar_accuracy=b[1],full_accuracy=full[m][1],delta=a[0]-reset[m][0],vs_exemplar=a[0]-b[0]))
    summary=[]
    for name in metadata:
        for k in KS:
            for m in MODELS:
                r=[v for v in rows if (v['dataset'],v['k'],v['model'])==(name,k,m)]
                summary.append(dict(dataset=name,k=k,model=m,bytes=r[0]['bytes'],n_splits=len(r),**{a:float(np.mean([v[a] for v in r])) for a in ('reset','prototype','exemplar','full','delta','vs_exemplar')},positive_splits=sum(v['delta']>0 for v in r),better_than_exemplar_splits=sum(v['vs_exemplar']>0 for v in r)))
    return dict(runtime=dict(python=platform.python_version(),numpy=np.__version__,sklearn=sklearn.__version__),metadata=metadata,design='Fixed static dataset summaries (KMeans class centers), equal-byte exemplar comparator, three fixed receiver estimator families. All preprocessing confined to source/current subsets. Same tasks and feature schema; no model-state exchange, no autonomous agent, no compute/energy matching. Repeated overlapping stratified splits are descriptive.',rows=rows,summary=summary)

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(); p.add_argument('--output',type=Path,default=Path('exp001_portability_results.json')); args=p.parse_args()
    r=run(); args.output.write_text(json.dumps(r,indent=2,allow_nan=False)+'\n'); print(json.dumps({k:v for k,v in r.items() if k!='rows'},indent=2))
