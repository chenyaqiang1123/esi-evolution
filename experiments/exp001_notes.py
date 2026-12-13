"""Fixed offline experiment on measured handwritten digits. No live agents."""
import json
import platform
import hashlib
import numpy as np
import sklearn
from sklearn.datasets import load_digits

SEEDS = range(30)
OLD_PER_CLASS = 80
NEW_PER_CLASS = 4
FEATURES = (8, 16, 32, 64)
DRIFTS = (0, 2, 4, 10)


def means(x, y):
    return np.stack([x[y == c].mean(axis=0) for c in range(10)])


def classify(x, centers):
    return ((x[:, None, :] - centers[None, :, :]) ** 2).sum(axis=2).argmin(axis=1)


def summarize(data):
    x, y = data.data.astype(np.float64), data.target
    rows = []
    for seed in SEEDS:
        rng = np.random.default_rng(seed)
        old, new, test = [], [], []
        for c in range(10):
            idx = rng.permutation(np.flatnonzero(y == c))
            old.extend(idx[:OLD_PER_CLASS])
            new.extend(idx[OLD_PER_CLASS:OLD_PER_CLASS+NEW_PER_CLASS])
            test.extend(idx[OLD_PER_CLASS+NEW_PER_CLASS:])
        old, new, test = map(np.array, (old, new, test))
        # A fixed random feature order chosen before observing labels or test values.
        order = np.random.default_rng(20261213).permutation(64)
        current = means(x[new], y[new])
        # Predecessor's static numeric summary; the successor receives only bytes.
        base = means(x[old], y[old])
        central = means(x[np.r_[old,new]], y[np.r_[old,new]])
        ref = (OLD_PER_CLASS*base + NEW_PER_CLASS*current)/(OLD_PER_CLASS+NEW_PER_CLASS)
        assert np.allclose(central, ref)
        acc = lambda centers, cols: float(np.mean(classify(x[test][:,cols], centers) == y[test]))
        for k in FEATURES:
            cols = order[:k]
            # Fixed 0.1 intensity precision; values 0..160 fit uint8. Format known externally.
            # Byte count includes one byte feature count, 10 class counts, feature indices,
            # and 10*k quantized means; no executable code or inherited state.
            for drift in DRIFTS:
                # Swap labels in fixed pairs among drift classes in historical records only.
                perm = np.arange(10)
                for i in range(0, drift, 2):
                    perm[i], perm[i+1] = perm[i+1], perm[i]
                q = np.rint(base[perm][:,cols]*10).astype(np.uint8)
                note = bytes([k]+[OLD_PER_CLASS]*10+cols.tolist())+q.tobytes()
                assert len(note) == 11+11*k
                received_k = note[0]
                received_counts = np.frombuffer(note[1:11], dtype=np.uint8).astype(float)
                received_cols = np.frombuffer(note[11:11+received_k],dtype=np.uint8)
                received = np.frombuffer(note[11+received_k:],dtype=np.uint8).reshape(10,received_k)/10
                # Fresh fixed estimator combines received summaries and new observations.
                # No adaptive learner, no note generation from its own outputs.
                inherited = current[:,received_cols].copy()
                inherited = (received_counts[:,None]*received+NEW_PER_CLASS*inherited)/(received_counts[:,None]+NEW_PER_CLASS)
                shuffled = (OLD_PER_CLASS*received[np.roll(np.arange(10),1)]+NEW_PER_CLASS*current[:,cols])/(OLD_PER_CLASS+NEW_PER_CLASS)
                # Central baseline has same old+new data and same declared feature access;
                # uncompressed sufficient statistic includes the deliberately stale labels.
                centralized = means(x[np.r_[old,new]][:,cols], np.r_[perm[y[old]],y[new]])
                # Equal byte budget raw exemplar baseline: one uint8 pixel/feature, one label byte per record.
                # One example per class fits, with overhead of feature count and index map.
                per_class = (len(note)-1-k)//(10*(k+1))
                assert per_class >= 1
                ex_idx = np.concatenate([old[y[old]==c][:per_class] for c in range(10)])
                ex_payload = np.column_stack((perm[y[ex_idx]], x[ex_idx][:,cols])).astype(np.uint8)
                ex_note = bytes([k]+cols.tolist())+ex_payload.tobytes()
                assert len(ex_note) <= len(note)
                decoded = np.frombuffer(ex_note[1+k:], dtype=np.uint8).reshape(-1,k+1)
                exemplars = means(decoded[:,1:], decoded[:,0])
                exemplar = (per_class*exemplars+NEW_PER_CLASS*current[:,cols])/(per_class+NEW_PER_CLASS)
                rows.append(dict(seed=seed,features=k,swapped_classes=drift,note_bytes=len(note),test_n=len(test),
                    exemplar_count_per_class=per_class,exemplar_bytes=len(ex_note),
                    reset=acc(current[:,cols],cols),notes=acc(inherited,cols),
                    shuffled=acc(shuffled,cols),central=acc(centralized,cols),exemplars=acc(exemplar,cols)))
    summaries=[]
    for k in FEATURES:
        for d in DRIFTS:
            sub=[r for r in rows if r['features']==k and r['swapped_classes']==d]
            delta=np.array([r['notes']-r['reset'] for r in sub]);
            summaries.append(dict(features=k,swapped_classes=d,note_bytes=sub[0]['note_bytes'],
              **{name:float(np.mean([r[name] for r in sub])) for name in ('reset','notes','shuffled','central','exemplars')},
              delta_mean=float(delta.mean()),delta_split_sd=float(delta.std(ddof=1)),delta_split_min=float(delta.min()),delta_split_max=float(delta.max()),positive_splits=int((delta>0).sum())))
    return dict(dataset='sklearn.datasets.load_digits; UCI Optical Recognition of Handwritten Digits test partition',dataset_sha256=hashlib.sha256(np.asarray(x,dtype='<f8').tobytes()+np.asarray(y,dtype='<i8').tobytes()).hexdigest(),n=len(y),runtime={'python':platform.python_version(),'numpy':np.__version__,'sklearn':sklearn.__version__},old_per_class=OLD_PER_CLASS,new_per_class=NEW_PER_CLASS,seed_count=30,summary=summaries,rows=rows)

if __name__=='__main__':
    print(json.dumps(summarize(load_digits()),indent=2,allow_nan=False))
