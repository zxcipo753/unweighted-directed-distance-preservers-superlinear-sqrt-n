# A superlinear lower bound for unweighted directed distance preservers with ⌊√n⌋ pairs

[Qian Peng](https://orcid.org/0009-0009-2486-2485) and [Peiwei Wu](https://orcid.org/0009-0008-3096-1669) · December 31, 2026

Correspondence to [Qian Peng](mailto:qianpeng@student.unimelb.edu.au).

[Read the paper](main.pdf) · [LaTeX source](main.tex) · [Verification program](verify.py) · [Citation metadata](CITATION.cff)

## Result

For every sufficiently large integer $n$, we construct a simple directed graph on exactly $n$ vertices with unit arc lengths and exactly $\lfloor\sqrt n\rfloor$ distinct reachable ordered pairs. Every spanning subgraph preserving their distances contains

$$
\Omega\!\left(n\sqrt{\frac{\log\log n}{\log\log\log n}}\right)
$$

arcs. Each demand has a unique shortest path, and those paths cover every arc. Thus the only exact preserver is the graph itself.

At this pair budget, unweighted undirected graphs always admit linear-size preservers. The lower bound rules out the directed analogue of the Bodwin–Vassilevska Williams bound. The largest pair budget guaranteeing linear size in unweighted digraphs remains open.

## Reading the proof

- Sections 2 and 7 state and prove the finite ordered grid construction from [Wu and Peng, Theorem 2](https://github.com/zxcipo753/weighted-directed-distance-preservers-superlinear-sqrt-n). An integer gap separates each prescribed sequence of blocks from every competing sequence.
- Sections 3 and 4 implement those transit times with unit arcs. The lattice lines share vertices, and each long chain serves a class of labels differing in one digit.
- Section 5 proves uniqueness. Equation (9) sums the directional losses across all visits. A switch that costs no extra hop in a single block cannot tie over the full route. The endpoint then fixes every digit choice.
- Section 6 counts vertices, forced arcs and generating demands. It rounds the line length to a permitted multiple, adds isolated vertices, and uses one-hop demands to reach the exact floor.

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

These small routing examples use auxiliary tables and exceed the square-root pair budget. The program separately checks integer budget inequalities for $2\le k\le64$ and both endpoints of five rounding intervals at $k=2$. The proof for arbitrary parameters and all sufficiently large orders is analytic.

## Formalization in Lean 4

The companion archive `unweighted-directed-distance-preservers-lean4-v101.tar.gz` formalizes all four numbered results in the paper: Theorem 1 (`DP.main`), Lemma 2 (`DP.ordered_grid_table`), Lemma 3 (`DP.lattice_block`), and Theorem 4 (`DP.unique_and_cover`).

Because the archive uses a flat directory layout containing its own `README.md` and `LICENSE`, unpack it into a dedicated subdirectory to avoid overwriting files in this repository:

~~~sh
mkdir -p lean4 && tar -xzf unweighted-directed-distance-preservers-lean4-v101.tar.gz -C lean4
(cd lean4 && shasum -a 256 -c SHA256SUMS && python3 -IB -W error check_bundle.py)
~~~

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
