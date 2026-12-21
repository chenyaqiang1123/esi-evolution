"""Evaluator-only native goal witnesses for the pinned XLand development sample.

No hidden state, successful plan, reset keys, or feasibility labels enter
agent input. A failed bounded search is unknown, never proof of impossibility.
"""
import argparse
from collections import deque, Counter
import json
from pathlib import Path
import hashlib
import numpy as np
from experiments.continuity.xland_audit import (
    load_pinned, choose_worlds, rotate_rules, POLICIES, SEEDS, STEPS,
    ENV_NAME, DATA_REV, DATA_SHA256, DIRECTIONS, WALKABLE, PICKABLE,
    add, sub, in_bounds,
)

MAX_EXPANSIONS = 36
MAX_CANDIDATES = 16
MAX_MACRO = 32


def paths_from(grid, pose):
    paths = {pose: ()}
    q = deque([pose])
    while q:
        y, x, d = q.popleft()
        here = y, x, d
        dst = add((y,x), DIRECTIONS[d])
        options = [(1,(y,x,(d+1)%4)), (2,(y,x,(d-1)%4))]
        if in_bounds(grid,dst) and int(grid[dst][0]) in WALKABLE:
            options.append((0,(*dst,d)))
        for action, nxt in options:
            if nxt not in paths:
                paths[nxt] = paths[here] + (action,)
                q.append(nxt)
    return paths


def tile_positions(grid, tile):
    return [tuple(map(int,p)) for p in np.argwhere(np.all(grid == tile, axis=-1))]


def macros(grid, pos, direction, pocket, goal, rules):
    """Propose bounded sequences via static navigation; native rollout checks
    actual transitions, including rule firing that invalidates static plans.
    """
    p = (*map(int,pos),int(direction))
    paths = paths_from(grid,p)
    pocket = tuple(map(int,pocket))
    held = pocket[0] != 0
    out = []
    def push(priority,path):
        if 0 < len(path) <= MAX_MACRO:
            out.append((priority,len(path),path))
    def face(target, action, pri):
        for d, delta in enumerate(DIRECTIONS):
            origin = sub(target,delta)
            path = paths.get((*origin,d))
            if path is not None:
                push(pri,path+(action,))
    def stand(target, pri):
        # Directional near rules trigger on forward or put-down; use a
        # final forward (including a blocked forward) to invoke the native
        # rule/goal rather than assuming arrival during a turn is enough.
        for pose,path in paths.items():
            origin = pose[:2]
            dst = add(origin,DIRECTIONS[pose[2]])
            actual = dst if in_bounds(grid,dst) and int(grid[dst][0]) in WALKABLE else origin
            if actual == target:
                push(pri,path+(0,))
    def acquire(tile, pri):
        if not held:
            for target in tile_positions(grid,tile):
                if int(grid[target][0]) in PICKABLE:
                    face(target,3,pri)
    def near(tile, offsets, pri):
        for target in tile_positions(grid,tile):
            for delta in offsets:
                stand(sub(target,delta),pri)
    def combine(a,b,offsets,pri):
        # tile b is in offset direction from a. Place either one next
        # to the other, and try an action at an existing matching pair.
        for first, second, ds in ((a,b,offsets),(b,a,tuple((-y,-x) for y,x in offsets))):
            for existing in tile_positions(grid,second):
                for delta in ds:
                    dest = sub(existing,delta)
                    if not in_bounds(grid,dest): continue
                    code = tuple(map(int,grid[dest]))
                    if code == first or (held and pocket == first and code[0] == 1):
                        face(dest,4,pri)
            if not held: acquire(first,pri+1)
    tile_pair_goal = int(goal[0]) in (4,7,8,9,10)
    targets = [tuple(map(int,goal[1:3]))]
    if tile_pair_goal: targets.append(tuple(map(int,goal[3:5])))
    # Assign priorities by backward dependency distance from goal, so
    # absent intermediate tiles are not mistaken for unreachable goals.
    needed = {t:0 for t in targets}
    for _ in range(len(rules)):
        for r in rules:
            c=int(r[0])
            if not c: continue
            pair=3<=c<=7
            product=tuple(map(int,r[5:7] if pair else r[3:5]))
            if product not in needed: continue
            for inp in [tuple(map(int,r[1:3]))]+([tuple(map(int,r[3:5]))] if pair else []):
                needed[inp]=min(needed.get(inp,999),needed[product]+1)
    c=int(goal[0])
    if c==1: acquire(targets[0],0)
    elif c==2:
        for t in tile_positions(grid,targets[0]): stand(t,0)
    elif c==3: near(targets[0],DIRECTIONS,0)
    elif 11<=c<=14: near(targets[0],(DIRECTIONS[c-11],),0)
    elif tile_pair_goal:
        combine(*targets,DIRECTIONS if c==4 else (DIRECTIONS[c-7],),0)
    for r in rules:
        c=int(r[0])
        if not c: continue
        a=tuple(map(int,r[1:3]))
        pair=3<=c<=7
        prod=tuple(map(int,r[5:7] if pair else r[3:5]))
        if prod not in needed: continue
        pri=2+needed[prod]
        if c==1: acquire(a,pri)
        elif c==2: near(a,DIRECTIONS,pri)
        elif 8<=c<=11: near(a,(DIRECTIONS[c-8],),pri)
        elif pair:
            combine(a,tuple(map(int,r[3:5])),DIRECTIONS if c==3 else (DIRECTIONS[c-4],),pri)
    if held:
        # Enable release of an intermediate object. Try nearby floor and
        # accessible floor adjacent to all relevant objects.
        for pose,path in paths.items():
            dest=add(pose[:2],DIRECTIONS[pose[2]])
            if in_bounds(grid,dest) and int(grid[dest][0])==1:
                if len(path)<=3:
                    push(6,path+(4,))
        for t in needed:
            for loc in tile_positions(grid,t):
                for delta in DIRECTIONS:
                    dest=add(loc,delta)
                    if in_bounds(grid,dest) and int(grid[dest][0])==1:
                        face(dest,4,7)
    else:
        for tile in needed: acquire(tile,7)
    # Keep shortest route per identical action sequence, deterministic
    # truncation. Include direct primitive actions as escape proposals.
    for action in range(6): push(9,(action,))
    unique={}
    for pri,n,path in sorted(out):
        unique.setdefault(path,(pri,n))
    # Reserve primitive lanes so a long list of paths cannot starve them.
    nonprimitive=[p for p in unique if len(p)>1][:MAX_CANDIDATES-6]
    return nonprimitive+[(a,) for a in range(6)]


def state_signature(t):
    s=t.state
    # Native step is deterministic and does not consume the key in this
    # pinned environment; earlier identical physical state dominates later.
    return (np.asarray(s.grid).tobytes(),np.asarray(s.agent.position).tobytes(),
            int(s.agent.direction),np.asarray(s.agent.pocket).tobytes())


def score(t, goal, rules):
    # Optimistic progress ranking, not an admissible heuristic or optimality
    # certificate. Reward goal material presence and needed precursor tiles.
    grid=np.asarray(t.state.grid); pos=np.asarray(t.state.agent.position)
    pocket=tuple(map(int,np.asarray(t.state.agent.pocket)))
    c=int(goal[0])
    targets=[tuple(map(int,goal[1:3]))]
    if c in (4,7,8,9,10): targets.append(tuple(map(int,goal[3:5])))
    needed={x:0 for x in targets}
    for _ in range(len(rules)):
        for r in rules:
            k=int(r[0]); pair=3<=k<=7
            if not k: continue
            prod=tuple(map(int,r[5:7] if pair else r[3:5]))
            if prod not in needed: continue
            for v in [tuple(map(int,r[1:3]))]+([tuple(map(int,r[3:5]))] if pair else []):
                needed[v]=min(needed.get(v,999),needed[prod]+1)
    value=0.0
    for tile,depth in needed.items():
        coords=tile_positions(grid,tile)
        distance=min((abs(y-int(pos[0]))+abs(x-int(pos[1])) for y,x in coords),default=16)
        if pocket==tile: distance=0
        if coords or pocket==tile:
            value += (100 if depth==0 else 12/(1+depth)) - distance/(1+depth)
    return value


def native_solver():
    import jax
    import jax.numpy as jnp
    import xminigrid
    from xminigrid.types import RuleSet
    env, params=xminigrid.make(ENV_NAME,max_steps=STEPS)
    def reset(g,r,t,seed):
        p=params.replace(ruleset=RuleSet(goal=g,rules=r,init_tiles=t))
        return env.reset(p,jax.random.key(seed))
    # The timestep contains its own goal/rules; native step accesses those.
    # Params are fixed other than ruleset, whose contents step does not use.
    def rollout(state, actions, length):
        def move(t,x):
            a,i=x
            nxt=jax.lax.cond((i<length)&(~t.last()),lambda:env.step(params,t,a),lambda:t)
            return nxt,None
        return jax.lax.scan(move,state,(actions,jnp.arange(MAX_MACRO)))[0]
    return jax.jit(reset),jax.jit(jax.vmap(rollout,in_axes=(None,0,0))),jax.jit(env.step),params


def witness(initial, goal, rules, batch_rollout, scalar_step, params):
    import jax
    import jax.numpy as jnp
    import heapq
    frontier=[(-score(initial,goal,rules),0,0,initial,())]
    best={state_signature(initial):0}
    serial=0; expansions=0; proposals=0
    while frontier and expansions<MAX_EXPANSIONS:
        _,_,_,t,prefix=heapq.heappop(frontier)
        if best.get(state_signature(t))!=len(prefix): continue
        expansions+=1
        s=t.state
        pp=macros(np.asarray(s.grid),s.agent.position,s.agent.direction,s.agent.pocket,goal,rules)
        pp=[p for p in pp if len(p)+len(prefix)<=STEPS]
        if not pp: continue
        proposals+=len(pp)
        ar=np.zeros((MAX_CANDIDATES,MAX_MACRO),dtype=np.int32)
        lengths=np.zeros(MAX_CANDIDATES,dtype=np.int32)
        for i,p in enumerate(pp): ar[i,:len(p)]=p;lengths[i]=len(p)
        batch=batch_rollout(t,jnp.asarray(ar),jnp.asarray(lengths))
        done,reward,discount,steps=map(np.asarray,(batch.last(),batch.reward,batch.discount,batch.state.step_num))
        for i,p in enumerate(pp):
            if done[i] and reward[i]>0 and discount[i]==0:
                plan=prefix+p[:int(steps[i])-len(prefix)]
                # Independently replay every primitive action from reset
                # using native scalar step and check no postterminal action.
                replay=initial
                for a in plan:
                    if bool(replay.last()): raise AssertionError("postterminal witness action")
                    replay=scalar_step(params,replay,np.int32(a))
                if not (bool(replay.last()) and float(replay.reward)>0 and float(replay.discount)==0 and int(replay.state.step_num)==len(plan)):
                    raise AssertionError("native witness replay failed")
                return plan,expansions,proposals
            if done[i]: continue
            nxt=jax.tree_util.tree_map(lambda x:x[i],batch)
            n=len(prefix)+len(p); key=state_signature(nxt)
            if best.get(key,STEPS+1)<=n: continue
            best[key]=n; serial+=1
            # Rank by progress, with a path-length penalty; all failures
            # count, no guarantee of shortest or exhaustive solution.
            priority=-score(nxt,goal,rules)+0.25*n
            heapq.heappush(frontier,(priority,n,serial,nxt,prefix+p))
    return None,expansions,proposals


def run(data,limit=None):
    _,worlds=choose_worlds(data["rules"])
    if limit is not None: worlds=worlds[:limit]
    reset,batch_step,scalar_step,params=native_solver()
    rows=[]
    for i0 in worlds:
        i=int(i0)
        for seed in SEEDS:
            for arm in POLICIES:
                rule,_=rotate_rules(data["rules"][i],arm,i)
                goal=data["goals"][i]
                init=reset(goal,rule,data["init_tiles"][i],np.uint32(seed))
                plan,expanded,proposed=witness(init,goal,rule,batch_step,scalar_step,params)
                # Store witness length/hash, not the privileged plan.
                rows.append(dict(source_id=i,reset_seed=seed,condition=arm,
                                 witnessed=plan is not None,steps=None if plan is None else len(plan),
                                 plan_sha256=None if plan is None else hashlib.sha256(bytes(plan)).hexdigest(),
                                 expansions=expanded,proposals=proposed))
        print("world",i,"done",len(rows),"success",sum(r["witnessed"] for r in rows),flush=True)
    return dict(mode="privileged_feasibility_not_agent_performance",revision=DATA_REV,data_sha256=DATA_SHA256,
                max_expansions=MAX_EXPANSIONS,max_candidates=MAX_CANDIDATES,max_macro=MAX_MACRO,
                max_steps=STEPS,worlds=len(worlds),rows=rows)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("dataset",type=Path);p.add_argument("--output",type=Path,required=True)
    p.add_argument("--limit",type=int)
    a=p.parse_args()
    if a.limit is not None and not 1<=a.limit<=48: p.error("limit must be 1..48")
    result=run(load_pinned(a.dataset),a.limit)
    a.output.write_text(json.dumps(result,sort_keys=True,separators=(",",":"))+"\n")
    print(Counter(r["condition"] for r in result["rows"] if r["witnessed"]))

if __name__=="__main__": main()
