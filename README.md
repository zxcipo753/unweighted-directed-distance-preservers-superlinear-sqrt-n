# A superlinear lower bound for unweighted directed distance preservers with ⌊√n⌋ pairs

[Qian Peng](https://orcid.org/0009-0009-2486-2485) and [Peiwei Wu](https://orcid.org/0009-0008-3096-1669) · December 31, 2026

Correspondence to [Qian Peng](mailto:qianpeng@student.unimelb.edu.au).

Zenodo preprint, version 1.0.2 · First released December 31, 2026 · [Concept DOI](https://doi.org/10.5281/zenodo.25830057)

[Manuscript](main.pdf) · [LaTeX source](main.tex) · [Verification program](verify.py) · [Citation metadata](CITATION.cff)

## Result

For every sufficiently large integer $n$, we construct a simple directed graph on exactly $n$ vertices with unit arc lengths and exactly $\lfloor\sqrt n\rfloor$ distinct reachable ordered pairs. Every spanning subgraph preserving their distances contains

$$
\Omega\!\left(n\sqrt{\frac{\log\log n}{\log\log\log n}}\right)
$$

arcs. Each demand has a unique shortest path, and those paths cover every arc. Thus the only exact preserver is the graph itself.

At this pair budget, unweighted undirected graphs always admit linear-size preservers. The lower bound rules out the directed analogue of the Bodwin–Vassilevska Williams bound. The largest pair budget guaranteeing linear size in unweighted digraphs remains open.

## Reading the proof

- Sections 2 and 7 give the finite grid construction from [Wu and Peng, Theorem 2 and its proof](https://doi.org/10.5281/zenodo.25852311). An integer gap separates each prescribed sequence of blocks from every competing sequence.
- Sections 3 and 4 implement the transit times with unit arcs. Lattice lines share vertices, and a long chain serves labels differing in one digit. A walk can switch lines in one block at no extra cost by finishing one offset lower.
- Section 5 proves uniqueness. The chain lengths first force the block order. In equation (9) the offsets cancel over the full route, so a shortest walk follows its incoming line in each block. On this fixed list each passage frees a different digit. The final label then determines every exit.
- Section 6 counts vertices, forced arcs and generating demands. For fixed $k$, the square of the generating demand count and the lower bound $NDL$ on the number of block vertices both scale as $L^2$. We choose $L$ by rounding down to an admissible multiple, add isolated vertices and use one-hop demands to reach the exact floor.

## Reproducing the finite checks

Run the following command in this directory with Python 3.8 or later. The program uses only the standard library and requires assertions to be enabled.

~~~sh
python3 -I -B -W error verify.py
~~~

The program enumerates six grid products, tests five lattice blocks and counts small digit histories. For each grid transition, it checks the centered potential inequalities and auxiliary bounds on the height difference across a passage. It also tests the effect of replacing every raw transition by one hop.

In the fully expanded examples, breadth-first search counts shortest paths up to two. In each positive case the program traces the unique paths and checks that their union is the entire arc set.

| Routing example | Vertices | Arcs | Demands | Outcome |
| --- | ---: | ---: | ---: | --- |
| One transition | 512 | 608 | 64 | All unique, all arcs covered |
| Two distinct digit positions | 1,304 | 1,472 | 64 | All unique, all arcs covered |
| Same position used twice | 1,304 | 1,472 | 64 | All tied |
| Five blocks with a longer bypass | 59,186 | 67,608 | 1,512 | All unique, all arcs covered |

A separate test equalizes the passage lengths in the five-block example. It checks the 216 demands on the first list. Of these, 100 save 47 hops and 116 save 48 hops.

These small routing examples use auxiliary tables and exceed the square-root pair budget. The program separately checks integer budget inequalities for $2\le k\le64$ and both endpoints of five rounding intervals at $k=2$. Section 6 proves the general bound for every sufficiently large $n$.

## Formalization in Lean 4

The [companion archive](https://github.com/zxcipo753/unweighted-directed-distance-preservers-superlinear-sqrt-n/releases/download/v1.0.2/unweighted-directed-distance-preservers-lean4-v102.tar.gz) (`unweighted-directed-distance-preservers-lean4-v102.tar.gz`, **8,311,450 bytes**, SHA-256 `9cc023ff844d1dc2e4b8fc4e60059c71bc4d57c292982203e28ffebca24136a3`) contains the Lean 4 proofs of the four numbered results, bound to `main.tex` and `verify.py` in this release.

| Result | Lean declaration | Source file |
| --- | --- | --- |
| Theorem 1, the bound for every sufficiently large order | `DP.main` | `Preserver.lean` |
| Lemma 2, the ordered grid table | `DP.ordered_grid_table` | `Table.lean` |
| Lemma 3, the lattice block | `DP.lattice_block` | `Block.lean` |
| Theorem 4, uniqueness and arc coverage | `DP.unique_and_cover` | `Unique.lean` |

The Lean proof constructs the table, blocks and unit graph. It bounds the square of the generating demand count by $NDL$ and the logarithmic factor by $20k$, which gives $c=1/1120$ in Theorem 1. Section 6 also proves the sharper factor $1/k$ in (11) and the asymptotic equivalence used to invert the threshold.

Save `unweighted-directed-distance-preservers-lean4-v102.tar.gz` in this directory. The archive has a flat layout with its own `README.md` and `LICENSE`. The commands below create an **empty directory** and stop if `lean4` already exists. The integrity check requires Python 3.8 or later and `xz` from XZ Utils.

~~~sh
mkdir lean4 &&
tar -xzf unweighted-directed-distance-preservers-lean4-v102.tar.gz -C lean4 &&
(cd lean4 && shasum -a 256 -c SHA256SUMS && python3 -I -B -W error check_bundle.py && python3 -I -B -O -W error check_bundle.py)
~~~

These commands check the archive's file hashes, compressed proof export and recorded replay results. They do not run a Lean kernel. To repeat the builds, axiom checks and replays with `leanchecker`, `leanchecker-paranoid` and `nanoda_bin`, follow the reproduction instructions in `lean4/README.md`. The archive pins Lean 4.35.0 and its Mathlib dependencies.

## Checking the files and building the paper

Check the distributed files before rebuilding, since a new PDF can contain a different creation timestamp.

~~~sh
shasum -a 256 -c SHA256SUMS.txt
~~~

The paper is self-contained in [main.tex](main.tex), including the figure and bibliography. Build it with [Tectonic](https://tectonic-typesetting.github.io/).

~~~sh
tectonic main.tex
~~~

See the [MIT license](LICENSE).

## AI Disclosure

Qian Peng and Peiwei Wu conceived the research program, formulated the algorithmic framework and proof strategy, reviewed and revised the manuscript and the Lean 4 formalization scope, and take responsibility for the content of the paper. AI assistants (Antigravity and Codex) contributed to proof exploration, Lean 4 formalization, verification scripting, and manuscript drafting.
