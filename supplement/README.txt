Supplement to "Undecidability of the spectral gap survives every small iid random disorder in three dimensions"
===============================================================================================================

This folder contains the instruction tables that specify the interaction of the paper, the stencil table of its owner
convention and collar coverage, the structured source of its macro procedures, a verification program with its
expected output, and two coverage programs for the collar stencils. Appendix A of the paper describes the formats,
prints the core listings and refers to the SHA-256 digests of all twelve files; Appendix B describes the programs and
lists where each finite fact used in the proofs is certified.

Tables
------
repair-program.json       The job ROM: 534 logical jobs (chart, reader, half, hard, and a forward and an inverse job
                          for each of 265 edge colours: 8 shears, 256 parent residue classes, one root bridge),
                          86,069 numbered instructions on 29 registers. A row is [opcode, register, t0, t1] with
                          opcodes 0 NO, 1 OK, 2 JUMP t0, 3 INC register, 4 DEC register (zero: t0, nonzero: t1).
                          The field "constants" records the arithmetic constants (K, C, P, the master primes, the
                          register primes); "edge_slots" names the colours.
repair-macros.json        The counter hardware: 22 procedures with 387 rows and 34 loop headers, the constants and
                          arrays they use, the families of bases, and the list of jobs. Rows are SET, BR, GO, MOVE,
                          CALL, RET and FAULT (paper, Section 3.4 and Appendix A).
repair-banks.json         The 1,347 banks: procedure, arguments, source predicate, endpoint predicate (equality
                          banks), stop type and face; the axial mode pin; the reader hardware.
repair-bounds.json        The explicit constants of Table 2 of the paper (site space, prices, normalization, spectral
                          constants) and the authors' proposed numerical bounds of Remark 10.3 (filter length, window,
                          radius, curvature majorant), as integer expressions. The proposed bounds are conditional on a
                          coefficient audit; the theorems of the paper use only their existence (Lemma 10.2). In this
                          file "T" is the price base written Pi in the paper, "S" is Sigma, "Bstar" is
                          X_win = X_1048576, and "hwin" is w_0.
printer-program.json      The finite-stage interpreter whose density is the halting real Omega (paper, Section 4.6);
                          its rows are inlined in the job "hard". Its stage fuel counts timed interpreter rows,
                          decoding included, not simulated program instructions.
printer-macros.json       The same interpreter expanded into unit-move macros for a single-base counter layout.
                          It is not used by the construction of the paper and is included for comparison.
repair-macros-source.txt  The structured source of the 22 procedures. Compiling it by the rules of Appendix A of the
                          paper reproduces repair-macros.json exactly.
stencils.json             The owner convention and the collar stencils of the paper (Section 3.7, equation (3.3)):
                          for every slot species its owner, its activity rule, its logical pin and its collar
                          weight, and the interval expansion of the logical templates, which is exact for logical
                          side M >= 13 (cube side L >= 46). It adds the collar pins to the physical interaction; the
                          job ROM and the other tables are unchanged by it.

Verification program
--------------------
programs/verify_tables.py     Exact checks of the six instruction tables and the macro source, standard library only
                              (Python 3.8 or later).
programs/expected-output.txt  Its expected report.

Run, in the folder programs:

    python -I -B verify_tables.py

and compare the printed report with expected-output.txt line for line. It takes about a minute and prints a report in
six sections: file digests; decoding and logical semantics of all 534 jobs; decoding of the macro table, its loop
headers and calls, and agreement with the structured source; contracts, the walk and termination from every state on
small boxes; bounded use and dependency order of the banks; and exact inequalities among the constants, including the
arithmetic of the proposed operation ledger. Every check is an assertion. All arithmetic is exact. The program tests
the tables on finite boxes and input ranges; the statements about all sufficiently large cubes are proved in the
paper. The ranks of the 34 loop headers (paper, Table 7) are read from the listing and are not executed by the program.

Collar coverage programs
------------------------
programs/check_stencils.py    Python, standard library only: enumerates every anchor and every box offset.
programs/check_stencils.js    Node.js, standard library only: multiplies three exact one-dimensional counts.

Run, in the folder programs:

    python -I -B check_stencils.py
    node check_stencils.js

Both read stencils.json in the parent folder and check, at every physical site of the cubes of side 33, 34, 37 and
47, the box multiplicity (between 1 and 33^3), the margins of the centre field (at least 33^3 on the logical cube and
at least 1 on the collar), the collar weight of the shared occupation (at least 1 on every collar site) and the
multiplicity 1 at the corner. Both print the same six lines, which must agree:

    33 35936 35936
    34 39296 287432
    37 50528 4476500
    47 100448 109896750
    0de06bcd93766b80d15e5fb2a1d7f656fc41df8a2286235c61abf06e1184540a
    d093084dc643a3485e80359933e9b4a42e189f91a6083adfa91423ecb795f487

The first four give, for each side, the number of collar sites and their total collar weight; the fifth is the
SHA-256 of stencils.json; the sixth is the SHA-256 of the ordered per-site records. The programs test the scalar
stencil identities on finite cubes; they do not test the end-profile synthesis of the logical templates. The collar
coverage of every cube, and the logical-owner coverage for M >= 13, are proved in the paper (Lemma 3.6).

SHA-256 digests
---------------
98308821c57e12fac08ef92e2ec22118e847563e36ca3be4957278db64c6c65d  repair-program.json
cebdf7c820d959bdafd07a03c50ffbd070f6e0a969f65e053774c836aa02b434  repair-macros.json
06241c12f39296e88520b9db5f93de3e187461ccd691bf1a30f93e85c9f522b3  repair-banks.json
d786d9e319d92db904162bf854d68f9f85049159b7f740916c5edf1f94f92fe7  repair-bounds.json
b7bd63a828c34d4f7cfece6786e50f7c301e21009d87638692fd108b0b80ce45  printer-program.json
c617c418c3f18ae3be9cbc704268a05af0f87fc890eaf3a4d631ecd16c785231  printer-macros.json
d41e8b836e18afd2d8c0ee6cfa9cf935d6af401f079952f7ea5a16b8f89b1969  repair-macros-source.txt
196f2eddc44e21e03ccdbe701c0040aab32985d740b5225d7b9680ea2dab018e  programs/verify_tables.py
0294ddb622fdb840c09c279e2d0ea0232d0ec1f7f43f8d651d1d1cbf02f86785  programs/expected-output.txt
0de06bcd93766b80d15e5fb2a1d7f656fc41df8a2286235c61abf06e1184540a  stencils.json
ce5afe8dda6757fdb22e37824f61271e0d0c4d732e6ce3427f67612e6ead546d  programs/check_stencils.py
4c1592c66283cf5f1c1b4dd880d54fb48c869601918ba28e55133913b73abd84  programs/check_stencils.js
