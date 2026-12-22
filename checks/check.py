#!/usr/bin/env python3
"""Small independent checks for the three tutorials. Python >=3.10, stdlib only."""
from collections import Counter, deque
from fractions import Fraction as F
from itertools import combinations, permutations, product
from math import isclose, log
from pathlib import Path
from tempfile import TemporaryDirectory
import re
import subprocess
import sys

BASE = Path(__file__).resolve().parent
if not __debug__:
    raise RuntimeError("Please run without -O. The checks use assert.")


def geometry():
    # Volume I. The 32 propositions are bit masks on five worlds.
    def mass(a):
        return F(a.bit_count(), 5)
    def dist(a,b):
        return mass(a ^ b)
    for a,b,c in product(range(32), repeat=3):
        between = (a & c) & ~b == 0 and b & ~(a | c) == 0
        assert (dist(a,b)+dist(b,c) == dist(a,c)) == between
        assert (mass(a)+dist(a,b)-mass(b))/2 == mass(a & ~b)
    # Two boundary paths in figure 1. The skewed coordinates are (xi, y).
    def image(p, r):
        y = 3 + p + r
        return -1 - p + F(y, 2), y
    assert [image(p, r) for p, r in [(0, 0), (1, 0), (1, 1), (0, 1)]] == [
        (F(1, 2), 3), (0, 4), (F(1, 2), 5), (1, 4)]
    for u,t,f in [(1,1,1),(3,1,1),(F(3,5),F(1,5),F(1,5))]:
        u,t,f=map(F,(u,t,f))
        ratio=(u+t)*(u+f)/(u*(u+t+f))
        assert ratio==1+t*f/(u*(u+t+f))
        # Independent quadrature after integrating out r (composite Simpson rule).
        m=200
        def g(p):
            return 1/(u+p)-1/(u+p+f)
        val=t/(3*m)*sum((1 if i in (0,m) else 2 if i%2==0 else 4)*g(t*i/m)
                        for i in range(m+1))
        assert isclose(float(val),log(ratio),abs_tol=3e-10,rel_tol=0)
        print(f'Area: masses {u},{t},{f} -> log({ratio})')
    print('Boolean interval and error identities: 32^3 triples OK')


def repeated_reading():
    # Volume I, §8. In z = tau/sqrt(2), J is -1/(2z) and T is z+1.
    def j(x, y):
        den = 2*(x*x + y*y)
        return -x/den, y/den

    start = j(F(-1, 2), F(1, 2))
    x, y = start
    readings = []
    for _ in range(4):
        readings.append(-x/y)
        x, y = j(x + 1, y)
    assert (x, y) == start and readings == [-1, 3, 7, 3]

    # Move the centre to zero; rotate the first neighbour onto the positive axis.
    center = complex(-0.5, 0.5)
    def disk(w):
        return (w-center)/(w-center.conjugate())
    phase = disk(complex(*start)) / abs(disk(complex(*start)))
    ring = set()
    w = complex(*start)
    for i in range(4):
        z = disk(w) / phase
        assert abs(z - (-1j)**i/2**0.5) < 1e-12
        for unit in (1, 1j, -1j):
            # Three further neighbours after translating this vertex to the origin.
            local = unit * z
            child = (z + local) / (1 + z.conjugate()*local)
            assert abs(z) < abs(child) < 1
            ring.add((round(child.real, 6), round(child.imag, 6)))
        w = -1/(2*(w+1))
    assert len(ring) == 12 and (0.848528, 0.282843) in ring

    def point(i):
        a, b, c = (readings[(i+t) % 4] for t in range(3))
        return (a+c)/2, (c-b)/2, (a-b)/2

    u, v = point(1), point(3)
    assert (u, v) == ((3, -2, -2), (3, 2, 2))
    assert u[0]*v[0] - u[1]*v[1] - u[2]*v[2] == 17
    print("Two readings of 3: distinct Lorentz points, pairing 17")


def grid(n,h,k):
    # Smith coordinates are unnecessary. adj([u v]) * x modulo det([u v])
    # has exactly the period lattice as kernel. A BFS gives the true distances.
    det=n*n-(n-h)*(n-k)
    def key(i,j):
        return ((n*i+(n-h)*j)%det,((n-k)*i+n*j)%det)
    todo=deque([key(0,0)])
    distance={key(0,0):0}
    while todo:
        a,b=todo.popleft()
        for x,y in [key(1,0),key(0,1)]:
            new=((a+x)%det,(b+y)%det)
            if new not in distance:
                distance[new]=distance[(a,b)]+1
                todo.append(new)
    assert len(distance)==det
    result={}
    for i,j in product(range(n),repeat=2):
        excess=i+j-distance[key(i,j)]
        assert (excess==0)==(i<h or j<k)
        assert excess==(h+k)*min(i//h,j//k)
        result[i,j]=excess
    return result


def grids_and_marks():
    total=0
    for n in range(2,9):
        for h,k in product(range(1,n),repeat=2):
            grid(n,h,k)
            total+=1
    print(f'Quotient grids: {total} pairs of nonconstant counts, 2 <= n <= 8, all cells OK')
    excess=grid(5,3,2)
    for name,B in [('Q',set('be')),('P',set('ce'))]:
        A=set('ce')
        order_i=sorted('abcde',key=lambda w:w in A)
        order_j=sorted('abcde',key=lambda w:w not in B)
        ds=[excess[order_i.index(w),order_j.index(w)] for w in 'abcde']
        assert F(sum(x>0 for x in ds),5)==F(sum(ds),25)==F(len(A-B),5)
        assert sum(v==0 for v in excess.values())==19
        print(f'P -> {name}: 19 satisfying pairs, marked excesses {ds}, error {F(sum(ds),25)}')


def witnesses():
    # One world, P and membership true, R false. Existential is the identity.
    def imp(p,q):
        return (not p) or q
    Cn=P=True
    R=False
    Bn=imp(Cn,R)
    B0=imp(P,R)
    assert imp(Bn,B0) and not imp(imp(Bn,R),B0)
    print('Quantifier appendix: Phi_tr true, extra implication false')
    # involutions and rotations of a triangle act on vertices and orientations
    fixed=[]
    for perm in permutations(range(3)):
        inv=sum(perm[i]>perm[j] for i,j in combinations(range(3),2))
        fixed.append({i for i in range(3) if perm[i]==i}|({3,4} if inv%2==0 else set()))
    assert sorted(map(len,fixed))==[1,1,1,2,2,5] and not set.intersection(*fixed)
    print('S3: fixed-point counts on 3+2 candidates',sorted(map(len,fixed)))
    # Affine shear example in volume III uses three bits (F2^3).
    V=set(product(range(2),repeat=3))
    H={(0,0,0),(0,0,1)}
    K={(0,0,0),(1,0,1)}
    e2K={(0,1,0),(1,1,1)}
    def g(t):
        a,b,c=t
        return (a^b,b,c^1)
    assert H & K == {(0,0,0)} and H.isdisjoint(e2K)
    assert {g(v) for v in H}==H and {g(v) for v in e2K}==e2K
    assert not any(g(v)==v for v in V)
    print('F2^3: a fixed inconsistent pair without any fixed world confirmed')


def metamath():
    # Only valid inputs are committed. Mutate them in an isolated directory.
    data = {p.stem: p.read_text(encoding="utf-8") for p in (BASE / "cases").glob("*.mm")}
    wnew, mp, dv = (data[name] for name in ("wnew", "mp", "dv"))
    source = (BASE.parent / "metamath-and-practice.tex").read_text(encoding="utf-8")
    assert wnew.strip() in source
    assert "wp wq wp w2 w2" in source and "wq wp maj2 min2 mp" in source
    assert dv.count("$d x y $.") == 1

    def verify(path, text, failure=None):
        path.write_text(text, encoding="utf-8")
        result = subprocess.run(
            [sys.executable, "-I", str(BASE / "vendor/mmverify.py"),
             str(path), "-v", "4"], cwd=path.parent, capture_output=True,
            text=True, timeout=15)
        expected = failure or "Correct proof!"
        assert (result.returncode == 0) == (failure is None), result
        assert expected in result.stderr, result
        print(f"mmverify {path.name}: {expected}")

    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        for name, text in sorted(data.items()):
            verify(root / f"{name}.mm", text)
        verify(root / "wrong.mm", wnew.replace("wq wp wq", "wp wq wp"),
               "does not match proved")
        verify(root / "wrong-mp.mm", mp.replace("wq wp maj2", "wp wq maj2"),
               "essential hypothesis")
        verify(root / "nodv.mm", dv.replace("$d x y $.", ""),
               "Disjoint variable violation")
        verify(root / "overlap.mm", dv.replace("x -> y", "x -> x").replace("wx wy", "wx wx"),
               "Disjoint variable violation")

    def imp(p, q):
        return (not p) or q

    for x, y in product((0, 1), repeat=2):
        assert imp(y, imp(x, y)) and imp(x, imp(y, x))


def lattice_and_directions():
    for n in range(2, 9):
        for h, k in product(range(1, n), repeat=2):
            det = n*n - (n-h)*(n-k)

            def in_lattice(i, j):
                return (n*i+(n-h)*j) % det == ((n-k)*i+n*j) % det == 0

            rotated = [(-j, i+j) for i, j in ((n, k-n), (h-n, n))]
            assert all(in_lattice(*xy) for xy in rotated) == (h+k == n)
            if h+k == n:
                returns = [(i, m-i) for m in range(1, n+1)
                           for i in range(m+1) if in_lattice(i, m-i)]
                assert returns == [(h, k)]
    print("Rotation and shortest returns: 2 <= n <= 8 OK")

    # Encode infinity by p. Check (11.6) and enumerate both permutation groups.
    for p in (5, 7, 11, 13):
        points = range(p+1)
        triangle = frozenset((p, 0, p-1))

        def shift(x, k):
            return p if x == p else (x+k) % p

        def j(x):
            return p-x if x in (0, p) else -pow(2*x, -1, p) % p

        def r(x):
            if x == p:
                return 0
            return p if x == p-1 else -pow(x+1, -1, p) % p

        if p == 5:
            assert [r(x) for x in (p, 0, 4, 1, 2, 3)] == [0, 4, p, 2, 3, 1]
            assert r(3) == 1 and {shift(3, 1), shift(3, -1), j(3)} == {2, 4}
            assert shift(shift(3, -1), -1) == 1
        assert all(r(x) == shift(j(shift(j(x), (p-1)//2)), -1) for x in points)
        generators = [tuple(shift(x, 1) for x in points), tuple(map(r, points))]
        for group in ("PSL", "PGL"):
            if group == "PGL":
                a = next(y for y in range(2, p) if pow(y, (p-1)//2, p) == p-1)
                generators.append(tuple(a*x % p for x in range(p)) + (p,))
            elements = {tuple(points)}
            todo = list(elements)
            while todo:
                g = todo.pop()
                for gen in generators:
                    new = tuple(gen[x] for x in g)
                    if new not in elements:
                        elements.add(new)
                        todo.append(new)
            size = (p**3-p) // (2 if group == "PSL" else 1)
            assert len(elements) == size
            orbit = {frozenset(g[x] for x in triangle) for g in elements}
            stab = 6 if group == "PGL" or p % 4 == 1 else 3
            assert len(orbit) * stab == size
            if p == 11:
                assert len(orbit) == 220
                transform = tuple(shift(j(shift(j(x), 1)), -1) for x in points)
                assert [transform.index(j(transform[x])) for x in (p, 0, p-1)] == [p, p-1, 0]
    print("Projective direction checks: p = 5, 7, 11, 13 OK")


def second_reading():
    # I §§8–10. Compare two heights, identify a marked cell and cycle directions.
    assert [F(-x, y) for x, y in [(0, 1), (0, 2)]] == [0, 0]
    # After translating by sqrt(2), compare the coefficients of sqrt(2).
    assert [F(-1, y) for y in (1, 2)] == [-1, F(-1, 2)]
    assert grid(2, 1, 1) == {(0, 0): 0, (0, 1): 0, (1, 0): 0, (1, 1): 2}
    directions = [(1, 0)]
    for _ in range(3):
        h, k = directions[-1]
        directions.append((-k % 2, (h + k) % 2))
    assert directions == [(1, 0), (0, 1), (1, 1), (1, 0)]

    word = "ELJ"
    for count, expected in enumerate(["LJE", "JEL", "ELJ"], 1):
        word = word.translate(str.maketrans("ELJ", "LJE"))
        assert word == expected
        assert ((360 - 5*60) * count % 180 == 0) == (word == "ELJ")

    # III §§6–7. Exhaust all 2^4 choices of the middle even addend.
    A = range(4)
    costs, symmetric = [], []
    residuals = set()
    for y in product((0, 2), repeat=4):
        last = tuple(-(x+y[x]) % 4 for x in A)
        residuals.update(last)
        costs.append(len(set(last)))
        if all(y[-x % 4] == -y[x] % 4 for x in A):
            symmetric.append(len(set(last)))
        if y == (0, 0, 2, 2):
            assert last == (0, 3, 0, 3)
    assert (min(costs), min(symmetric), len(residuals)) == (2, 3, 4)

    # III §§8–10. Characters of the parity quotient, complements and formal inputs.
    assert {j for j in A if all(j*x % 4 == j*(x+2) % 4 for x in A)} == {0, 2}
    assert all((odd + odd) % 4 not in {0, odd} for odd in (1, 3))
    # On two bits, addition is XOR. There is a unique decomposition in N + H.
    assert Counter(n ^ h for n in (0, 2) for h in (0, 1)) == Counter(A)
    def report(pair):
        return pair[1]
    for pair in product((0, 1), repeat=2):
        if pair[0] == pair[1]:
            assert report(pair) == pair[0]
        for t in A:
            moved = tuple((x+t) % 2 for x in pair)
            assert report(moved) == (report(pair)+t) % 2
    print("Second reading: two heights, 2x2 grid, direction cycle, mod 4 widths 2/3/4 OK")


def formula_checks():
    # Selected inputs to the independent calculations below. This only guards
    # against transcription changes. It is not a general TeX parser.
    for name, snippets in [
        ("finite-logic-to-aeg", [
            r"\log\frac{(u+t)(u+f)}{u(u+t+f)}", r"\log(16/15)", r"\log(4/3)",
            r"(i,j)\in D \iff i<h\ \text{或}\ j<k",
            r"e(A,B)=\frac{\#\{w:\delta_w>0\}}{n}",
            r"UJ_{\rm hyp}\eps &(3,7,3)&(3,-2,-2)", r"U^3J_{\rm hyp}\eps &(3,-1,3)&(3,2,2)",
            r"(2,-1),(-1,2)", r"R_E(3)=-1/4=1",
            r"R_E=T^{-1}J_pT^{(p-1)/2}J_p"]),
        ("metamath-and-practice", [
            r"\Phi_{\rm tr}&=EB_n\to B_0", r"B_n&=C_n\to R",
            r"H(s)=44,675-45s_1-132s_2-47s_3-41s_4-50s_5",
            r"5.62\%。这说明", "总工作量大幅减少",
            r"H_0&=44,675-M_0-50\ell-10ab(1-\ell)",
            r"H_1&=42,263-M_1-132\ell-b(11+17n)",
            r"M_0=45u+132v+47w+41r", r"M_1=27u+132v+47w+91r",
            r"H_0=44{,}675-10ab", r"44{,}625",
            r"H(\mathrm{flt3})=9+\max\{D,U,X\}"]),
        ("proof-width", [
            r"(R_k)=(1,b,n,1,1)", r"(U_k)=(1,b,n,2,1)",
            r"b=\binom n2", r"C_{\mathrm{all}}=2+b+2n",
            r"[P^{\times}_m:F^{\times}_k]=\prod_{i\le k}[H_i:H_i\cap F^{\times}_i]",
            r"R_2^{\mathrm{world}}=p^2", r"\Delta_2=p", r"D_2=p",
            r"G_k^{\mathrm{conf}}", r"G_{k+1}^{\mathrm{conf}}", r"w_2=2,\ R_2=4",
            r"\pi\circ s=\mathrm{id}", r"O_k=D_k=E^{\rm aff}_k=W_k"])]:
        source = (BASE.parent / (name + ".tex")).read_text(encoding="utf-8")
        # In TeX, a bare % silently removes everything to the end of the line.
        for n, line in enumerate(source.splitlines(), 1):
            if not line.lstrip().startswith("%"):
                assert not re.search(r"\d\s*%", line), (name, n, "escape a printed percent")
        if name == "proof-width":
            assert r"\mathsf D_" not in source
        for fragment in snippets:
            assert fragment in source, (name, fragment)

    # Check the printed ledger, not the historic set.mm rewrites.
    src = (BASE.parent / "metamath-and-practice.tex").read_text(encoding="utf-8")
    rows = [line.split("&") for line in src.splitlines() if re.match(r"38[345](?:（.*?）)? &", line)]
    assert [line[0][:3] for line in rows] == ["383", "384", "385"]
    for _, *columns in rows:
        x, y, z, total = [int(v.rstrip("\\").replace(",", "")) for v in columns]
        assert x + y + z == total == 48614 + 2 + 3 + 2
    assert 42557 + 6057 == 48614
    print("Baseline counts: 48,614 + 2 + 3 + 2 = 48,621 in each of the three printed rows")

    assert round(100*(45771-43200)/45771, 2) == 5.62
    for u, v in product(range(-3, 4), repeat=2):
        a = complex(u, v*3**0.5)
        b = complex(u, -v*3**0.5)
        assert a.conjugate() == b
        assert isclose((a*b).real, u*u + 3*v*v)
    for a, b, h in [(0, 0, 44675), (1, 0, 44675), (0, 1, 44675), (1, 1, 44665)]:
        assert 9 + max(44616, 44666-50*b, 44666-10*a) == h
    print("Selected TeX formulas, conjugacy and four critical paths OK")



def heights():
    # Arithmetic checks on the two printed functions only, NOT set.mm replay.
    a={44675-45*u-132*v-47*w-41*r-50*l for u,v,w,r,l in product(range(2),repeat=5)}
    assert (len(a),min(a),max(a))==(32,44360,44675)
    b=Counter()
    for u,v,w,r,l,n,x,y,c in product(range(2),repeat=9):
        h0=44675-(45*u+132*v+47*w+41*r)-50*l-10*x*y*(1-l)
        h1=42263-(27*u+132*v+47*w+91*r)-132*l-y*(11+17*n)
        if not any((u, v, w, r, n, c)):
            assert h0 == (44625 if l else 9 + max(44666-10*x, 44666-50*y))
        h=h1 if c else h0
        b[h]+=1
        assert (h==41806)==all((u,v,w,r,l,n,y,c))
    assert (len(b),min(b),b[min(b)])==(115,41806,2)
    print('Heights (7.6): 32 distinct, min 44360. (8.5): 512 inputs, 115 distinct, min 41806 twice')


def replay():
    # n=3, trivial group. Record all 24 terminal words (pair,bit,reply,last bit).
    pairs=list(combinations(range(3),2))
    incidences=[(p,b) for p in pairs for b in (0,1)]
    words=[(p,b,y,z) for p,b in incidences for y in ('*',p[b]) for z in (0,1)]
    residual=[]
    for k in range(5):
        languages={w[:k]:set() for w in words}
        for w in words:
            languages[w[:k]].add(w[k:])
        residual.append(len({frozenset(x) for x in languages.values()}))
    assert residual==[1,3,3,1,1]
    # Both ends of a pair may be given '*' with distinct last outputs.
    # So a proper colouring of the six '*' incidences is necessary. Retaining
    # the same colour also on the named reply suffices: every task visits at
    # most one pair, and its two different ends then have distinct colours.
    best={}
    for cap in range(1,4):
        for colors in product(range(cap),repeat=len(incidences)):
            if any(colors[i]==colors[i+1] for i in (0,2,4)):
                continue
            u=len({(p[b],c) for (p,b),c in zip(incidences,colors)})
            best[cap]=min(best.get(cap,100),u)
    assert best=={2:4,3:3}
    min_u=min(best.values())
    min_v=min(best)
    U=[1,len(pairs),min_u,min_v,1]
    cost=2+len(pairs)+min(u+v for v,u in best.items())
    assert sum(U)==10 and cost==11
    print(f'Replay n=3: R={residual}, U={U}, (budget v: min u)={best}, cost={cost}')


def subgroup_example():
    S=set(permutations(range(3)))
    one=(0,1,2)
    a,b=(1,0,2),(0,2,1)
    A={one,(1,2,0),(2,0,1)}
    def mul(g,h):
        return tuple(g[i] for i in h)
    def sets(gs,hs):
        return {mul(g,h) for g in gs for h in hs}
    H=[{a,one},A,{b,one},S]
    def interval(i,k):
        result={one}
        for group in H[i:k]:
            result=sets(result,group)
        return result
    accepted=[w for w in product(*H) if mul(mul(mul(*w[:2]),w[2]),w[3])==one]
    res=[]
    for k in range(5):
        p=interval(0,k)
        f=interval(k,4)
        assert len(p & f)==F(len(p)*len(f),len(S))
        languages={w[:k]:set() for w in accepted}
        for w in accepted:
            languages[w[:k]].add(w[k:])
        res.append(len({frozenset(x) for x in languages.values()}))
        assert res[-1]==len(p & f)
    # Check all 3^2 policies for the first choice; the final reply is forced.
    profiles=[]
    for y0,y1 in product(A,repeat=2):
        words=[w for w in accepted if w[1]==(y0 if w[0]==one else y1)]
        assert len(words)==4
        profiles.append(tuple(len({w[k:] for w in words}) if k==3 else
                              len({frozenset(v[k:] for v in words if v[:k]==w[:k]) for w in words})
                              for k in range(5)))
    opt=tuple(map(min,zip(*profiles)))
    assert opt==(1,2,2,2,1) and opt in profiles and res==[1,2,6,6,1]
    assert len(interval(1,4))==6
    print(f'S3 product: optimum {opt}, residuals {res}, |F1|=6 vs empty product 1')


def profile_pair():
    # Two-step games on the free cyclic orbit, with or without a fixed extra reply.
    n=3
    for star in (True,False):
        menus=[{a,-1} if star else {a} for a in range(n)]
        rot=lambda b: -1 if b==-1 else (b+1)%n
        policies=[q for q in product(*menus) if all(q[(a+1)%n]==rot(q[a]) for a in range(n))]
        R=len(set(map(frozenset,menus)))
        # Distinct suffixes already force all three history classes, so the
        # identity encoding attains the same minimum for B and U at this cut.
        assert R==n and tuple(range(n)) in policies
        E=min(len(set(q)) for q in policies)
        assert E==(1 if star else n)
        print(f'C3: fixed option={star}, middle (R,B,U,E)={(R,R,R,E)}, cost={E+2}')


def report_or_defer(n, m):
    profiles=[]
    for choices in product([False,True],repeat=n):
        # a ranges from 1 to n. If deferred, the last answer is b, otherwise 0.
        words=[(a,'*' if d else a,b,b if d else 0) for a,d in enumerate(choices,1)
               for b in range(1,m+1)]
        profiles.append(tuple(len({frozenset(v[k:] for v in words if v[:k]==w[:k])
                                   for w in words}) for k in range(5)))
    assert profiles[0] == (1, n, 1, 1, 1) and profiles[-1] == (1, 1, 1, m, 1)
    assert tuple(map(min, zip(*profiles))) == (1, 1, 1, 1, 1)
    assert min(map(sum, profiles)) == 4 + min(n, m)
    print(f'Report or defer ({n},{m}): {len(profiles)} policies, separate sum 5, joint minimum {min(map(sum, profiles))}')


def paper_slip():
    # Volume III, §8.2. Count actual continuations, not just partial sums.
    def residual_count(words):
        suffixes = {}
        for word in words:
            suffixes.setdefault(word[:2], set()).add(word[2:])
        return len({frozenset(group) for group in suffixes.values()})

    for p in (2, 3, 5):
        values = range(p)
        worlds = set(product(values, repeat=2))
        words = {(x, y, x, y) for x, y in worlds}
        assert residual_count(words) == p*p
        # For any fixed third read, different reports need different states.
        assert all({w[3] for w in words if w[2] == x} == set(values) for x in values)
        assert all(w[1] == w[3] for w in words)  # storing y suffices

        # Represent a character by the numerator coefficients modulo p.
        def readable(a, b, axis):
            seen = {}
            for x, y in worlds:
                key = (x, y)[axis]
                test = (a*x + b*y) % p
                if seen.setdefault(key, test) != test:
                    return False
            return True

        X, Y = ({u for u in worlds if readable(*u, axis)} for axis in (0, 1))
        assert X == {(a, 0) for a in values} and Y == {(0, b) for b in values}
        # Reverse steps 4,3 | 2,1. Enumerate all words first, then choose z3.
        legal = {word for word in product(Y, X, Y, X)
                 if all(sum(axis) % p == 0 for axis in zip(*word))}
        assert residual_count(legal) == p*p
        assert all(u4[1] == -z2[1] % p for u4, z3, z2, z1 in legal)
        # Every possible z3 leaves exactly the same obligation in y.
        for u4, z3 in product(Y, X):
            assert {w[2] for w in legal if w[:2] == (u4, z3)} == {(0, -u4[1] % p)}
        strategy = {((0, b), (0, 0), (0, -b % p), (0, 0)) for b in values}
        assert strategy <= legal and residual_count(strategy) == p
        print(f"Paper slip mod {p}: forward/reverse residuals {p*p}, answer/strategy {p}")


if __name__=='__main__':
    formula_checks()
    geometry()
    repeated_reading()
    lattice_and_directions()
    grids_and_marks()
    witnesses()
    metamath()
    heights()
    replay()
    second_reading()
    subgroup_example()
    profile_pair()
    report_or_defer(2, 3)
    report_or_defer(5, 3)
    paper_slip()
    print('All example checks passed.')
