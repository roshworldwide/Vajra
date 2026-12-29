# Curriculum plan (single source of truth for lesson ids and skills)

Each line is `lesson id · skill id · topic`. Skills may be used by later bands. Families must be unique across the pack, so
prefix unusual ones with the band when in doubt.

**B00 absolute zero** (level 0, 10 lessons, ids L01–L10; extra guided exits use E25 and E26)
L01 print-lines message, run, change a word · L02 text-vs-number · L03 read-convert · L04 assign-swap · L05 branch-boundary ·
L06 loop-countdown · L07 counter-accumulator · L08 sequence-positions (empty input) · L09 return-vs-print · L10 first-wrong-state
**B01 pre-contest** (≤800)
L01 io-contract · L02 integer-division (sign rules in three languages) · L03 boolean-logic · L04 string-walk (Unicode) · L05 running-extreme ·
L06 nested-loops · L07 test-design (functions, boundaries) · L08 accumulate-until (exists in b01_model.py with E01, E09, E10)
**B02 800–999**
L01 simulation · L02 counting · L03 argmin-ties · L04 sort-keys · L05 parity · L06 constructive-basic · L07 integer-width (overflow) · L08 work-estimate
**B03 1000–1199**
L01 frequency-map · L02 set-membership · L03 greedy-choice · L04 gcd-divisibility · L05 prefix-sums · L06 difference-array ·
L07 pair-lookup (sorted vs unsorted, same index ban, duplicates) · L08 stack-queue
**B04 1200–1399**
L01 two-pointers · L02 fixed-window · L03 variable-window (signed values break shrinking: [3,-2,1], target 2) · L04 intervals ·
L05 binary-search · L06 constructive-reasoning · L07 permutation-cycles · L08 monotonic-stack
**B05 1400–1599**
L01 bfs-fewest-edges · L02 dfs-components · L03 dp-linear · L04 dp-grid · L05 prefix-frequency (signed exact sums, zero prefix) ·
L06 search-on-answer (monotone predicates, nonmonotone counterexample) · L07 bit-operations · L08 backtracking
**B06 1600–1799**
L01 dijkstra (0–1 BFS, negative edges and cycles) · L02 dsu-mst · L03 fenwick · L04 knapsack · L05 combinatorics-mod ·
L06 exchange-argument (interval selection vs weighted intervals) · L07 tree-traversal (diameter) · L08 topological-dp
**B07 1800–1999**
L01 scc-bridges · L02 tree-dp · L03 lca-lifting (sparse table) · L04 segment-tree · L05 compression-sweep · L06 string-borders · L07 offline-queries · L08 tries
**B08 2000–2199**
L01 rerooting · L02 lazy-propagation · L03 bitmask-dp · L04 bipartite-matching · L05 meet-in-the-middle · L06 inclusion-exclusion · L07 digit-dp · L08 interval-dp
**B09 2200–2399**
L01 heavy-light · L02 centroid · L03 persistent-structures · L04 divide-conquer-dp · L05 flow-modeling · L06 geometry-robust · L07 expected-value · L08 sqrt-decomposition
**B10 2400–2599**
L01 rollback-dsu · L02 offline-dynamic-connectivity · L03 convolution · L04 suffix-structures · L05 hull-optimization · L06 amortized-analysis ·
L07 linear-recurrences · L08 mergeable-summaries. E08 or a guided slot must be §16.3 "Do the teams still work?"; its counting version is a transfer item.
**B11 2600–2799**
L01 min-cost-flow · L02 virtual-trees · L03 generating-functions · L04 slope-trick · L05 offline-divide-conquer (CDQ) · L06 grundy-games · L07 cut-duality · L08 xor-basis
**B12 2800–2999**
L01 dynamic-forests · L02 lagrangian-dp · L03 subset-convolution (SOS) · L04 constructive-proof · L05 uncommon-reductions (2-SAT, duality) ·
L06 randomized-reasoning · L07 monovariants · L08 parallel-binary-search
**B13 3000+ practice**
L01 reverse-construction · L02 novel-invariants · L03 extremal-principle · L04 proof-repair · L05 adversary-bounds · L06 simpler-structure (the big tool is unnecessary) ·
L07 idea-composition · L08 problem-setting (validator, generator, oracle, mutants)

**Engineering**, lessons L01 mental model, L02 worked change, L03 failure investigation, L04 limits of the approach. One skill per lesson.
E01 requirements · E02 reading code and version control · E03 types, ownership, API design, refactoring · E04 architecture, memory, profiling ·
E05 operating systems and concurrency · E06 data, SQL, migration · E07 networking and HTTP semantics · E08 distributed systems ·
E09 testing and quality · E10 defensive design and privacy · E11 native UI state and accessibility · E12 delivery and operations

**Projects** P01 expense summary · P02 text statistics · P03 flashcard scheduler · P04 file index · P05 route planner · P06 persistent task manager ·
C01 campus room booking · C02 offline reading list · C03 reliable job queue · C04 maintain someone else's product
