"""
CS 3000 Final Exam Drill — Streamlit single-file app
Focus: thinking-skill MCQ / TF targeting the short-answer and algorithm-construction
style of the final exam.

  ~60% network flow  ·  ~20% graphs/greedy  ·  ~20% DP & D&C
  (Kahn's, NP-completeness, Huffman, heap trivia excluded — not on the final.)

Run with:  streamlit run Drill.py
"""

import streamlit as st
import random
import textwrap

# ---------------------------------------------------------------------------
# Question bank
# Each question is a dict with:
#   id, topic, type ("mcq" or "tf"), question (str, may contain ```...``` ASCII),
#   options (list), answer (index), explanation (str), trap (str, optional)
# ---------------------------------------------------------------------------

QUESTIONS = [

# =========================================================================
# NETWORK FLOW — CORE THEORY (~18 Qs)
# =========================================================================
{
    "id": "nf01",
    "topic": "Network Flow",
    "type": "mcq",
    "question": "In Ford-Fulkerson with augmenting path s→2→3→t in the graph below (capacities shown), you can push how many units?\n"
                "```\n"
                "     (s)--8-->(2)--6-->(3)--3-->(t)\n"
                "```",
    "options": [
        "3  (limited by 3→t)",
        "6  (limited by 2→3)",
        "8  (limited by s→2)",
        "17 (sum of capacities)",
    ],
    "answer": 0,
    "explanation": "Bottleneck along an augmenting path = min of residual capacities = min(8,6,3) = 3.",
    "trap": "Bottleneck = minimum, not sum or max."
},
{
    "id": "nf02",
    "topic": "Network Flow",
    "type": "mcq",
    "question": "After pushing 3 units along s→2→3→t, the residual graph gains which edge(s)?",
    "options": [
        "Forward edges only: (s,2) res 5, (2,3) res 3, (3,t) res 0",
        "Backward edges only: (2,s), (3,2), (t,3) each capacity 3",
        "Forward residuals 5, 3, 0 AND backward residuals of capacity 3 for each",
        "Nothing changes in the residual graph.",
    ],
    "answer": 2,
    "explanation": "Residual graph has BOTH: forward edges with (capacity − flow), and backward edges with (flow) — allowing flow to be 'undone'.",
    "trap": "Forgetting backward residual edges is the #1 flow mistake."
},
{
    "id": "nf03",
    "topic": "Network Flow",
    "type": "tf",
    "question": "TRUE or FALSE: The value of the maximum s-t flow equals the capacity of the minimum s-t cut.",
    "options": ["True", "False"],
    "answer": 0,
    "explanation": "TRUE. Max-flow min-cut theorem — the cornerstone of flow theory.",
    "trap": None
},
{
    "id": "nf04",
    "topic": "Network Flow",
    "type": "mcq",
    "question": "You have a flow f. What is the STRONGEST condition below that, by itself, guarantees f is maximum?",
    "options": [
        "Every edge out of s is saturated.",
        "Every s-t path in the ORIGINAL graph has a saturated edge.",
        "No augmenting path exists in the RESIDUAL graph.",
        "|f| equals the sum of capacities of edges out of s.",
    ],
    "answer": 2,
    "explanation": "Max-flow iff no augmenting path in the residual graph (Ford-Fulkerson termination ≡ max-flow min-cut).",
    "trap": "Options A, B, D are necessary in specific cases but residual augmenting paths can still exist via backward edges."
},
{
    "id": "nf05",
    "topic": "Network Flow",
    "type": "tf",
    "question": "TRUE or FALSE: In integer-capacity networks, Ford-Fulkerson always terminates with an integer-valued maximum flow.",
    "options": ["True", "False"],
    "answer": 0,
    "explanation": "TRUE (Integrality Theorem). Each augmenting path adds an integer bottleneck; total is an integer. Essential for bipartite matching and integer-programming reductions.",
    "trap": "This is why flow reductions for matching / assignment work."
},
{
    "id": "nf06",
    "topic": "Network Flow",
    "type": "mcq",
    "question": "Max flow f has value F. You run BFS from s in the RESIDUAL graph. Let A = residually reachable from s, B = V \\ A. Which is TRUE?",
    "options": [
        "(A, B) is some s-t cut, but its capacity may exceed F.",
        "(A, B) is a MIN s-t cut: every A→B edge is saturated, every B→A edge has zero flow.",
        "(A, B) depends on which BFS ordering you chose.",
        "(A, B) equals the symmetric A' reachable to t in the residual graph.",
    ],
    "answer": 1,
    "explanation": "This is the canonical min-cut recovery procedure. By construction no residual edge crosses A→B, so forward originals are saturated and backward carry 0, giving cut capacity = F = min cut.",
    "trap": "If residual reachability from s gave a non-min cut, there'd be an augmenting path — contradicting optimality."
},
{
    "id": "nf07",
    "topic": "Network Flow",
    "type": "mcq",
    "question": "Suppose max flow f has value F. You find an s-t cut (A, B) with capacity F. Which MUST be true about f?",
    "options": [
        "Every edge from A to B is saturated; every edge from B to A carries 0 flow.",
        "The cut contains exactly the edges that appear in every min cut.",
        "No other min cut exists in the network.",
        "Removing any edge of the cut decreases max flow by 1.",
    ],
    "answer": 0,
    "explanation": "Flow across the cut = |f| = capacity across the cut, so the inequality must be tight: forward saturated, backward zero.",
    "trap": "B/C/D are over-claims — multiple min cuts can coexist, and removing one edge can shift max flow by 0 or 1."
},
{
    "id": "nf08",
    "topic": "Network Flow",
    "type": "mcq",
    "question": "You want to find ALL edges that appear in SOME min s-t cut. Which characterization is correct?",
    "options": [
        "An edge is in some min cut iff it is saturated by max flow.",
        "An edge is in some min cut iff removing it decreases max flow.",
        "Compute max flow; then edge (u,v) is in some min cut iff u is reachable from s in the residual graph, v is reachable to t in the residual graph, AND (u,v) is saturated.",
        "Enumerate all s-t cuts and take the minimum.",
    ],
    "answer": 2,
    "explanation": "Standard algorithmic characterization. Saturated ≠ 'in every min cut' (the flow could bypass it). The residual reachability check fixes this.",
    "trap": "'Saturated' alone is too permissive; 'removing it drops flow' is too strict (that's 'in every min cut', not 'in some')."
},
{
    "id": "nf09",
    "topic": "Network Flow",
    "type": "mcq",
    "question": "A 'crucial' edge belongs to SOME minimum cut. If e is crucial and you increase c(e) by 1, the max s-t flow:",
    "options": [
        "Always increases by exactly 1.",
        "May increase by 1 or stay the same; never by more than 1.",
        "Always stays the same.",
        "May increase by more than 1.",
    ],
    "answer": 1,
    "explanation": "If multiple min cuts exist, bumping c(e) only raises the min-cut value when e lies on EVERY min cut. Any single cut's capacity grows by at most 1, so max-flow can't grow by more than 1.",
    "trap": "'Crucial' = in some min cut. 'In every min cut' is what you need for guaranteed +1."
},
{
    "id": "nf10",
    "topic": "Network Flow",
    "type": "tf",
    "question": "TRUE or FALSE: If you double every edge capacity, the maximum s-t flow exactly doubles.",
    "options": ["True", "False"],
    "answer": 0,
    "explanation": "TRUE. Any feasible flow f scales to 2f; every cut capacity scales by 2; max flow = min cut scales by 2.",
    "trap": "Contrast with ADDITIVE shifts, which do not scale cleanly (longer paths penalized more)."
},
{
    "id": "nf11",
    "topic": "Network Flow",
    "type": "tf",
    "question": "TRUE or FALSE: If you add 1 to every edge capacity, the max s-t flow increases by at most the number of edges in some min cut.",
    "options": ["True", "False"],
    "answer": 0,
    "explanation": "TRUE. Each min-cut's capacity grows by (# edges in that cut). Max-flow = min-cut, so the new max-flow ≤ any old min-cut's new capacity = (old value) + (# edges in that cut).",
    "trap": "Additive capacity shifts do NOT scale the answer uniformly — unlike multiplicative scaling."
},
{
    "id": "nf12",
    "topic": "Network Flow",
    "type": "mcq",
    "question": "Ford-Fulkerson with BFS path selection (Edmonds-Karp) runs in:",
    "options": [
        "O(m² · n)",
        "O(n · m · F*)",
        "O(F* · (n + m))",
        "O(log F* · m)",
    ],
    "answer": 0,
    "explanation": "Edmonds-Karp: O(V·E²) = O(n·m²) ≡ O(m²·n). BFS bounds # augmentations to O(nm); each path costs O(n+m).",
    "trap": "Plain Ford-Fulkerson with integer capacities runs in O((n+m)·F*) — pseudo-polynomial; EK removes the F* dependence."
},
{
    "id": "nf13",
    "topic": "Network Flow",
    "type": "tf",
    "question": "TRUE or FALSE: Ford-Fulkerson with integer capacities is strongly polynomial (runtime depends only on n and m, not the magnitude of capacities).",
    "options": ["True", "False"],
    "answer": 1,
    "explanation": "FALSE. Vanilla FF is O((n+m)·F*) which is pseudo-polynomial. You need BFS (Edmonds-Karp) or capacity scaling for strongly-polynomial bounds.",
    "trap": "Classic 'pseudo-polynomial vs. polynomial' distinction."
},
{
    "id": "nf14",
    "topic": "Network Flow",
    "type": "mcq",
    "question": "In a UNIT-capacity s-t flow network with n vertices, m edges, max flow can be found in:",
    "options": [
        "O(n · m)",
        "O(m² · n)",
        "O(n²·m)",
        "O((n+m) log n)",
    ],
    "answer": 0,
    "explanation": "Max flow ≤ n (cut at s is ≤ n). Each augmenting path pushes 1, each path costs O(n+m) = O(m). Total: O(n·m).",
    "trap": "Unit capacities ⇒ F* ≤ n, making FF itself run in O(nm) — no need for fancier bounds."
},
{
    "id": "nf15",
    "topic": "Network Flow",
    "type": "mcq",
    "question": "Which statement about FLOW DECOMPOSITION is correct?",
    "options": [
        "Every s-t flow can be decomposed into at most m s-t paths plus cycles.",
        "Every ACYCLIC s-t flow can be decomposed into at most m s-t paths (no cycles needed).",
        "Both A and B.",
        "Flow decomposition requires solving a separate LP.",
    ],
    "answer": 2,
    "explanation": "Standard flow-decomposition theorem. Any flow = ≤ m path-flows + cycle-flows; if acyclic, cycles aren't needed.",
    "trap": "Useful for reasoning: an optimal s-t flow can always be represented as at most m paths if it's acyclic."
},
{
    "id": "nf16",
    "topic": "Network Flow",
    "type": "tf",
    "question": "TRUE or FALSE: In an integer-capacity network, there always exists a maximum flow in which every edge carries an integer amount of flow.",
    "options": ["True", "False"],
    "answer": 0,
    "explanation": "TRUE (Integrality). FF builds such a flow by augmenting integer amounts along paths.",
    "trap": None
},
{
    "id": "nf17",
    "topic": "Network Flow",
    "type": "mcq",
    "question": "Suppose every edge out of s is saturated in flow f. Which is necessarily true?",
    "options": [
        "f is the maximum flow.",
        "f equals Σ c(s,v) but may still not be max (if there are backward augmenting paths).",
        "f has value Σ c(s,v) AND is max flow, because {s} is an s-t cut.",
        "A and C are both true and equivalent.",
    ],
    "answer": 2,
    "explanation": "{s} vs V\\{s} is an s-t cut with capacity Σ c(s,v). If |f| equals this, then |f| = (this cut's capacity) ≥ min-cut = max-flow ≥ |f|, so all are equal.",
    "trap": "Option B's 'backward augmenting path' scenario can't happen: once |f| matches a cut, no augmenting path exists (max-flow min-cut)."
},
{
    "id": "nf18",
    "topic": "Network Flow",
    "type": "mcq",
    "question": "In the residual graph after running max flow, the set A = {s} ∪ {nodes reachable from s} has the property:",
    "options": [
        "(A, V\\A) is a minimum s-t cut.",
        "(A, V\\A) is SOME s-t cut but not necessarily minimum.",
        "A = {s,t} always.",
        "A is independent of the flow — it always equals the connectivity component of s.",
    ],
    "answer": 0,
    "explanation": "If t ∈ A then an augmenting path exists — contradicting maxflow. So t ∉ A, meaning (A, V\\A) is an s-t cut. Saturated/zero-flow across it matches |f|, so it's a min cut.",
    "trap": "This is the standard min-cut recovery procedure after running max-flow."
},

# =========================================================================
# NETWORK FLOW — APPLICATIONS / REDUCTIONS (~18 Qs)
# =========================================================================
{
    "id": "nfa01",
    "topic": "Flow Applications",
    "type": "mcq",
    "question": "BIPARTITE MATCHING as max-flow (left set L, right set R, edges L→R). Correct construction:",
    "options": [
        "s → each ℓ ∈ L (cap 1); each L→R edge (cap 1); each r ∈ R → t (cap 1).",
        "s → each ℓ ∈ L (cap ∞); each L→R edge (cap ∞); each r ∈ R → t (cap 1).",
        "s → every node (cap 1); original edges (cap 1); every node → t (cap 1).",
        "Run BFS directly; no reduction needed.",
    ],
    "answer": 0,
    "explanation": "Cap 1 on s→L enforces each L-node matched ≤ 1; cap 1 on R→t enforces each R-node matched ≤ 1. Middle edges' capacity can be 1 or ∞ — doesn't matter under integrality.",
    "trap": "Option B forgets s→L cap 1; multiple flow units could enter a single L-node (invalid matching)."
},
{
    "id": "nfa02",
    "topic": "Flow Applications",
    "type": "mcq",
    "question": "You want the MINIMUM number of VERTICES (other than s, t) to remove to disconnect s from t. Reduction:",
    "options": [
        "Split each v ∉ {s,t} into v_in → v_out with capacity 1; replace (u,v) with (u_out, v_in) capacity ∞. Min-cut = answer.",
        "Set all edge capacities to 1; run max-flow. Max flow = answer.",
        "Run BFS and count the smallest layer size.",
        "Set each edge capacity = degree of its endpoints; run max-flow.",
    ],
    "answer": 0,
    "explanation": "Node-splitting with unit internal edges converts vertex capacities to edge capacities. The only way a min cut can go through v is via the (v_in, v_out) edge — exactly 'remove v.'",
    "trap": "Setting edge capacities to 1 gives EDGE connectivity, not vertex connectivity."
},
{
    "id": "nfa03",
    "topic": "Flow Applications",
    "type": "tf",
    "question": "TRUE or FALSE: Maximum number of VERTEX-DISJOINT s-t paths in a directed graph equals the min number of vertices to remove to disconnect s from t (Menger's theorem).",
    "options": ["True", "False"],
    "answer": 0,
    "explanation": "TRUE. Menger's theorem; solved via node-splitting + max-flow with unit internal capacities.",
    "trap": None
},
{
    "id": "nfa04",
    "topic": "Flow Applications",
    "type": "mcq",
    "question": "PROJECT SELECTION: projects with profits p_i (positive or negative), precedence (i depends on j). Maximize total profit of chosen set (must pick all prerequisites). Correct reduction:",
    "options": [
        "s → each i with p_i > 0 (cap p_i); each j with p_j < 0 → t (cap |p_j|); precedence (i,j) as (i → j, cap ∞). Answer = (Σ positive p_i) − min cut.",
        "s → every project (cap 1); edges for precedence; min cut = answer.",
        "Dijkstra from s with edge weights = profits.",
        "DP over subsets of projects.",
    ],
    "answer": 0,
    "explanation": "Infinite capacity on precedence edges forces any finite cut to place i and j on the proper sides. Min cut = (forgone positives) + (incurred negatives); optimal profit = total positives − min cut.",
    "trap": "Cap ∞ on precedence is KEY — otherwise the cut could cheat by cutting precedence edges."
},
{
    "id": "nfa05",
    "topic": "Flow Applications",
    "type": "mcq",
    "question": "ASSIGNMENT: m task categories each with k_i tasks to do; n workers, worker j has capacity c_j and feasible categories T_j ⊆ [m]. Build a flow network to test feasibility. Which is CORRECT?",
    "options": [
        "s → category i (cap k_i); category i → worker j (cap ∞ if i ∈ T_j, else no edge); worker j → t (cap c_j). Feasible iff max flow = Σ k_i.",
        "s → worker j (cap c_j); worker j → category i (cap ∞); category i → t (cap k_i). Feasible iff max flow = Σ k_i.",
        "Both A and B give feasible-iff-max-flow-equals-Σk_i answers.",
        "Only B works; A double-counts tasks.",
    ],
    "answer": 2,
    "explanation": "Either orientation works — the reduction is symmetric under s/t swap. What matters: task-side caps = demands, worker-side caps = capacities, feasibility edges have cap ∞.",
    "trap": "Direction doesn't matter; capacities at the 'demand' and 'supply' sides do."
},
{
    "id": "nfa06",
    "topic": "Flow Applications",
    "type": "mcq",
    "question": "You are given a bipartite graph (L, R, E). You want: does there exist a PERFECT matching saturating all of L?",
    "options": [
        "Build the standard bipartite matching flow network; perfect iff max flow = |L|.",
        "Check |E| ≥ |L|.",
        "Check min degree in L equals |R|.",
        "Run DFS from any L-node.",
    ],
    "answer": 0,
    "explanation": "Max flow in the standard construction equals maximum matching size. 'Saturates L' iff equals |L|.",
    "trap": None
},
{
    "id": "nfa07",
    "topic": "Flow Applications",
    "type": "mcq",
    "question": "You want MAXIMUM number of EDGE-DISJOINT s-t paths in a directed graph G. Construction:",
    "options": [
        "Set every edge capacity = 1; max s-t flow = answer.",
        "Run BFS from s and count leaves.",
        "Split each node and set internal capacity = 1.",
        "Run Dijkstra; count shortest paths.",
    ],
    "answer": 0,
    "explanation": "Menger (edge version) + integrality: unit-capacity max flow decomposes into integer path flows, each corresponding to an edge-disjoint path.",
    "trap": "Node-splitting gives VERTEX-disjoint paths, a different quantity."
},
{
    "id": "nfa08",
    "topic": "Flow Applications",
    "type": "mcq",
    "question": "You have MULTIPLE sources s₁..s_p with supplies a_i, and multiple sinks t₁..t_q with demands b_j. Which reduction to single-source single-sink is CORRECT?",
    "options": [
        "Add super-source S with S→s_i (cap a_i); super-sink T with t_j→T (cap b_j). Demand met iff max S–T flow = Σb_j.",
        "Collapse all sources into one node; collapse all sinks into one node.",
        "Run max-flow separately from each s_i to each t_j and sum.",
        "Solve p·q shortest-path queries.",
    ],
    "answer": 0,
    "explanation": "Super-source with cap = supply, super-sink with cap = demand. Standard multi-source/sink trick.",
    "trap": "Option B (collapsing nodes) fuses distinct capacity constraints and usually gives a different answer."
},
{
    "id": "nfa09",
    "topic": "Flow Applications",
    "type": "mcq",
    "question": "A node v (not s or t) has a CAPACITY k_v — at most k_v units may pass THROUGH it. How do you encode this in a standard edge-capacity network?",
    "options": [
        "Set every edge incident to v to capacity k_v.",
        "Split v into v_in, v_out with edge (v_in, v_out) of capacity k_v; route all in-edges to v_in, all out-edges from v_out.",
        "Add a self-loop at v with capacity k_v.",
        "Add an edge s→v with capacity k_v.",
    ],
    "answer": 1,
    "explanation": "Node-splitting. The (v_in, v_out) edge is the 'throughput' bottleneck.",
    "trap": "Option A double-counts for nodes with multiple incoming OR outgoing edges."
},
{
    "id": "nfa10",
    "topic": "Flow Applications",
    "type": "tf",
    "question": "TRUE or FALSE: You have a flow network with undirected edges of capacity c_e each. The max s-t flow can be found by replacing each undirected edge with two anti-parallel directed edges, each of capacity c_e.",
    "options": ["True", "False"],
    "answer": 0,
    "explanation": "TRUE. An optimal flow never simultaneously uses both directions of the SAME undirected edge to full capacity in a useful way; the standard replacement preserves max-flow.",
    "trap": "Sometimes students worry about 'cancellation' — integrality + residual reasoning makes it work out."
},
{
    "id": "nfa11",
    "topic": "Flow Applications",
    "type": "mcq",
    "question": "You want to find the cheapest set of EDGES to remove to disconnect s from t (each edge e has cost w_e ≥ 0). Correct reduction:",
    "options": [
        "Max-flow with capacity = w_e for each edge; the min cut (found via residual BFS) = answer.",
        "Run Dijkstra and remove the shortest path.",
        "Run MST and remove the heaviest edge.",
        "Run BFS and remove edges at one layer.",
    ],
    "answer": 0,
    "explanation": "'Cheapest s-t disconnecting set' ≡ minimum s-t cut with capacities = costs. Max-flow min-cut + min-cut recovery gives the set explicitly.",
    "trap": "Removing 'the shortest path' only kills one path; residual augmenting paths would remain."
},
{
    "id": "nfa12",
    "topic": "Flow Applications",
    "type": "mcq",
    "question": "You have an s-t flow network with all capacities ≥ 1. You want to find the minimum number of EDGES whose removal disconnects s from t. Reduction:",
    "options": [
        "Replace all capacities with 1; run max-flow. Answer = min-cut = max-flow.",
        "Use original capacities; answer = max-flow / (min capacity).",
        "Count the edges on the shortest s-t path.",
        "Run BFS and answer is (# layers).",
    ],
    "answer": 0,
    "explanation": "Replacing with unit capacities makes min-cut count edges rather than measure capacity.",
    "trap": "Same graph structure with different capacities can give different 'cheapest-edge' vs 'fewest-edges' answers; the reduction differs."
},
{
    "id": "nfa13",
    "topic": "Flow Applications",
    "type": "mcq",
    "question": "DESIGN CHECK — you want to model: 'at most k_i people of type i may be assigned; each person has a set of eligible jobs; each job needs exactly one person.' Which network is correct?",
    "options": [
        "s → type-i (cap k_i); type-i → person p of type i (cap 1); person p → job j (cap 1 if eligible); job j → t (cap 1). Feasible iff max flow = (# jobs).",
        "s → each person (cap 1); person → eligible job (cap 1); job → t (cap 1). Ignores k_i.",
        "s → each job (cap 1); job → eligible person (cap 1); person → type (cap k_i); type → t (cap ∞).",
        "A and C both work (just reversed orientations).",
    ],
    "answer": 3,
    "explanation": "Reductions can run 'forward' (s→types→people→jobs→t) or 'reverse' (s→jobs→people→types→t). Both correctly encode per-type cap, per-person cap 1, per-job cap 1. Option B is wrong because it drops the k_i constraint.",
    "trap": "The key is where the CAP goes. 'Type' cap = k_i, 'person' cap = 1, 'job' cap = 1."
},
{
    "id": "nfa14",
    "topic": "Flow Applications",
    "type": "tf",
    "question": "TRUE or FALSE: When you build a flow network to solve problem P, the overall runtime is the construction time PLUS the max-flow runtime on the constructed network.",
    "options": ["True", "False"],
    "answer": 0,
    "explanation": "TRUE. Don't forget the construction cost. If the built graph has N nodes, M edges, total = O(build) + O(flow(N, M)).",
    "trap": "Students often report only the flow runtime. The construction may dominate for dense reductions."
},
{
    "id": "nfa15",
    "topic": "Flow Applications",
    "type": "mcq",
    "question": "You want to decide: 'Can baseball team X still win the division?' (Baseball elimination.) The clean reduction uses:",
    "options": [
        "A bipartite graph: remaining GAMES on one side, OTHER teams on the other; s→game (cap = 1 per remaining game), game→two teams (cap ∞), team→t (cap = max wins X can allow). X eliminated iff max flow < total remaining games among others.",
        "Run Dijkstra from X.",
        "Brute force all scoreboard outcomes.",
        "Solve an LP on win totals; no flow needed.",
    ],
    "answer": 0,
    "explanation": "Classic baseball-elimination reduction. Each remaining game between i,j is a node with inflow 1 (must assign one win); outflow to i and j (cap ∞); team node's outflow to sink = wins X can tolerate. If we can't saturate all games, X is eliminated.",
    "trap": "The capacity on game-node's INCOMING edge is 1 — one 'win' to allocate per game."
},
{
    "id": "nfa16",
    "topic": "Flow Applications",
    "type": "mcq",
    "question": "You are asked: 'Can we route D units of flow from s to t, AND at the same time, send at least ℓ_e flow on each edge e (lower bound ℓ_e) respecting capacities u_e?' The standard trick is:",
    "options": [
        "Supply / demand transformation: shift ℓ_e off each edge, create a super-source and super-sink to absorb the net demand at each node, check feasibility via max-flow.",
        "Add ℓ_e to each capacity.",
        "Subtract ℓ_e from D.",
        "Lower bounds cannot be expressed in a max-flow instance.",
    ],
    "answer": 0,
    "explanation": "Flow-with-lower-bounds reduction: every edge's mandatory ℓ_e is pre-routed; residual capacity u_e − ℓ_e becomes the new edge; node imbalances are fed/absorbed via a super-source / super-sink. Feasible iff the super-flow saturates all super-edges.",
    "trap": "This is the circulation-with-lower-bounds reduction — a common 'open-ended' exam tool."
},
{
    "id": "nfa17",
    "topic": "Flow Applications",
    "type": "mcq",
    "question": "IMAGE SEGMENTATION (fg/bg) via min-cut: pixels are nodes, s = 'foreground', t = 'background'. Edge capacities encode:",
    "options": [
        "s → pixel p: preference for foreground; pixel p → t: preference for background; pixel p ↔ pixel q: smoothness penalty for disagreeing labels.",
        "All edges capacity 1; min-cut is the boundary.",
        "Edge weights = pixel intensities directly.",
        "Dijkstra distances from s.",
    ],
    "answer": 0,
    "explanation": "Balances 'how much each pixel WANTS to be fg/bg' (s/t edges) against 'neighbors should agree' (pairwise edges). Min cut optimally balances these costs.",
    "trap": None
},
{
    "id": "nfa18",
    "topic": "Flow Applications",
    "type": "mcq",
    "question": "You want the global EDGE-CONNECTIVITY of an undirected graph (min # edges to delete to disconnect). Standard strategy using max-flow:",
    "options": [
        "Fix any source s; run max-flow to every other vertex t (unit capacities, two directed edges per undirected edge). Return the min over those n−1 max-flows.",
        "Run ONE max-flow between arbitrary s and t.",
        "Run BFS; answer is min layer width.",
        "Global edge-connectivity cannot be computed via max-flow.",
    ],
    "answer": 0,
    "explanation": "Fix any s; the min s-t edge-cut over all t bounds global edge-connectivity — and the minimum cut must separate s from SOMETHING. So n−1 max-flows suffice.",
    "trap": "One max-flow between arbitrary s,t only gives that pair's cut, not the global minimum."
},

# =========================================================================
# NETWORK FLOW — ALGORITHM DESIGN / SHORT ANSWER (~6 Qs)
# =========================================================================
{
    "id": "nfd01",
    "topic": "Flow Design",
    "type": "mcq",
    "question": "Design question: n students must each be assigned to EXACTLY one of k projects; project j has a min team-size L_j and a max team-size U_j; student i has a set of acceptable projects A_i. Which network is correct?",
    "options": [
        "s → student i (cap 1); student i → project j (cap 1, for j ∈ A_i); project j → t (single edge, cap U_j). Feasible iff max flow = n.",
        "As in (A) but project j → t has LOWER bound L_j and UPPER bound U_j; test feasibility via flow-with-lower-bounds.",
        "s → project j (cap U_j); project j → students (cap 1); students → t (cap 1).",
        "No reduction possible; must use DP.",
    ],
    "answer": 1,
    "explanation": "Upper caps on project→t are easy, but enforcing the LOWER bound L_j (minimum team size) needs the lower-bound extension. Option A ignores L_j.",
    "trap": "The lower bound is the critical extra constraint. A plain max-flow network can't enforce 'must receive AT LEAST L_j' directly."
},
{
    "id": "nfd02",
    "topic": "Flow Design",
    "type": "mcq",
    "question": "Design question: Given a DAG, you want to cover all vertices with the minimum number of paths (Dilworth-type problem). Which approach is correct?",
    "options": [
        "Build bipartite graph with two copies L, R of the vertex set; edge (u_L, v_R) for each DAG edge u→v. Min # paths = n − (max bipartite matching).",
        "DFS once; # connected components = answer.",
        "Topological sort; # layers = answer.",
        "Cannot be solved in polynomial time.",
    ],
    "answer": 0,
    "explanation": "Minimum path cover of a DAG ≡ n minus max matching in the 'split bipartite' graph. Each matched edge joins two paths into one, reducing path count by 1.",
    "trap": "A very common 'reduction' style exam question: problem doesn't LOOK like matching but the right bipartite construction works."
},
{
    "id": "nfd03",
    "topic": "Flow Design",
    "type": "mcq",
    "question": "Design question: Given a graph G and sets X, Y ⊆ V, determine whether there exist |X| vertex-disjoint paths, one from each x ∈ X to SOME y ∈ Y (any pairing allowed). Correct reduction:",
    "options": [
        "Add super-source S with S→x (cap 1) for each x ∈ X; super-sink T with y→T (cap 1) for each y ∈ Y; node-split internal vertices with cap 1. Exists iff max S-T flow = |X|.",
        "Run |X|·|Y| max-flows, one per (x,y) pair.",
        "Compute max matching on bipartite (X, Y).",
        "Impossible — vertex-disjoint paths with arbitrary pairing cannot be tested by a single flow.",
    ],
    "answer": 0,
    "explanation": "Super-source/sink handles 'any' pairing. Node-split with cap 1 enforces vertex-disjoint. Integrality + unit caps → disjoint integer paths.",
    "trap": "Option B is exponentially wasteful; Option A is the canonical answer."
},
{
    "id": "nfd04",
    "topic": "Flow Design",
    "type": "mcq",
    "question": "Design check: you reduce problem P to max-flow on a network with N = O(n+m) nodes, M = O(n+m) edges. You run Edmonds-Karp. Final runtime?",
    "options": [
        "O((n+m)² · (n+m)) = O((n+m)³).",
        "O((n+m) log (n+m)).",
        "O((n+m)²).",
        "O(F* · (n+m)) where F* is the max flow.",
    ],
    "answer": 0,
    "explanation": "Edmonds-Karp is O(M²·N). With M = N = O(n+m), total = O((n+m)³). Construction (linear) is absorbed.",
    "trap": "Remember EK's runtime formula AND that 'M' and 'N' refer to the CONSTRUCTED network's size."
},
{
    "id": "nfd05",
    "topic": "Flow Design",
    "type": "mcq",
    "question": "You reduce P to max-flow. To PROVE correctness, you typically need to show:",
    "options": [
        "Every feasible solution to P corresponds to a valid flow of the same 'value'.",
        "Every valid flow (especially an integer one, by integrality) corresponds to a feasible solution of the same value.",
        "Both directions: P-feasible ↔ flow-feasible, preserving objective.",
        "Only an algorithmic description; no proof is required.",
    ],
    "answer": 2,
    "explanation": "A reduction proof is a two-way mapping: forward (P solution ⇒ flow) and backward (flow ⇒ P solution). Often 'backward' uses the Integrality Theorem to argue the flow decomposes into meaningful paths/assignments.",
    "trap": "Forgetting one direction is the most common reduction-proof mistake on exams."
},
{
    "id": "nfd06",
    "topic": "Flow Design",
    "type": "mcq",
    "question": "Short-answer style: 'Explain why using an augmenting path with bottleneck b increases the flow value by exactly b.' The cleanest argument uses:",
    "options": [
        "Conservation: at each internal node on the path, in-flow change = out-flow change = +b (or 0 for backward-edge usage that cancels).",
        "A direct appeal to max-flow min-cut.",
        "The Integrality Theorem.",
        "Induction on the number of nodes in the graph.",
    ],
    "answer": 0,
    "explanation": "Each internal node gains +b inflow and +b outflow (forward edges) or cancels out (backward edges). Net flow across (A, V\\A) with A = {s} increases by b, hence |f| ↑ b.",
    "trap": "Max-flow min-cut is about optimality, not 'step-by-step increase'. Flow conservation is the local property doing the work."
},

# =========================================================================
# GRAPHS / GREEDY  (~12 Qs)
# =========================================================================
{
    "id": "g01",
    "topic": "BFS/DFS",
    "type": "tf",
    "question": "TRUE or FALSE: In BFS from s on a connected (directed or undirected) graph with unit-weight edges, for every edge (u,v), |L(u) − L(v)| ≤ 1.",
    "options": ["True", "False"],
    "answer": 0,
    "explanation": "TRUE. BFS discovers layers in order; an edge cannot skip layers (else the endpoint would have been found earlier).",
    "trap": "Proves BFS gives shortest paths and underlies many layer-based arguments."
},
{
    "id": "g02",
    "topic": "BFS/DFS",
    "type": "tf",
    "question": "TRUE or FALSE: In DFS on an UNDIRECTED graph, every non-tree edge is a back edge.",
    "options": ["True", "False"],
    "answer": 0,
    "explanation": "TRUE. Undirected DFS has no cross or forward edges — the bidirectional nature forces any non-tree edge to link a descendant back to an ancestor.",
    "trap": "Directed DFS CAN have cross and forward edges. Don't conflate the two classifications."
},
{
    "id": "g03",
    "topic": "Dijkstra",
    "type": "tf",
    "question": "TRUE or FALSE: If G has POSITIVE edge weights and G' = G with every weight multiplied by 2, then every s-t shortest path in G is also an s-t shortest path in G'.",
    "options": ["True", "False"],
    "answer": 0,
    "explanation": "TRUE. Multiplicative scaling by a positive constant preserves path-length order.",
    "trap": "Contrast with ADDITIVE shifts (see next)."
},
{
    "id": "g04",
    "topic": "Dijkstra",
    "type": "tf",
    "question": "TRUE or FALSE: If G has positive edge weights and G' = G with 1 added to every edge weight, then every s-t shortest path in G is also an s-t shortest path in G'.",
    "options": ["True", "False"],
    "answer": 1,
    "explanation": "FALSE. Adding 1 penalizes longer (more-edge) paths. Counterexample: (s→u→t) at cost 1+1 vs (s→t) at 2.5. Original shortest = s→u→t (2), new shortest = s→t (3.5 vs 4).",
    "trap": "Shortest path depends on both total weight AND # edges when you shift additively."
},
{
    "id": "g05",
    "topic": "Dijkstra",
    "type": "tf",
    "question": "TRUE or FALSE: Dijkstra's algorithm gives correct shortest paths on graphs with negative edge weights as long as there are no negative cycles.",
    "options": ["True", "False"],
    "answer": 1,
    "explanation": "FALSE. Even without negative cycles, Dijkstra can finalize a vertex's distance before seeing a shorter route through a negative edge. Bellman-Ford handles this in O(nm).",
    "trap": "Classic recurring exam trap. Negative edges ⇒ Bellman-Ford, not Dijkstra."
},
{
    "id": "g06",
    "topic": "Bellman-Ford",
    "type": "tf",
    "question": "TRUE or FALSE: Bellman-Ford's i-th iteration computes min-weight s-v paths using AT MOST i edges for every v.",
    "options": ["True", "False"],
    "answer": 0,
    "explanation": "TRUE. This is the 'hop-bounded' interpretation. Useful when you have a hop budget (e.g., 'at most k toll stops').",
    "trap": "A favorite recitation / exam tool for constrained shortest-path variants."
},
{
    "id": "g07",
    "topic": "MST",
    "type": "tf",
    "question": "TRUE or FALSE: If all edge weights are DISTINCT in a connected undirected graph, the MST is unique.",
    "options": ["True", "False"],
    "answer": 0,
    "explanation": "TRUE. Cut/cycle properties with strict inequalities force each edge to be uniquely in or out of the MST.",
    "trap": "With ties, multiple MSTs can coexist."
},
{
    "id": "g08",
    "topic": "MST",
    "type": "mcq",
    "question": "CYCLE PROPERTY: in a connected undirected graph with distinct weights, the UNIQUE maximum-weight edge on any cycle C is:",
    "options": [
        "Always in every MST.",
        "Never in any MST.",
        "Sometimes in, sometimes out.",
        "Irrelevant to MST construction.",
    ],
    "answer": 1,
    "explanation": "Cycle property: the strictly heaviest edge on any cycle is never in an MST — you can swap it out for a lighter tree edge to produce a smaller tree.",
    "trap": "Cycle ↔ Cut: these are dual; each forces specific edges out / in."
},
{
    "id": "g09",
    "topic": "MST",
    "type": "tf",
    "question": "TRUE or FALSE: In an undirected graph G with distinct positive weights, the unique s-t path in the MST is always the shortest s-t path in G.",
    "options": ["True", "False"],
    "answer": 1,
    "explanation": "FALSE. Counterexample: triangle s-a-t-s with weights 2, 3, 4. MST = {(s,a),(a,t)} with s-t path length 5. But direct edge (s,t) gives length 4 — shorter.",
    "trap": "MST minimizes TOTAL tree weight; it does NOT minimize pairwise s-t distances."
},
{
    "id": "g10",
    "topic": "Greedy",
    "type": "tf",
    "question": "TRUE or FALSE: 'Earliest-finish-time first' is optimal for UNWEIGHTED interval scheduling (max # non-overlapping intervals).",
    "options": ["True", "False"],
    "answer": 0,
    "explanation": "TRUE. Classic exchange argument: swap greedy's first pick with OPT's first pick — greedy's finishes no later, so the rest of OPT still fits.",
    "trap": "Only for UNWEIGHTED. Weighted interval scheduling needs DP."
},
{
    "id": "g11",
    "topic": "Greedy",
    "type": "mcq",
    "question": "You suspect a greedy rule for some problem is NOT optimal. The best disproof strategy is to:",
    "options": [
        "Find the SMALLEST instance where greedy differs from OPT, showing concrete inputs, greedy output, OPT output.",
        "Generate large random instances and hope greedy fails.",
        "Attempt an exchange argument; if it fails, the greedy is wrong.",
        "Write a reduction to max-flow and compare.",
    ],
    "answer": 0,
    "explanation": "Smallest counterexamples are easiest to verify and communicate. Exam graders typically expect the minimal failing instance.",
    "trap": "'Large random input' is a bad strategy — you may need luck to find the failure, and explaining it is harder."
},
{
    "id": "g12",
    "topic": "Greedy",
    "type": "mcq",
    "question": "You're writing a correctness proof for a greedy algorithm via EXCHANGE ARGUMENT. The structure typically is:",
    "options": [
        "Assume an OPT solution O differs from greedy G at some first-differing step. Show you can swap/modify O to agree with G there without losing value. Iterate ⇒ G is optimal.",
        "Prove greedy is a 2-approximation, then say 'good enough.'",
        "Construct an explicit bijection between greedy and OPT choices.",
        "Show greedy runs in polynomial time — optimality follows.",
    ],
    "answer": 0,
    "explanation": "Standard exchange argument. Variants: 'greedy stays ahead' (show greedy's partial solution dominates OPT's at every step).",
    "trap": "Runtime and correctness are independent — a greedy can be fast AND wrong."
},

# =========================================================================
# DYNAMIC PROGRAMMING / D&C  (~12 Qs)
# =========================================================================
{
    "id": "dp01",
    "topic": "Dynamic Programming",
    "type": "mcq",
    "question": "WEIGHTED INTERVAL SCHEDULING: n intervals sorted by end time; p(j) = largest i<j compatible with j. Correct recurrence for OPT[j] (max weight using intervals 1..j):",
    "options": [
        "OPT[j] = max( v_j + OPT[p(j)],   OPT[j−1] )",
        "OPT[j] = max( v_j + OPT[j−1],   OPT[p(j)] )",
        "OPT[j] = v_j + max( OPT[p(j)],   OPT[j−1] )",
        "OPT[j] = max( v_j + OPT[p(j)−1], OPT[j−1] )",
    ],
    "answer": 0,
    "explanation": "Include j ⇒ v_j + best using compatible earlier intervals = OPT[p(j)]. Exclude j ⇒ OPT[j−1]. Take max.",
    "trap": "Option D has an off-by-one on p(j). Option C wrongly forces inclusion of j."
},
{
    "id": "dp02",
    "topic": "Dynamic Programming",
    "type": "mcq",
    "question": "RECURRENCE DESIGN: You have n plots 1..n; on plot j you may build SMALL (profit s_j, uses only plot j), build BIG (profit b_j, uses plots j, j−1, j−2), or skip. Plots used can't overlap. OPT[j] = max profit using plots 1..j. Correct recurrence:",
    "options": [
        "OPT[j] = max( OPT[j−1],  s_j + OPT[j−1],  b_j + OPT[j−3] )",
        "OPT[j] = max( s_j + OPT[j−1],  b_j + OPT[j−2] )",
        "OPT[j] = max( s_j + OPT[j−1],  b_j + OPT[j−3] )",
        "OPT[j] = s_j + b_j + OPT[j−3]",
    ],
    "answer": 0,
    "explanation": "Three cases: skip (OPT[j−1]), small (s_j + OPT[j−1]), big (b_j + OPT[j−3], since big blocks j, j−1, j−2). Option C silently assumes profits are ≥ 0 so 'skip' is dominated; option A is the fully general form.",
    "trap": "Option B has an off-by-one for 'big' (it takes 3 plots, so the predecessor is j−3 not j−2). Recognize blocking constraints."
},
{
    "id": "dp03",
    "topic": "Dynamic Programming",
    "type": "mcq",
    "question": "LCS recurrence. When x_i ≠ y_j, the correct term is:",
    "options": [
        "OPT[i,j] = max( OPT[i−1, j],  OPT[i, j−1] )",
        "OPT[i,j] = 1 + max( OPT[i−1, j],  OPT[i, j−1] )",
        "OPT[i,j] = OPT[i−1, j−1]",
        "OPT[i,j] = 1 + OPT[i−1, j−1]",
    ],
    "answer": 0,
    "explanation": "Chars differ ⇒ can't include both last chars; drop one side. Don't add 1 (no match).",
    "trap": "Adding 1 is for the MATCH case; confusing the two is the classic LCS recurrence bug."
},
{
    "id": "dp04",
    "topic": "Dynamic Programming",
    "type": "mcq",
    "question": "0/1 KNAPSACK: weights w_i, values v_i, capacity W. OPT[i, c] = max value using first i items with capacity c. When w_i ≤ c:",
    "options": [
        "OPT[i,c] = max( OPT[i−1, c],   v_i + OPT[i−1, c − w_i] )",
        "OPT[i,c] = max( OPT[i−1, c],   v_i + OPT[i,   c − w_i] )",
        "OPT[i,c] = v_i + OPT[i−1, c − w_i]",
        "OPT[i,c] = max( OPT[i, c−1],   v_i + OPT[i−1, c − w_i] )",
    ],
    "answer": 0,
    "explanation": "0/1: take item i ⇒ recurse on i−1 (not i). Option B is UNBOUNDED knapsack. Option C forgets the 'skip' branch.",
    "trap": "0/1 vs unbounded is controlled by whether the take-branch recurses on i−1 (0/1) or i (unbounded)."
},
{
    "id": "dp05",
    "topic": "Dynamic Programming",
    "type": "mcq",
    "question": "LIS: L[i] = length of longest increasing subsequence ENDING at index i. Correct recurrence:",
    "options": [
        "L[i] = 1 + max{ L[j] : j < i, A[j] < A[i] }  (or 1 if no such j)",
        "L[i] = 1 + max{ L[j] : j < i }",
        "L[i] = max( L[i−1], 1 + L[i−1] )",
        "L[i] = 1 + L[i−1] if A[i−1] < A[i] else L[i−1]",
    ],
    "answer": 0,
    "explanation": "Only extend subsequences whose last element is strictly less than A[i]. Option D looks only at the immediate predecessor, missing skippable subsequences.",
    "trap": "LIS final answer is max_i L[i], NOT L[n]."
},
{
    "id": "dp06",
    "topic": "Dynamic Programming",
    "type": "mcq",
    "question": "COIN CHANGE (unlimited supply, min coins): OPT[i] = min coins for value i, with OPT[0]=0 and OPT[negative]=∞. Correct recurrence:",
    "options": [
        "OPT[i] = 1 + min{ OPT[i − w_j] : 1 ≤ j ≤ n }",
        "OPT[i] = min{ OPT[i − w_j] + 1 : w_j ≤ i }  (A and this are equivalent with ∞ convention)",
        "OPT[i] = min( OPT[i−1] + 1,  OPT[i − w_n] + 1 )",
        "A and B are equivalent.",
    ],
    "answer": 3,
    "explanation": "A and B encode the same recurrence — B restricts the inner min to j with w_j ≤ i, A uses the ∞ convention for negative indices. Option C is wrong — it only considers one coin type.",
    "trap": "Option C looks like 'DP' but is a greedy-in-disguise error."
},
{
    "id": "dp07",
    "topic": "Dynamic Programming",
    "type": "mcq",
    "question": "ROAD-TRIP DP: you're at location 0, must reach n. You can drive up to k locations per day; paying d[i] to stay overnight at location i. OPT[i] = min total cost to sleep at i. Correct recurrence:",
    "options": [
        "OPT[i] = d[i] + min{ OPT[i − j] : 1 ≤ j ≤ min(k, i) },  OPT[0] = 0",
        "OPT[i] = d[i] + OPT[i − k]",
        "OPT[i] = min{ d[i] + OPT[i − j] : 1 ≤ j ≤ k }",
        "OPT[i] = min{ OPT[i−j] : 1 ≤ j ≤ k } + d[i−1]",
    ],
    "answer": 0,
    "explanation": "You pay d[i] at sleep-stop i regardless. The previous sleep was j steps back for some j ∈ {1..k}, capped at i. Option B forces j = k.",
    "trap": "The subtle min(k, i) bound matters at small i."
},
{
    "id": "dp08",
    "topic": "Dynamic Programming",
    "type": "mcq",
    "question": "RECURRENCE DESIGN: strings A[1..n], B[1..m]. Let E[i,j] = min edit distance between A[1..i] and B[1..j] (ops: insert/delete/substitute, each cost 1). Correct recurrence:",
    "options": [
        "E[i,j] = min( E[i−1,j] + 1,  E[i,j−1] + 1,  E[i−1,j−1] + [A[i] ≠ B[j]] )",
        "E[i,j] = min( E[i−1,j],  E[i,j−1],  E[i−1,j−1] ) + 1",
        "E[i,j] = min( E[i−1,j] + 1,  E[i,j−1] + 1,  E[i−1,j−1] )",
        "E[i,j] = E[i−1,j−1] + [A[i] ≠ B[j]]",
    ],
    "answer": 0,
    "explanation": "Three ops: delete (E[i−1,j]+1), insert (E[i,j−1]+1), substitute or match (E[i−1,j−1] + 0 or 1). Option C forgets to charge when chars differ.",
    "trap": "The diagonal's cost DEPENDS on whether A[i] = B[j]. Missing that is a common slip."
},
{
    "id": "dp09",
    "topic": "Dynamic Programming",
    "type": "mcq",
    "question": "SUBPROBLEM DESIGN: you want a DP for 'LONGEST PALINDROMIC SUBSEQUENCE of S[1..n]'. What is the natural DP dimension?",
    "options": [
        "1D: L[i] = length of LPS of S[1..i].",
        "2D: L[i,j] = length of LPS of S[i..j].",
        "1D: L[i] = length of LPS CENTERED at i.",
        "3D: L[i,j,k] for start, end, and last-character used.",
    ],
    "answer": 1,
    "explanation": "LPS subproblems are natural over substring endpoints. L[i,j] = L[i+1, j−1] + 2 if S[i]=S[j], else max(L[i+1,j], L[i,j−1]).",
    "trap": "1D misses the symmetric structure. 3D over-parameterizes — length depends only on [i,j]."
},
{
    "id": "dp10",
    "topic": "Dynamic Programming",
    "type": "mcq",
    "question": "SHORT-ANSWER STYLE: To prove a DP recurrence CORRECT, the standard argument structure is:",
    "options": [
        "Enumerate all possible 'last decisions' at the current subproblem. Argue each choice leaves a smaller subproblem that is optimally solved by the recurrence. Take the best over choices.",
        "Show the DP runs in polynomial time.",
        "Exhibit a specific input where the DP works.",
        "Rely on the Master Theorem.",
    ],
    "answer": 0,
    "explanation": "Standard 'optimal substructure' proof: there are finitely many last choices; each reduces to a strictly smaller subproblem; the recurrence takes the best.",
    "trap": "Runtime and correctness are independent. Single-input verification doesn't imply correctness."
},
{
    "id": "dc01",
    "topic": "Divide & Conquer",
    "type": "mcq",
    "question": "T(n) = 2 T(n/2) + n²  solves to:",
    "options": [
        "Θ(n²)",
        "Θ(n² log n)",
        "Θ(n log n)",
        "Θ(n^(log₂ 3))",
    ],
    "answer": 0,
    "explanation": "Master Theorem Case 3: f(n) = n² > n^(log₂ 2) = n. Regularity holds. T(n) = Θ(f(n)) = Θ(n²).",
    "trap": "Case 3: the non-recursive work dominates. Don't mistakenly pick Θ(n² log n) unless it's Case 2 (balanced)."
},
{
    "id": "dc02",
    "topic": "Divide & Conquer",
    "type": "mcq",
    "question": "T(n) = T(4n/5) + T(n/5) + n  solves to:",
    "options": [
        "Θ(n)",
        "Θ(n log n)",
        "Θ(n^1.16)",
        "Θ(n²)",
    ],
    "answer": 1,
    "explanation": "Recursion-tree analysis: subproblem sizes sum to n at each level ⇒ Θ(n) work per level. Tree depth along deep branch = log_{5/4} n = Θ(log n). Total = Θ(n log n).",
    "trap": "Vanilla Master Theorem fails here (unequal subproblem sizes). Use the recursion-tree method. This is the median-of-medians style recurrence."
},

# =========================================================================
# MASTER THEOREM / ASYMPTOTICS (supporting DP & D&C) (~4 Qs)
# =========================================================================
{
    "id": "mt01",
    "topic": "Master Theorem",
    "type": "mcq",
    "question": "T(n) = 2 T(n/4) + √n solves to:",
    "options": [
        "Θ(√n)",
        "Θ(√n · log n)",
        "Θ(n)",
        "Θ(log n)",
    ],
    "answer": 1,
    "explanation": "a=2, b=4, d=1/2. a/b^d = 2 / 4^0.5 = 2/2 = 1 → Case 2 (balanced) → Θ(n^d log n) = Θ(√n log n).",
    "trap": "Case 2 adds a log factor. Students often pick Θ(√n)."
},
{
    "id": "mt02",
    "topic": "Master Theorem",
    "type": "mcq",
    "question": "T(n) = 4 T(n/2) + n² log n.  The tightest bound is:",
    "options": [
        "Θ(n²)",
        "Θ(n² log n)",
        "Θ(n² log² n)",
        "Master Theorem gives Θ(n² log n) directly.",
    ],
    "answer": 2,
    "explanation": "Level ℓ: 4^ℓ subproblems of size n/2^ℓ, work per level = 4^ℓ · (n/2^ℓ)² · log(n/2^ℓ) = n² · log(n/2^ℓ). Sum over ℓ=0..log n ⇒ Θ(n² · log² n).",
    "trap": "Straight Master Theorem fails (extra log factor, not polynomially larger). Use the recursion tree."
},
{
    "id": "mt03",
    "topic": "Master Theorem",
    "type": "mcq",
    "question": "DP RUNTIME ANALYSIS: you fill a 2D DP table of size n × n; each entry uses O(n) work (a min/max over ≤ n previous entries). Total runtime?",
    "options": [
        "Θ(n²)",
        "Θ(n³)",
        "Θ(n² log n)",
        "Θ(n)",
    ],
    "answer": 1,
    "explanation": "n² subproblems × O(n) each = Θ(n³). This is the matrix-chain / parenthesization / LPS-style runtime.",
    "trap": "This is Matrix-Chain/ Parenthesization / Optimal-BST / ... a very common DP runtime pattern."
},
{
    "id": "mt04",
    "topic": "Asymptotics",
    "type": "tf",
    "question": "TRUE or FALSE: log f(n) = O(log g(n)) implies f(n) = O(g(n)) (for positive monotone-increasing f, g).",
    "options": ["True", "False"],
    "answer": 1,
    "explanation": "FALSE. Counterexample: f(n) = n², g(n) = n. log f = 2 log n = O(log g) but f = n² is NOT O(n).",
    "trap": "The forward direction (f = O(g) ⇒ log f = O(log g)) holds; the CONVERSE fails. Classic trap."
},

]


# ---------------------------------------------------------------------------
# UI
# ---------------------------------------------------------------------------

st.set_page_config(page_title="CS 3000 Final Drill", layout="wide")

TOPICS = sorted(set(q["topic"] for q in QUESTIONS))

# Weight topics to match the ~60/20/20 exam split.
# Relative sampling weights; flow-heavy. Only used when "weighted" mode is on.
TOPIC_WEIGHTS = {
    "Network Flow":         2.0,
    "Flow Applications":    2.0,
    "Flow Design":          2.0,
    "MST":                  0.5,
    "Bellman-Ford":         0.4,
    "Dijkstra":             0.5,
    "BFS/DFS":              0.4,
    "Greedy":               0.5,
    "Dynamic Programming":  0.8,
    "Divide & Conquer":     0.6,
    "Master Theorem":       0.5,
    "Asymptotics":          0.3,
}


def init_state():
    if "deck" not in st.session_state:
        st.session_state.deck = None
    if "idx" not in st.session_state:
        st.session_state.idx = 0
    if "answers" not in st.session_state:
        st.session_state.answers = {}
    if "submitted" not in st.session_state:
        st.session_state.submitted = {}
    if "mode" not in st.session_state:
        st.session_state.mode = "setup"
    if "selected_topics" not in st.session_state:
        st.session_state.selected_topics = TOPICS[:]
    if "deck_size" not in st.session_state:
        st.session_state.deck_size = 25
    if "weighted" not in st.session_state:
        st.session_state.weighted = True

init_state()


def build_deck(size, topics, weighted):
    pool = [q for q in QUESTIONS if q["topic"] in topics]
    if not pool:
        return []
    if weighted:
        weights = [TOPIC_WEIGHTS.get(q["topic"], 0.3) for q in pool]
        # random.choices allows repeats — we want unique, so do weighted sample w/o replacement
        deck = []
        remaining = list(pool)
        rem_w = list(weights)
        k = min(size, len(pool))
        for _ in range(k):
            total = sum(rem_w)
            if total == 0:
                break
            r = random.random() * total
            cum = 0.0
            for i, w in enumerate(rem_w):
                cum += w
                if r <= cum:
                    deck.append(remaining.pop(i))
                    rem_w.pop(i)
                    break
        return deck
    else:
        random.shuffle(pool)
        return pool[:size]


# ---------------- Sidebar ----------------
with st.sidebar:
    st.title("CS 3000 Final Drill")
    st.caption("Thinking-skill MCQ/TF for the short-answer + recurrence/algorithm-construction final.")

    st.markdown("### Deck setup")
    st.session_state.deck_size = st.slider(
        "Number of questions", min_value=5, max_value=len(QUESTIONS),
        value=min(25, len(QUESTIONS)), step=1
    )
    st.session_state.weighted = st.checkbox(
        "Weight by exam distribution (~60% flow, 20% graphs/greedy, 20% DP & D&C)",
        value=True
    )

    st.markdown("### Topics")
    cols = st.columns(2)
    new_topics = []
    for i, t in enumerate(TOPICS):
        with cols[i % 2]:
            if st.checkbox(t, value=(t in st.session_state.selected_topics), key=f"topic_{t}"):
                new_topics.append(t)
    st.session_state.selected_topics = new_topics

    st.markdown("---")
    if st.button("🎲 Start / New deck", type="primary", use_container_width=True):
        st.session_state.deck = build_deck(
            st.session_state.deck_size,
            st.session_state.selected_topics,
            st.session_state.weighted,
        )
        st.session_state.idx = 0
        st.session_state.answers = {}
        st.session_state.submitted = {}
        st.session_state.mode = "quiz"
        st.rerun()

    if st.session_state.deck:
        if st.button("📊 Show summary", use_container_width=True):
            st.session_state.mode = "summary"
            st.rerun()
        if st.button("🔄 Reset", use_container_width=True):
            st.session_state.deck = None
            st.session_state.mode = "setup"
            st.rerun()


# ---------------- Main area ----------------

def render_setup():
    st.title("📘 CS 3000 — Final Exam Drill")
    st.markdown(
        """
Thinking-skill practice for the final. Emphasizes **recurrence construction**,
**reduction design**, and the kind of **short-answer / open-ended** reasoning
that the exam asks you to articulate.

**Exam mix targeted:** ~60% network flow · ~20% graphs/greedy · ~20% DP & D&C.

**Excluded** (not on the final): Kahn's algorithm, NP-completeness, Huffman coding,
heap internals, specific MergeSort comparison counts, Karatsuba trivia.

**Focuses on:**
- Flow reductions: bipartite matching, node/vertex cuts, project selection, assignment with lower bounds, disjoint paths, multi-source/sink, image segmentation, baseball elimination
- Residual graphs: forward + backward edges, min-cut recovery via residual BFS, "crucial edge" characterization
- Reduction proof structure (forward + backward mappings, integrality)
- MST cycle/cut properties, Dijkstra scaled vs shifted weights
- DP recurrence design: choosing subproblem dimensions, handling blocking constraints, avoiding off-by-ones
- Exchange arguments for greedy correctness / disproof
- Master Theorem edge cases (Case 2 balanced, extra log factors, recursion-tree analysis)

Configure a deck in the sidebar and click **Start**.

> **Tip:** ~60% of your study time should match the exam weighting. Use the sidebar
> to focus drills on weaker topics when you spot them.
        """
    )

    st.subheader("Question bank by topic")
    counts = {}
    for q in QUESTIONS:
        counts[q["topic"]] = counts.get(q["topic"], 0) + 1
    for t in sorted(counts):
        st.write(f"- **{t}** — {counts[t]} question{'s' if counts[t] != 1 else ''}")


def render_question(q, qnum, total):
    st.markdown(f"### Question {qnum} of {total}  ·  *{q['topic']}*  ·  `{q['type'].upper()}`")

    # Render question — preserve code fences
    parts = q["question"].split("```")
    for i, part in enumerate(parts):
        if i % 2 == 0:
            if part.strip():
                st.markdown(part)
        else:
            st.code(part.strip("\n"), language=None)

    qid = q["id"]
    submitted = st.session_state.submitted.get(qid, False)

    # Offer options
    chosen = st.radio(
        "Select your answer:",
        options=list(range(len(q["options"]))),
        format_func=lambda i: q["options"][i],
        index=st.session_state.answers.get(qid, None) if qid in st.session_state.answers else None,
        key=f"radio_{qid}",
        disabled=submitted,
    )

    col_a, col_b, col_c = st.columns([1, 1, 3])

    with col_a:
        if not submitted:
            if st.button("Submit", key=f"submit_{qid}", type="primary"):
                if chosen is None:
                    st.warning("Pick an option first.")
                else:
                    st.session_state.answers[qid] = chosen
                    st.session_state.submitted[qid] = True
                    st.rerun()

    with col_b:
        if submitted:
            if st.button("Reveal again", key=f"re_{qid}"):
                pass  # noop, just keep showing

    # Feedback
    if submitted:
        user_ans = st.session_state.answers[qid]
        correct = q["answer"]
        if user_ans == correct:
            st.success(f"✅ Correct!  ({q['options'][correct]})")
        else:
            st.error(f"❌ Incorrect.  You picked: **{q['options'][user_ans]}**")
            st.info(f"Correct answer: **{q['options'][correct]}**")

        with st.expander("💡 Explanation", expanded=True):
            st.markdown(q["explanation"])
            if q.get("trap"):
                st.markdown(f"**Trap note:** {q['trap']}")

    # Navigation
    st.markdown("---")
    nav1, nav2, nav3 = st.columns([1, 1, 1])
    with nav1:
        if st.button("⬅ Previous", disabled=(qnum == 1), use_container_width=True):
            st.session_state.idx -= 1
            st.rerun()
    with nav2:
        if st.button("Skip →", disabled=(qnum == total), use_container_width=True):
            st.session_state.idx += 1
            st.rerun()
    with nav3:
        if st.button("Next ➡", disabled=(qnum == total), use_container_width=True, type="primary"):
            st.session_state.idx += 1
            st.rerun()

    if qnum == total and submitted:
        st.markdown("### 🎉 End of deck")
        if st.button("📊 See summary", type="primary"):
            st.session_state.mode = "summary"
            st.rerun()


def render_summary():
    deck = st.session_state.deck
    st.title("📊 Summary")

    correct = 0
    wrong = []
    unanswered = []
    for q in deck:
        qid = q["id"]
        if qid not in st.session_state.submitted:
            unanswered.append(q)
        elif st.session_state.answers[qid] == q["answer"]:
            correct += 1
        else:
            wrong.append(q)

    total = len(deck)
    answered = total - len(unanswered)
    pct = (correct / answered * 100) if answered else 0

    col1, col2, col3 = st.columns(3)
    col1.metric("Correct", f"{correct}/{total}")
    col2.metric("Accuracy (of answered)", f"{pct:.1f}%")
    col3.metric("Unanswered", len(unanswered))

    # Topic breakdown
    st.subheader("By topic")
    topic_stats = {}
    for q in deck:
        t = q["topic"]
        if t not in topic_stats:
            topic_stats[t] = {"correct": 0, "total": 0}
        topic_stats[t]["total"] += 1
        qid = q["id"]
        if qid in st.session_state.submitted and st.session_state.answers[qid] == q["answer"]:
            topic_stats[t]["correct"] += 1

    for t in sorted(topic_stats):
        s = topic_stats[t]
        bar = "█" * s["correct"] + "░" * (s["total"] - s["correct"])
        st.write(f"`{bar}`  **{t}** — {s['correct']}/{s['total']}")

    if wrong:
        st.subheader("🔎 Review the ones you missed")
        for q in wrong:
            with st.expander(f"[{q['topic']}] {q['question'][:90]}..."):
                st.markdown(q["question"])
                user = st.session_state.answers[q["id"]]
                st.error(f"Your answer: {q['options'][user]}")
                st.success(f"Correct: {q['options'][q['answer']]}")
                st.markdown(f"**Explanation:** {q['explanation']}")
                if q.get("trap"):
                    st.markdown(f"**Trap:** {q['trap']}")

    st.markdown("---")
    if st.button("🎲 New deck"):
        st.session_state.deck = build_deck(
            st.session_state.deck_size,
            st.session_state.selected_topics,
            st.session_state.weighted,
        )
        st.session_state.idx = 0
        st.session_state.answers = {}
        st.session_state.submitted = {}
        st.session_state.mode = "quiz"
        st.rerun()


# ---- Dispatch ----
if st.session_state.mode == "setup" or st.session_state.deck is None:
    render_setup()
elif st.session_state.mode == "summary":
    render_summary()
else:
    deck = st.session_state.deck
    if not deck:
        st.warning("No questions match your filters.")
    else:
        idx = min(st.session_state.idx, len(deck) - 1)
        render_question(deck[idx], idx + 1, len(deck))
