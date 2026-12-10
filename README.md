# Undecidability of the spectral gap survives every small iid random disorder in three dimensions

Seth Douglas and Nidhal Mghirbi. Preprint, version 1.0.0, December 2026. [Archive DOI](https://doi.org/10.5281/zenodo.25026450) (all versions); version 1.0.0: [10.5281/zenodo.25026451](https://doi.org/10.5281/zenodo.25026451).

## Abstract

Undecidability of the spectral gap is known for interactions whose couplings are specified exactly, while the couplings of a real material vary from site to site in ways no one knows. Does the undecidability survive such errors? We show that it does in three dimensions, for every law of independent errors in one fixed ball. There are a computable family of translation-invariant rational interactions on open cubic boxes, with fixed site space and range, and a radius r>0 with the following property. Add at every position an independent Hermitian table of norm at most r, drawn from any one law: point masses, singular laws and laws without a computable description are all allowed. Almost surely, no algorithm separates the gapped members of the family from the gapless ones, and a single algorithm that knows neither the law nor the sample recovers the halting set from any claimed separator. The principle is that hardness becomes immune to unknown disorder when the material encodes it in ratios of its own responses. The interaction computes its own addresses and a data fraction whose limit is a halting real; the disorder may move four calibrated transition thresholds in an unknown way, and a cross-ratio of their slopes at a common crossing still returns that real. For a negative preferred sign, three families of gauge planes confine one charge to each finite diagonal of the bare table; in the dressed, disordered system this turns the calibrated sign into opposite spectral promises. The site space has 2^(2^52) qubits; the radius is a dyadic number whose existence we prove, and our proposed value for it, conditional on a coefficient audit, is extremely small; the setting is zero temperature on open boxes, and two dimensions remain open.

## Results

- **Theorem A.** There are a computable family h(n), n ∈ ℕ, of rational side-33 tables with ‖h(n)‖ ≤ 1 on the site space of 2^(2^52) qubits, and a dyadic radius r > 0, with the following property. Let μ be any Borel probability law on 𝒯_r, the closed ball of radius r of side-33 Hermitian tables in operator norm, and let v be one field of independent copies of μ, one at every box anchor, used for all indices and all open cubes through the sums H_L(n, v) = Σ_{x ∈ A_L} (h(n) + v_x)_x. With probability one for this μ, on a single event for all indices, the sets G(v) and ℒ(v) of open three-dimensional cubes are computably inseparable. One oracle Turing machine, fixed before μ, computes the halting set from every separator of G(v) and ℒ(v), using only the separator's replies and fixed constants. Here G(v) and ℒ(v) are the sets of indices n for which the sequence H_L(n, v) is gapped, respectively gapless, in the sense of the two promises of Cubitt, Pérez-García and Wolf.
- **Corollary 2.1.** For the family and the radius r of Theorem A and every side-33 table V with ‖V‖ ≤ r, the gapped and gapless index sets of h(n) + V on open three-dimensional cubes are computably inseparable.
- **Theorem 2.2.** The indices of Theorem A enumerate, by a computable bijection, the tuples (m, ϖ, β) with a mode m ∈ {00, 01, 10, 11} and rationals |ϖ| ≤ 4w_0, |β| ≤ w_0, where w_0 > 0 is a fixed dyadic number, the index window, whose existence is proved in Lemma 10.2. Put α(00) = 0, α(01) = 1, α(10) = 1/2, α(11) = Ω, where Ω = 1/4 + Σ_{e ≥ 0} 4^(−(e+2)) 1{program e halts} is the halting real. For every Borel probability law μ on 𝒯_r there are C² functions Θ_α : [−w_0, w_0] → (−2w_0, 2w_0), α ∈ {0, 1, 1/2, Ω}, depending only on μ, such that the following hold. (1) Almost surely, on one event for all indices: if ϖ < Θ_{α(m)}(β) the index satisfies the gapped promise, with E_0(L) eventually simple and E_1(L) − E_0(L) ≥ λ/4096; if ϖ > Θ_{α(m)}(β) it satisfies the gapless promise with c = λ/1024, so that the spectrum is asymptotically dense in [E_0(L), E_0(L) + λ/1024] above the actual ground energy. At ϖ = Θ_{α(m)}(β) no promise is asserted. (2) The four curves pass through one point (β_*, ϖ_*), (Θ_0 − Θ_1)′ ≥ 1/2 and |Θ_α″| ≤ C_curv, for a fixed integer C_curv independent of μ. With z_α = −Θ_α′(β_*) there are a_0, a_1 > 0, depending on μ, with (z_α − z_0)/(z_1 − z_α) = (α/(1 − α))·(a_1/a_0) for 0 < α < 1, and Ω = w/(1 + w), where w = [(z_Ω − z_0)/(z_1 − z_Ω)] / [(z_{1/2} − z_0)/(z_1 − z_{1/2})]. (3) For the point mass at 0, Θ_α(β) = −αβ; at β = 0 and a rational ϖ < 0, on every sufficiently large cube the ground state is simple on the whole physical Hilbert space, with gap at least λ·2^(−10). Here λ is the common normalization of Table 2.

The undecidability theorems for exact interactions, by Cubitt, Pérez-García and Wolf and by Bausch, Cubitt, Lucia and Pérez-García, concern square lattices and chains. Bausch, Cubitt and Watson give uncomputability of phase diagrams along a scalar parameter, and Purcell, Li and Cubitt give a transition at an uncomputable left-c.e. real approximated by bounded computations; here the encoded real is recovered from four calibrated slopes instead. Castilla-Castellano and Lucia describe the sensitivity of the one-dimensional family to weak common perturbations. In our earlier three-dimensional paper, version 3.0.1 of *Undecidability of the spectral gap survives every small translation-invariant perturbation of the same range in three dimensions*, one family keeps an undecidable gap problem under every small common translation-invariant perturbation of its range, and iid scalar occupation energies are treated there; the present paper uses the stability machinery of version 3.0.1 by citation. Version 2.1.0 of the same paper proved the every-law statement in dimension 90 (its Theorem E); the present paper supersedes that theorem with d = 3 and new mechanisms. Rare-region filling of spectra by favourable configurations is standard for random operators (Kirsch; Aizenman and Warzel). Imry and Ma, Aizenman and Wehr, and Aizenman, Greenblatt and Lebowitz describe how random conjugate fields round first-order transitions in low dimensions, under their own hypotheses on the order parameter and the field; these are related phenomena rather than results that apply here.

## Scope

- The site space of 2^(2^52) qubits and the range 33 are explicit; they have not been optimized.
- The radius r is proved to exist, uniformly in the law (Lemma 10.2). The value r = λ·2^(−4X_win) proposed for it in Table 2 is extremely small, and it is conditional on a coefficient audit (Remark 10.3).
- The statements concern ground-state spectra of open cubes at zero temperature. On the gapless side the dense levels come from rare favourable diagonals of fixed length; no transport and no extended states are asserted. The two-dimensional question remains open.

## Archive contents

- `paper/main.pdf` is the manuscript. `paper/` also contains its LaTeX sources, both forms of the abstract, the portable builder and a plain-text description.
- `supplement/` is the folder of Appendices A and B: the six instruction tables, the stencil table `stencils.json`, the structured source of the macro procedures and a `README.txt`. Its subfolder `supplement/programs/` contains the programs of Appendix B and the expected output of `verify_tables.py`. Table 8 of the paper gives the SHA-256 digests of the twelve files other than `README.txt`.
- From the archive root, verify all entries in `SHA256SUMS` with `sha256sum -c SHA256SUMS`.

## Build the paper

From `paper/`, with Python 3.9 or later and pdfLaTeX installed, run

```sh
python build.py
```

The script builds in a fresh temporary directory, rejects final warnings and box defects, and copies the PDF to `main.pdf`.

To build directly, run three passes from `paper/`:

```sh
pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error main.tex
pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error main.tex
pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error main.tex
```

## Run the programs

From `supplement/programs/`, with Python 3.8 or later installed, run

```sh
python -I -B verify_tables.py
```

It reads the tables in `supplement/`, takes about a minute, and prints a report in six sections whose expected text is `expected-output.txt`, line for line. In the same folder, with Python and Node.js installed, run the two coverage programs of the collar stencils:

```sh
python -I -B check_stencils.py
node check_stencils.js
```

Both read `stencils.json` and print the same six lines: for the cubes of side 33, 34, 37 and 47, the number of collar sites and their total collar weight, then the SHA-256 of `stencils.json` and that of the ordered per-site records. `verify_tables.py` uses only the Python standard library and exact integers, and `check_stencils.py` also uses only the standard library. The programs test the tables and the stencils on finite boxes and finite input ranges; the statements about all sufficiently large cubes rest on the proofs in the paper. See [the supplement description](supplement/README.txt).

## Note on AI assistance

The language models Claude Opus 5.5, Claude Fable 5.2, GPT-6.2 Sol and GPT-6.2 Astra assisted with this work; the authors take responsibility for every claim (see "How this work was done" in the paper).

## Citation and license

Douglas, Seth, and Nidhal Mghirbi (2026). *Undecidability of the spectral gap survives every small iid random disorder in three dimensions*. Version 1.0.0. Zenodo. https://doi.org/10.5281/zenodo.25026451. [Citation metadata](CITATION.cff)

The paper, the documentation and the tables of `supplement/` are licensed under CC BY 4.0. The build script and the contents of `supplement/programs/` are available under MIT or Apache-2.0, at your option. [Licensing details](RIGHTS.md)
