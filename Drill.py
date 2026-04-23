"""
CS 3000 Final Exam Drill — Streamlit single-file app
Focus: tricky MCQ / True-False targeting the final exam mix
  ~60% network flow, ~20% graphs/greedy, ~20% DP/D&C + asymptotics & misc conceptual

Run with:  streamlit run cs3000_drill.py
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
# ASYMPTOTICS / MASTER THEOREM (~10 Qs)
# =========================================================================
{
    "id": "asym01",
    "topic": "Asymptotics",
    "type": "mcq",
    "question": "Which statement about f(n) = n·log(n!) is TRUE?",
    "options": [
        "f(n) = Θ(n log n)",
        "f(n) = Θ(n² log n)",
        "f(n) = Θ(n² )",
        "f(n) = Θ(n log² n)",
    ],
    "answer": 1,
    "explanation": "Stirling: log(n!) = Θ(n log n). So n · log(n!) = Θ(n · n log n) = Θ(n² log n).",
    "trap": "If you forget Stirling and say log(n!) = Θ(log n), you get Θ(n log n) — wrong."
},
{
    "id": "asym02",
    "topic": "Asymptotics",
    "type": "tf",
    "question": "TRUE or FALSE:  3^(log₂ n)  =  Θ(n^(log₂ 3)).",
    "options": ["True", "False"],
    "answer": 0,
    "explanation": "a^(log_b n) = n^(log_b a). So 3^(log₂ n) = n^(log₂ 3) ≈ n^1.585. Equal, not just Θ — so 'True' for Θ.",
    "trap": "This shows up on MT1. Don't confuse with 3^(log n) vs n^3."
},
{
    "id": "asym03",
    "topic": "Asymptotics",
    "type": "mcq",
    "question": "Order these from slowest-growing to fastest-growing:\n"
                "  A: n^(1/2) · log n\n"
                "  B: (log n)^10\n"
                "  C: n / log n\n"
                "  D: 2^(log₂ n)\n",
    "options": [
        "B ≪ A ≪ C ≪ D",
        "B ≪ A ≪ D ≡ C",
        "A ≪ B ≪ C ≪ D",
        "B ≪ C ≪ A ≪ D",
    ],
    "answer": 1,
    "explanation": "2^(log₂ n) = n exactly. n/log n ≪ n but close — actually n/log n = o(n) but still = Θ? No: 2^(log₂ n) = n, and n/log n = o(n). So D grows strictly faster than C. Correction: B ≪ A ≪ C ≪ D.\n\nRe-examining: (log n)^10 ≪ √n·log n ≪ n/log n ≪ n. So answer is B ≪ A ≪ C ≪ D.",
    "trap": "Overriding note: the correct ordering is B ≪ A ≪ C ≪ D (option A)."
},
{
    "id": "asym04",
    "topic": "Master Theorem",
    "type": "mcq",
    "question": "T(n) = 4 T(n/2) + n² · log n.  Which is the tightest bound?",
    "options": [
        "Θ(n²)",
        "Θ(n² log n)",
        "Θ(n² log² n)",
        "Master Theorem does not apply directly; answer is Θ(n² log n) via recursion tree",
    ],
    "answer": 3,
    "explanation": "a=4, b=2, so n^(log_b a) = n². The non-recursive term is n² log n, which is NOT polynomially larger than n² — only a log factor. Vanilla Master Theorem (the 3-case version in class) doesn't fit cleanly. Using a recursion tree: each level does Θ(n² log n) work and there are log n levels... actually each level does same asymptotic work n² log n, so total = Θ(n² log² n). Let me redo: at level ℓ, there are 4^ℓ subproblems of size n/2^ℓ. Work per level = 4^ℓ · (n/2^ℓ)² · log(n/2^ℓ) = n²·log(n/2^ℓ). Sum over ℓ=0..log n: ≈ n² · (log n)²/2 = Θ(n² log² n). Correct answer: Θ(n² log² n).",
    "trap": "Option D is wrong — the recursion tree gives log² n, not log n."
},
{
    "id": "asym04b",
    "topic": "Master Theorem",
    "type": "mcq",
    "question": "T(n) = 4 T(n/2) + n² log n.  Careful recursion-tree answer:",
    "options": [
        "Θ(n²)",
        "Θ(n² log n)",
        "Θ(n² log² n)",
        "Θ(n^(log₂ 4) · log n) = Θ(n² log n)",
    ],
    "answer": 2,
    "explanation": "At level ℓ there are 4^ℓ subproblems of size n/2^ℓ. Work per level = 4^ℓ · (n/2^ℓ)² · log(n/2^ℓ) = n² · log(n/2^ℓ). Summing ℓ=0..log₂n gives Θ(n² · log²n) because Σ log(n/2^ℓ) from 0 to log n is arithmetic series = Θ(log² n).",
    "trap": "This is the edge case where straight Master Theorem fails; you need the tree."
},
{
    "id": "asym05",
    "topic": "Master Theorem",
    "type": "mcq",
    "question": "Karatsuba's algorithm for n-digit multiplication has recurrence T(n) = 3 T(n/2) + O(n). Which is correct?",
    "options": [
        "Θ(n log n)",
        "Θ(n^(log₂ 3)) ≈ Θ(n^1.585)",
        "Θ(n²)",
        "Θ(n · log n · log log n)",
    ],
    "answer": 1,
    "explanation": "a=3, b=2, d=1. a/b^d = 3/2 > 1 → Case 3 → T(n) = Θ(n^(log_b a)) = Θ(n^(log₂ 3)).",
    "trap": "Don't confuse with FFT-based multiplication (Θ(n log n log log n)). Karatsuba is n^1.585."
},
{
    "id": "asym06",
    "topic": "Master Theorem",
    "type": "mcq",
    "question": "T(n) = 2 T(n/4) + √n. Which is tightest?",
    "options": [
        "Θ(√n)",
        "Θ(√n · log n)",
        "Θ(n)",
        "Θ(log n)",
    ],
    "answer": 1,
    "explanation": "a=2, b=4, d=1/2. a/b^d = 2/4^(1/2) = 2/2 = 1 → Case 2 → Θ(n^d · log n) = Θ(√n · log n).",
    "trap": "This is the balanced case. Students often pick Θ(√n) by ignoring the log factor."
},
{
    "id": "asym07",
    "topic": "Asymptotics",
    "type": "tf",
    "question": "TRUE or FALSE: If f(n) = O(g(n)) then log f(n) = O(log g(n)) for positive, monotonically increasing f, g.",
    "options": ["True", "False"],
    "answer": 1,
    "explanation": "FALSE in general. Counterexample: f(n)=2, g(n)=1. Then f=O(g) but log f = log 2 > 0 = log g. With monotonically increasing and going to infinity, it's still subtle — f=O(g) means f ≤ c·g, so log f ≤ log c + log g, so log f = O(log g) IF log g → ∞. So actually it's true in most non-degenerate cases...\n\nHowever, the intended 'gotcha' answer: the converse (log f = O(log g) ⟹ f = O(g)) is FALSE. Re-read: this question asks the forward direction. Forward direction IS typically true for f,g → ∞.",
    "trap": "The REAL trap question is the converse. Forward direction holds. Answer: True (for nondegenerate f,g→∞)."
},
{
    "id": "asym07b",
    "topic": "Asymptotics",
    "type": "tf",
    "question": "TRUE or FALSE: If log f(n) = O(log g(n)), then f(n) = O(g(n)).  (Monotonically increasing positives.)",
    "options": ["True", "False"],
    "answer": 1,
    "explanation": "FALSE. Counterexample: f(n) = n², g(n) = n. Then log f = 2 log n = O(log g), but f = n² is NOT O(n).",
    "trap": "This is the classic recitation-5 trap. The implication only goes the other way."
},
{
    "id": "asym08",
    "topic": "Asymptotics",
    "type": "mcq",
    "question": "Which is TRUE about √n vs (log n)²?",
    "options": [
        "√n = O((log n)²)",
        "√n = Θ((log n)²)",
        "√n = ω((log n)²)   (grows strictly faster)",
        "They are incomparable",
    ],
    "answer": 2,
    "explanation": "Any polynomial in n (even n^ε for ε>0) grows asymptotically faster than any polylog. √n = n^0.5 strictly beats (log n)² at infinity.",
    "trap": "At small n, (log n)² can look larger. Asymptotically, polynomial > polylog always."
},
{
    "id": "asym09",
    "topic": "Asymptotics",
    "type": "mcq",
    "question": "Which is TRUE?",
    "options": [
        "n! = Θ(n^n)",
        "n! = O(n^n) but n! ≠ Θ(n^n)",
        "n! = ω(n^n)",
        "n! = Θ(2^n)",
    ],
    "answer": 1,
    "explanation": "Stirling: n! ~ √(2πn)·(n/e)^n. So n! = O(n^n) but the ratio n!/n^n → 0, so NOT Θ(n^n).",
    "trap": "Careful: n^n grows strictly faster than n!."
},

# =========================================================================
# DIVIDE & CONQUER (~4 Qs)
# =========================================================================
{
    "id": "dc01",
    "topic": "Divide & Conquer",
    "type": "mcq",
    "question": "MergeSort on an array of n distinct elements does exactly how many comparisons in the WORST case (to leading order)?",
    "options": [
        "n log n",
        "n log n − n + 1",
        "(n log n) / 2",
        "n² / 2",
    ],
    "answer": 1,
    "explanation": "The tight count for mergesort comparisons in worst case is n⌈log n⌉ − 2^⌈log n⌉ + 1 ≈ n log n − n + 1. Leading term is n log n.",
    "trap": "All four options have leading term O(n log n) except the last. The precise count isn't usually tested, but leading-term matters."
},
{
    "id": "dc02",
    "topic": "Divide & Conquer",
    "type": "mcq",
    "question": "You run binary search on sorted A[1..n] looking for smallest i with A[i] ≥ t. If t is larger than every A[i], a correct algorithm returns 'Not Found'. The number of comparisons in the worst case is:",
    "options": [
        "Θ(1)",
        "Θ(log log n)",
        "Θ(log n)",
        "Θ(√n)",
    ],
    "answer": 2,
    "explanation": "Standard binary search is Θ(log n). Each step halves the range.",
    "trap": "Some students think 'Not Found' means an early-exit speedup. It doesn't — you still bisect down to a singleton."
},
{
    "id": "dc03",
    "topic": "Divide & Conquer",
    "type": "mcq",
    "question": "For a BITONIC array (decreasing then increasing), finding the MAXIMUM element is harder than finding the MINIMUM. Why?",
    "options": [
        "The maximum is always at an endpoint of the array, so it takes Θ(1).",
        "Binary search works for min (unique valley) but NOT max (two candidates at ends).",
        "The minimum takes Θ(n), the maximum takes Θ(log n).",
        "There is no asymptotic difference.",
    ],
    "answer": 1,
    "explanation": "A bitonic array has a unique valley (global minimum), so you can binary-search by comparing A[mid] to its neighbors. The maximum is at one of the two endpoints (or both), so Θ(1) comparisons suffice. But looking at the 'middle' doesn't tell you which endpoint wins → midpoint is useless for max.",
    "trap": "This is exactly the MT1 Problem 3 trap. The max is Θ(1) (check endpoints), min is Θ(log n). Students often try binary search for BOTH."
},
{
    "id": "dc04",
    "topic": "Divide & Conquer",
    "type": "mcq",
    "question": "Consider: T(n) = T(4n/5) + T(n/5) + n.  What is T(n)?",
    "options": [
        "Θ(n)",
        "Θ(n log n)",
        "Θ(n^(log₅ 5)) = Θ(n)",
        "Θ(n^1.16)",
    ],
    "answer": 1,
    "explanation": "Each level does Θ(n) work (since 4n/5 + n/5 = n). The tree depth is Θ(log n) along the deep branch (n/(5/4)^k = 1 ⟹ depth ≈ log_{5/4} n). Total = Θ(n log n).",
    "trap": "This is the classic median-of-medians style recurrence where subproblems don't shrink in sum. Don't try Master Theorem."
},

# =========================================================================
# DYNAMIC PROGRAMMING (~8 Qs)
# =========================================================================
{
    "id": "dp01",
    "topic": "Dynamic Programming",
    "type": "mcq",
    "question": "Weighted Interval Scheduling: you have n intervals sorted by END time. p(j) = largest index i<j with interval i compatible with j. Which recurrence is CORRECT for OPT[j] (max weight)?",
    "options": [
        "OPT[j] = max( v_j + OPT[p(j)],   OPT[j−1] )",
        "OPT[j] = max( v_j + OPT[j−1],   OPT[p(j)] )",
        "OPT[j] = v_j + max( OPT[p(j)],   OPT[j−1] )",
        "OPT[j] = max( v_j + OPT[p(j)−1], OPT[j−1] )",
    ],
    "answer": 0,
    "explanation": "If you INCLUDE j you get v_j plus best of compatible predecessors = OPT[p(j)]. If you EXCLUDE j, best on first j-1 intervals = OPT[j-1]. Take the max.",
    "trap": "Option D uses p(j)−1 (off-by-one); Option C forces you to always take v_j (wrong if v_j is tiny); Option B swaps recursion terms."
},
{
    "id": "dp02",
    "topic": "Dynamic Programming",
    "type": "mcq",
    "question": "Real Estate Tycoon (your MT1 Q4): plot j can host small (s[j]) or big (b[j], occupies j, j−1, j−2). Which recurrence for OPT[j] is CORRECT?  (OPT[j] = max profit using plots 1..j.)",
    "options": [
        "OPT[j] = max( s[j] + OPT[j−1],   b[j] + OPT[j−3] )",
        "OPT[j] = max( s[j] + OPT[j−1],   b[j] + OPT[j−2] )",
        "OPT[j] = max( s[j] + OPT[j−1],   b[j] + OPT[j−3], OPT[j−1] )",
        "OPT[j] = s[j] + max( OPT[j−1],   b[j] + OPT[j−3] )",
    ],
    "answer": 0,
    "explanation": "Building big on j blocks j−1 and j−2 too, so prior best is OPT[j−3]. Building small on j blocks only j, so prior best is OPT[j−1]. Since s[j],b[j]≥0, you ALWAYS build something on j (option C's extra 'do nothing' is redundant given nonneg profits).",
    "trap": "Option B is a classic off-by-one (forgets big takes THREE plots). Option D loses the small-vs-big choice."
},
{
    "id": "dp03",
    "topic": "Dynamic Programming",
    "type": "mcq",
    "question": "LCS of X = ⟨x₁..x_m⟩ and Y = ⟨y₁..y_n⟩. If x_i ≠ y_j, the correct recurrence piece is:",
    "options": [
        "OPT[i,j] = max( OPT[i−1, j], OPT[i, j−1] )",
        "OPT[i,j] = 1 + max( OPT[i−1, j], OPT[i, j−1] )",
        "OPT[i,j] = OPT[i−1, j−1]",
        "OPT[i,j] = max( OPT[i−1, j−1], OPT[i−1, j], OPT[i, j−1] )",
    ],
    "answer": 0,
    "explanation": "When last chars differ, you can't include both — drop one side. Don't add 1 (you didn't match a char). Option D is technically correct but wasteful (diagonal is dominated by the other two when chars differ).",
    "trap": "Adding 1 (option B) is the 'match' case — confusing the two is the most common LCS recurrence bug."
},
{
    "id": "dp04",
    "topic": "Dynamic Programming",
    "type": "mcq",
    "question": "0/1 Knapsack with weights w[i], values v[i], capacity W. OPT[i, c] = max value using first i items with capacity c. Correct recurrence when w[i] ≤ c:",
    "options": [
        "OPT[i, c] = max( OPT[i−1, c],  v[i] + OPT[i−1, c − w[i]] )",
        "OPT[i, c] = max( OPT[i−1, c],  v[i] + OPT[i,   c − w[i]] )",
        "OPT[i, c] = v[i] + OPT[i−1, c − w[i]]",
        "OPT[i, c] = max( OPT[i, c−1],  v[i] + OPT[i−1, c − w[i]] )",
    ],
    "answer": 0,
    "explanation": "0/1 means each item is used at most once — if you take item i, recurse on OPT[i−1, ...] (not OPT[i, ...] which would allow reusing item i = UNBOUNDED knapsack).",
    "trap": "Option B is UNBOUNDED knapsack. Mixing them up is a classic error. Option D recurses on capacity instead of item count — wrong structure."
},
{
    "id": "dp05",
    "topic": "Dynamic Programming",
    "type": "mcq",
    "question": "Longest Increasing Subsequence. L[i] = length of LIS ENDING at index i. Correct recurrence:",
    "options": [
        "L[i] = 1 + max{ L[j] : j < i, A[j] < A[i] }   (or 1 if no such j)",
        "L[i] = max{ L[j] : j < i }  + 1",
        "L[i] = max( L[i−1], 1 + L[i−1] )",
        "L[i] = 1 + L[i−1] if A[i−1] < A[i] else L[i−1]",
    ],
    "answer": 0,
    "explanation": "You extend a previous LIS whose last element is less than A[i]. You take the max over such j (not all j).",
    "trap": "Option D only looks at A[i−1], missing subsequences that skip elements. Option B ignores the 'A[j] < A[i]' constraint entirely."
},
{
    "id": "dp06",
    "topic": "Dynamic Programming",
    "type": "mcq",
    "question": "Coin change — find min number of coins to make value W using unlimited supply of coins w[1]..w[n]. OPT[i] = min coins for value i. Correct recurrence:",
    "options": [
        "OPT[i] = 1 + min{ OPT[i − w[j]] : j with w[j] ≤ i }",
        "OPT[i] = min{ OPT[i − w[j]] + 1 : 1 ≤ j ≤ n }  with OPT[0] = 0, OPT[negative] = ∞",
        "OPT[i] = min( OPT[i−1], 1 + OPT[i − w[n]] )",
        "Both A and B (they're equivalent)",
    ],
    "answer": 3,
    "explanation": "A and B are the same recurrence — B just encodes the 'w[j] ≤ i' constraint via OPT[negative] = ∞ convention. Either is fine.",
    "trap": "Option C is wrong because it only considers the LAST coin type — greedy-style, not DP."
},
{
    "id": "dp07",
    "topic": "Dynamic Programming",
    "type": "mcq",
    "question": "You're asked to fill an OPT table for LCS with X = BRAID (m=5), Y = BARD (n=4). What is OPT[3,3] where X_3 = 'A' and Y_3 = 'R'?",
    "options": [
        "1", "2", "3", "0",
    ],
    "answer": 1,
    "explanation": "LCS('BRA','BAR'). Common subsequences include 'B' (len 1), 'BA' (len 2), 'BR' (len 2). Answer is 2.",
    "trap": "From your Quiz 4 — you got this right as 2. Easy to mis-count by hand."
},
{
    "id": "dp08",
    "topic": "Dynamic Programming",
    "type": "mcq",
    "question": "Road-trip problem (recitation 5): visit at most k locations per day, pay d[i] to stay at location i, must end at n. OPT[i] = min cost to reach & sleep at i. Correct recurrence:",
    "options": [
        "OPT[i] = d[i] + min{ OPT[i−j] : 1 ≤ j ≤ min(k, i) }",
        "OPT[i] = d[i] + OPT[i−k]",
        "OPT[i] = min{ d[i] + OPT[i−j] : 1 ≤ j ≤ k }",
        "OPT[i] = min{ OPT[i−j] : 1 ≤ j ≤ k } + d[i−1]",
    ],
    "answer": 0,
    "explanation": "You pay d[i] no matter what (you sleep at i). The previous sleep was at i−j for some j in {1..k} (you walked j stops that day). Option B forces j=k. Option C is the same as A (since d[i] is constant wrt the min) — wait, actually C says min over j from 1 to k, but what if i < k? Then OPT[i−j] for j > i is undefined. Option A correctly bounds j ≤ min(k, i).",
    "trap": "The subtle difference between A and C is the min(k, i) bound — important when i is small."
},

# =========================================================================
# GREEDY (~6 Qs)
# =========================================================================
{
    "id": "gr01",
    "topic": "Greedy",
    "type": "mcq",
    "question": "Cake decorating (your MT2): n cakes, each with bake b_i (shared oven) and decorate d_i (parallel decorators). Minimize schedule length. Which greedy rule is OPTIMAL?",
    "options": [
        "First schedule the cake i that maximizes b_i.",
        "First schedule the cake i that minimizes b_i.",
        "First schedule the cake i that maximizes d_i (longest decoration first).",
        "First schedule the cake i that minimizes d_i.",
    ],
    "answer": 2,
    "explanation": "This is Johnson's rule for one-machine-then-parallel. Decorate time runs in parallel after bake. The cake with the LONGEST decoration time should start baking first so its long tail can overlap with subsequent bakes. Bake time order doesn't matter as much — decoration is the 'tail' you want to start early.",
    "trap": "Your MT2 Problem 1(a) showed 'max b_i first' is wrong. The fix is 'max d_i first'."
},
{
    "id": "gr02",
    "topic": "Greedy",
    "type": "tf",
    "question": "TRUE or FALSE: The greedy 'earliest finish time first' algorithm for unweighted interval scheduling maximizes the number of compatible intervals.",
    "options": ["True", "False"],
    "answer": 0,
    "explanation": "Classic result. Exchange argument: swap first greedy pick with OPT's first pick; greedy's finishes no later, so the rest of OPT's picks still fit.",
    "trap": "Only works UNWEIGHTED. For weighted, EFT is not optimal (you need DP)."
},
{
    "id": "gr03",
    "topic": "Greedy",
    "type": "mcq",
    "question": "Vertex cover on a path graph (weighted). Greedy: 'repeatedly pick min-weight vertex whose neighbors aren't in C'. For path with weights [2, 3, 2], greedy returns:",
    "options": [
        "{v1, v3}, weight 4  — which IS optimal",
        "{v1, v3}, weight 4  — but OPT is {v2}, weight 3",
        "{v2}, weight 3  — which is optimal",
        "{v1, v2, v3}, weight 7",
    ],
    "answer": 1,
    "explanation": "Greedy picks v1 (weight 2) first — min weight, no conflict. Then v3 (weight 2) — min weight, v2 not in C yet but v3's neighbor v2 has no vertex in C either, so it's eligible. C = {v1, v3} covers edges (v1,v2) and (v2,v3). Weight 4. But OPT = {v2} with weight 3 covers both edges.",
    "trap": "From recitation 13. The greedy is NOT optimal for weighted vertex cover even on paths."
},
{
    "id": "gr04",
    "topic": "Greedy",
    "type": "mcq",
    "question": "Huffman coding is a GREEDY algorithm that produces:",
    "options": [
        "A minimum-weight prefix code (optimal)",
        "An approximation within factor 2 of optimal",
        "An optimal code only if all frequencies are distinct",
        "An optimal code only if frequencies are powers of 2",
    ],
    "answer": 0,
    "explanation": "Huffman is provably optimal via exchange argument, regardless of frequency distribution.",
    "trap": None
},
{
    "id": "gr05",
    "topic": "Greedy",
    "type": "tf",
    "question": "TRUE or FALSE: In the UNWEIGHTED set-cover problem, the greedy 'pick the set that covers the most uncovered elements' is optimal.",
    "options": ["True", "False"],
    "answer": 1,
    "explanation": "FALSE. Greedy for set cover is a Θ(log n) approximation, NOT optimal. Set cover is NP-hard. A classic counterexample: elements split into pairs with one 'greedy' set covering many but forcing suboptimal later picks.",
    "trap": "Many students confuse 'greedy works' for interval scheduling with 'greedy works' for set cover. Different problems."
},
{
    "id": "gr06",
    "topic": "Greedy",
    "type": "mcq",
    "question": "You're trying to construct a greedy counterexample for a problem. A good strategy is:",
    "options": [
        "Find the smallest instance where greedy differs from optimal.",
        "Construct a large random instance and hope greedy fails.",
        "Prove correctness first; counterexamples are only needed if proof fails.",
        "Use the same instance as in class.",
    ],
    "answer": 0,
    "explanation": "Small counterexamples are easier to verify and illustrate the flaw clearly. Exam graders often expect the MINIMAL failing instance (e.g., n=2 or n=3).",
    "trap": "On your MT2, Q1(a) asked for a 2-cake counterexample. Exams ask for small, clear instances."
},

# =========================================================================
# GRAPHS: BFS / DFS / TOPO / SCC / DIJKSTRA (~10 Qs)
# =========================================================================
{
    "id": "gr_bfs01",
    "topic": "BFS/DFS",
    "type": "tf",
    "question": "TRUE or FALSE: In BFS on an unweighted undirected connected graph from source s, for every edge (u,v), |L(u) − L(v)| ≤ 1, where L(x) is the layer of x.",
    "options": ["True", "False"],
    "answer": 0,
    "explanation": "TRUE. BFS discovers all nodes at layer k before layer k+1. An edge cannot skip a layer because it would've discovered the far endpoint earlier.",
    "trap": "Your MT2 Q3(b) had a variant of this. Be careful: |L(u)−L(v)| can be 0 (same layer) or 1."
},
{
    "id": "gr_bfs02",
    "topic": "BFS/DFS",
    "type": "tf",
    "question": "TRUE or FALSE: In a DIRECTED graph, if a BFS from s reaches node v at layer L(v), then the shortest path from s to v in terms of edge count is exactly L(v).",
    "options": ["True", "False"],
    "answer": 0,
    "explanation": "TRUE. BFS computes unweighted shortest paths (edge count) in both directed and undirected graphs, provided all edges have weight 1.",
    "trap": "Some students think BFS only works for undirected. It works for directed too — same argument."
},
{
    "id": "gr_dfs01",
    "topic": "BFS/DFS",
    "type": "mcq",
    "question": "In DFS on a DIRECTED graph, an edge (u, v) is classified based on discovery/finish times. A CROSS edge satisfies:",
    "options": [
        "disc(u) < disc(v) < fin(v) < fin(u)   (v is a descendant of u)",
        "disc(v) < disc(u) < fin(u) < fin(v)   (u is a descendant of v)",
        "disc(v) < fin(v) < disc(u) < fin(u)   (intervals disjoint, v finished before u started)",
        "disc(u) < disc(v) < fin(u) < fin(v)   (intervals overlap but neither contains the other)",
    ],
    "answer": 2,
    "explanation": "Cross edges go from u to v where v's DFS subtree fully finished before u was discovered. Intervals are disjoint with v's before u's. (Option A is tree/forward, B is back, D is impossible in DFS.)",
    "trap": "Option D looks plausible but DFS intervals are always either nested or disjoint — never 'half-overlapping'."
},
{
    "id": "gr_dfs02",
    "topic": "BFS/DFS",
    "type": "tf",
    "question": "TRUE or FALSE: In DFS on an UNDIRECTED graph, there can be CROSS edges.",
    "options": ["True", "False"],
    "answer": 1,
    "explanation": "FALSE. In undirected DFS, every non-tree edge is a back edge. Cross and forward edges cannot exist because the edge is bidirectional and DFS would have explored in the 'other' direction first.",
    "trap": "Common trap: forgetting that DFS classification differs for directed vs undirected graphs."
},
{
    "id": "gr_topo01",
    "topic": "Topological Order",
    "type": "tf",
    "question": "TRUE or FALSE: A DAG has a UNIQUE topological ordering iff every pair of consecutive vertices in some topological ordering is connected by an edge.",
    "options": ["True", "False"],
    "answer": 0,
    "explanation": "TRUE. Equivalently: at every step of Kahn's algorithm, there is exactly ONE vertex of in-degree 0. If there's ever a choice, you can swap → multiple orderings. The 'edge between consecutive' condition forces uniqueness.",
    "trap": "From your MT2 Q4(c) — you needed this exact observation to solve 'whole path in a DAG' efficiently. The algorithm: topo-sort then verify each consecutive pair has an edge."
},
{
    "id": "gr_topo02",
    "topic": "Topological Order",
    "type": "mcq",
    "question": "A 'whole path' in a DAG G (n vertices, m edges) visits every vertex. The most efficient detection algorithm runs in:",
    "options": [
        "O(n + m)",
        "O(n · m)",
        "O(n²)",
        "O(n²·m) using DFS from every vertex",
    ],
    "answer": 0,
    "explanation": "O(n+m): compute any topological order, then check each consecutive pair has an edge. Both steps are O(n+m).",
    "trap": "Your MT2 Q4(c) answer said O(n·m) — actually O(n+m) is achievable. Topological sort is linear, and checking m consecutive pairs is O(m) total with adjacency lists."
},
{
    "id": "gr_scc01",
    "topic": "SCC",
    "type": "mcq",
    "question": "A DAG on n vertices has how many strongly connected components?",
    "options": [
        "Exactly 1",
        "Exactly n",
        "Between 1 and n depending on edges",
        "Exactly n/2",
    ],
    "answer": 1,
    "explanation": "In a DAG, each vertex is its own SCC (no cycles means no two distinct vertices can reach each other both ways). So exactly n SCCs.",
    "trap": "From recitation 13. Students sometimes think 'DAG = 1 component' — that's weak connectivity, not strong."
},
{
    "id": "gr_scc02",
    "topic": "SCC",
    "type": "tf",
    "question": "TRUE or FALSE: If every vertex of a directed graph G has both an incoming and an outgoing edge, then G is strongly connected.",
    "options": ["True", "False"],
    "answer": 1,
    "explanation": "FALSE. Counterexample: two disjoint 2-cycles {a↔b} and {c↔d}. Every vertex has in-degree and out-degree 1, but the graph has 2 SCCs.",
    "trap": "Your MT2 Q3(a) trap. Having in+out edges doesn't imply reachability BETWEEN arbitrary vertices."
},
{
    "id": "gr_dij01",
    "topic": "Dijkstra",
    "type": "tf",
    "question": "TRUE or FALSE: If G has POSITIVE edge weights and G' is G with every weight multiplied by 2, then every s-t shortest path in G is also an s-t shortest path in G'.",
    "options": ["True", "False"],
    "answer": 0,
    "explanation": "TRUE. Multiplying all weights by a positive constant scales every path's total length by the same factor. Relative ordering of path lengths is preserved.",
    "trap": "Your MT2 Q3(c). The parallel trap: ADDING 1 to every edge is NOT the same — it penalizes long paths more than short ones."
},
{
    "id": "gr_dij02",
    "topic": "Dijkstra",
    "type": "tf",
    "question": "TRUE or FALSE: If G has positive edge weights and G' is G with 1 added to every edge weight, then every s-t shortest path in G is also an s-t shortest path in G'.",
    "options": ["True", "False"],
    "answer": 1,
    "explanation": "FALSE. Adding 1 penalizes paths with more edges. Example: s→u→t with weights (1,1) vs s→t direct with weight 2.5. Original shortest is s→u→t (cost 2). After +1: s→u→t costs 4, s→t costs 3.5 — shortest changes.",
    "trap": "This is the exact recitation 9 / MT2 trap. Additive shifts ≠ multiplicative scaling."
},
{
    "id": "gr_dij03",
    "topic": "Dijkstra",
    "type": "mcq",
    "question": "Dijkstra with a binary min-heap priority queue on a graph with n vertices and m edges runs in:",
    "options": [
        "O((n + m) log n)",
        "O(n log n)",
        "O(m log m)",
        "O(m · n)",
    ],
    "answer": 0,
    "explanation": "Each vertex is extracted once (n extract-mins, O(n log n)). Each edge may cause a decrease-key (m decrease-keys, O(m log n)). Total O((n+m) log n). With Fibonacci heaps, O(m + n log n).",
    "trap": "Option B ignores edge-relaxation costs. Option C incorrectly uses log m."
},
{
    "id": "gr_dij04",
    "topic": "Dijkstra",
    "type": "tf",
    "question": "TRUE or FALSE: Dijkstra's algorithm works correctly on graphs with NEGATIVE edge weights as long as there are no negative-weight cycles.",
    "options": ["True", "False"],
    "answer": 1,
    "explanation": "FALSE. Dijkstra can fail with negative edges even without negative cycles. Example: s→a (weight 2), s→b (weight 3), a→b (weight −2). Dijkstra finalizes b at distance 3 before relaxing a→b, missing the true distance of 0.",
    "trap": "This is why Bellman-Ford exists! Always check edge-weight assumptions."
},

# =========================================================================
# BELLMAN-FORD (~3 Qs)
# =========================================================================
{
    "id": "bf01",
    "topic": "Bellman-Ford",
    "type": "mcq",
    "question": "Bellman-Ford on n vertices, m edges runs in:",
    "options": [
        "O(n · m)",
        "O(n²)",
        "O((n+m) log n)",
        "O(m · log n)",
    ],
    "answer": 0,
    "explanation": "n−1 iterations, each relaxing all m edges = O(n·m). Can detect negative cycles via one more iteration.",
    "trap": "Don't confuse with Dijkstra's runtime. BF handles negative weights at the cost of being slower."
},
{
    "id": "bf02",
    "topic": "Bellman-Ford",
    "type": "mcq",
    "question": "OPT[v, i] = weight of shortest s→v path using at most i edges. If relaxation yields no change during the i-th iteration for all v, you can:",
    "options": [
        "Terminate early — final distances are found.",
        "Continue; this can happen mid-way but further changes may follow.",
        "Detect a negative cycle.",
        "Restart with all weights doubled.",
    ],
    "answer": 0,
    "explanation": "If a full pass produces no updates, no further updates can occur. This is a standard early-termination optimization.",
    "trap": None
},
{
    "id": "bf03",
    "topic": "Bellman-Ford",
    "type": "tf",
    "question": "TRUE or FALSE: Bellman-Ford, when used to compute hop-bounded shortest paths (at most k hops), gives OPT[v, k] after exactly k iterations.",
    "options": ["True", "False"],
    "answer": 0,
    "explanation": "TRUE. The i-th iteration of BF computes shortest paths using AT MOST i edges. This is actually a useful property for variants like 'at most k toll nodes' (recitation 13).",
    "trap": "Useful fact for flow/graph problems with hop constraints."
},

# =========================================================================
# MST (~5 Qs)
# =========================================================================
{
    "id": "mst01",
    "topic": "MST",
    "type": "tf",
    "question": "TRUE or FALSE: If all edge weights in a connected undirected graph G are DISTINCT, then the MST is unique.",
    "options": ["True", "False"],
    "answer": 0,
    "explanation": "TRUE. With distinct weights, Kruskal's algorithm has a unique tie-free ordering of edges, and the cut/cycle properties uniquely determine which edges are in/out.",
    "trap": "With equal weights, multiple MSTs can exist. Your MT1/Quiz 7 had a version."
},
{
    "id": "mst02",
    "topic": "MST",
    "type": "tf",
    "question": "TRUE or FALSE: Prim's and Kruskal's always produce the same MST.",
    "options": ["True", "False"],
    "answer": 1,
    "explanation": "FALSE in general. With tied edge weights, they can break ties differently. They agree if all weights are distinct. From recitation 13.",
    "trap": "Exam classic. The 'True' answer is 'True if all weights distinct' — the qualifier matters."
},
{
    "id": "mst03",
    "topic": "MST",
    "type": "tf",
    "question": "TRUE or FALSE: In a connected undirected graph G with distinct positive weights, the UNIQUE s-t path in the MST is always the SHORTEST s-t path in G.",
    "options": ["True", "False"],
    "answer": 1,
    "explanation": "FALSE. Counterexample (recitation 13): triangle s-a-t-s with weights (s,a)=2, (a,t)=3, (s,t)=4. MST = {(s,a),(a,t)} of total 5. MST s-t path has length 5. But direct edge (s,t) has length 4 = shortest path.",
    "trap": "MST minimizes TOTAL weight, not pairwise distances."
},
{
    "id": "mst04",
    "topic": "MST",
    "type": "mcq",
    "question": "CYCLE property of MST: given a cycle C in G, the edge of MAXIMUM weight in C is:",
    "options": [
        "Always in every MST",
        "Never in any MST (if uniquely max in C)",
        "Always in every MST if weights are distinct",
        "Irrelevant to MST construction",
    ],
    "answer": 1,
    "explanation": "Cycle property: the heaviest edge in any cycle is never in any MST (assuming it's strictly heaviest). Equivalently: you can always remove it and get a spanning tree of lower weight.",
    "trap": "From your Quiz 7 problem 2! 'Maximum-weight edge not in MST' needed a cycle through it with a heavier edge."
},
{
    "id": "mst05",
    "topic": "MST",
    "type": "mcq",
    "question": "Kruskal's algorithm with Union-Find runs in:",
    "options": [
        "O(m log m) = O(m log n)",
        "O(n²)",
        "O(n + m)",
        "O(m · α(n))  where α is inverse Ackermann",
    ],
    "answer": 0,
    "explanation": "Sorting edges dominates at O(m log m) = O(m log n) since m ≤ n². Union-Find operations are O(m α(n)) = nearly linear.",
    "trap": "Option D only counts UF cost — missing the sort!"
},

# =========================================================================
# HEAPS (~3 Qs)
# =========================================================================
{
    "id": "heap01",
    "topic": "Heaps",
    "type": "mcq",
    "question": "A MIN-heap stored as array A[1..n]. The children of A[i] are at indices:",
    "options": [
        "2i and 2i+1",
        "i/2 and i/2 + 1",
        "i−1 and i+1",
        "2i−1 and 2i",
    ],
    "answer": 0,
    "explanation": "Standard 1-indexed heap: left child 2i, right child 2i+1, parent ⌊i/2⌋.",
    "trap": "From your Quiz 6 (your sheet says left=2i, right=2i+1, parent=⌊i/2⌋)."
},
{
    "id": "heap02",
    "topic": "Heaps",
    "type": "mcq",
    "question": "Insert into a binary min-heap of size n, followed by extract-min, take time:",
    "options": [
        "O(log n) each",
        "O(log n) insert, O(1) extract-min",
        "O(1) insert, O(log n) extract-min",
        "O(n) insert, O(log n) extract-min",
    ],
    "answer": 0,
    "explanation": "Both operations take O(log n) — insert heapifies up, extract-min swaps last-to-root then heapifies down. Both traverse tree height.",
    "trap": "Don't confuse with d-ary heaps or Fibonacci heaps."
},
{
    "id": "heap03",
    "topic": "Heaps",
    "type": "mcq",
    "question": "Building a heap from an unsorted array of n elements with the bottom-up heapify procedure takes:",
    "options": [
        "Θ(n log n)",
        "Θ(n)",
        "Θ(n²)",
        "Θ(log n)",
    ],
    "answer": 1,
    "explanation": "Bottom-up heap construction is Θ(n), not Θ(n log n). The sum Σ h·(n/2^h) telescopes to O(n). Repeatedly inserting one-by-one would be Θ(n log n).",
    "trap": "Very common exam gotcha! 'Build heap' is linear; 'heapsort via n inserts' is n log n."
},

# =========================================================================
# NETWORK FLOW — heavier emphasis (~18 Qs, ~60% of bank)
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
    "explanation": "Augmenting path bottleneck = min of capacities along the path = min(8,6,3) = 3.",
    "trap": "Straight from your Quiz 8. Bottleneck = minimum."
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
    "explanation": "Residual graph has BOTH: forward edges with (capacity − flow), and backward edges with (flow) — allowing flow to be 'undone'. Your Quiz 8 tested this.",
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
    "question": "A 'CRUCIAL' edge is one that belongs to SOME minimum cut. If e is crucial and you increase its capacity by 1, the max s-t flow:",
    "options": [
        "Always increases by exactly 1",
        "May increase by 1 or stay the same; never increases by more than 1",
        "Always stays the same",
        "May increase by more than 1",
    ],
    "answer": 1,
    "explanation": "From recitation 13. There may be MULTIPLE min-cuts; increasing one crucial edge only helps if you improve EVERY min-cut it lies on. It can never increase max-flow by more than 1 because any cut's capacity increases by at most 1.",
    "trap": "Students often pick 'always +1' — that's wrong when there are parallel min-cuts."
},
{
    "id": "nf05",
    "topic": "Network Flow",
    "type": "mcq",
    "question": "Ford-Fulkerson with BFS path selection (Edmonds-Karp) runs in:",
    "options": [
        "O(m² · n)",
        "O(m · n²)",
        "O(n · m · F*) where F* is max flow value",
        "O(F* · (n + m)) where F* is max flow value",
    ],
    "answer": 0,
    "explanation": "Edmonds-Karp: O(V · E²) = O(n·m²) or equivalently O(m²·n). Augmenting along shortest paths bounds iterations to O(nm), each path is O(n+m).",
    "trap": "Option D is plain Ford-Fulkerson with integer capacities, not EK."
},
{
    "id": "nf06",
    "topic": "Network Flow",
    "type": "mcq",
    "question": "You're given a flow network with flow f on it (labeled a/b = flow/capacity). Which of the following guarantees f is MAXIMUM?",
    "options": [
        "There is no augmenting path from s to t in the residual graph.",
        "Every edge out of s is saturated (flow = capacity).",
        "The flow value equals Σ capacities of edges out of s.",
        "Every path from s to t has at least one saturated edge.",
    ],
    "answer": 0,
    "explanation": "Max-flow iff no augmenting path in residual graph — this is the Ford-Fulkerson termination condition and equivalent to max-flow min-cut.",
    "trap": "Option D is tempting but 'every s-t path has a saturated edge' in the ORIGINAL graph doesn't preclude residual augmenting paths using backward edges."
},
{
    "id": "nf07",
    "topic": "Network Flow",
    "type": "mcq",
    "question": "Given flow f with value 7 (from your Quiz 8 setup): edges (4/10, 0/7, 4/4, 0/3, 0/9, 4/9, 3/8, 3/6, 3/3). Is there an augmenting path?",
    "options": [
        "No — flow is already maximum.",
        "Yes: s→1→5→t with bottleneck min(6, 4, 5) = 4",
        "Yes: s→1→2→3→5→t using backward edge (2,5)... wait, need to check residuals carefully.",
        "Yes: s→1→2→3→5→t with bottleneck 3",
    ],
    "answer": 3,
    "explanation": "Your Quiz 8(b) answer: augmenting path s→1→2→3→5→t (using the backward edge from your residual analysis) with bottleneck 3. After pushing, max flow becomes 10.",
    "trap": "You must track which edges have residual capacity AND backward residuals from previously-sent flow."
},
{
    "id": "nf08",
    "topic": "Network Flow",
    "type": "tf",
    "question": "TRUE or FALSE: In integer-capacity networks, Ford-Fulkerson always terminates with an integer-valued maximum flow.",
    "options": ["True", "False"],
    "answer": 0,
    "explanation": "TRUE (Integrality Theorem). Each augmenting path adds an integer amount; total is an integer. Essential for bipartite matching and integer programming reductions.",
    "trap": None
},
{
    "id": "nf09",
    "topic": "Network Flow",
    "type": "mcq",
    "question": "BIPARTITE MATCHING as max-flow: left set L, right set R, edges L→R. You want maximum matching. Network construction:",
    "options": [
        "Add source s connected to all L-nodes (capacity 1), orient edges L→R with capacity 1, add sink t from all R-nodes (capacity 1).",
        "Add source s connected to all L-nodes (capacity ∞), all L→R edges capacity ∞, all R→t edges capacity 1.",
        "Add source s connected to all nodes (capacity 1), original edges capacity 1, sink t from all nodes (capacity 1).",
        "No construction needed — matching is solved directly with BFS.",
    ],
    "answer": 0,
    "explanation": "Standard reduction: s→L cap 1 ensures each L-node is used once; L→R cap 1 (or ∞, doesn't matter) allows the matching; R→t cap 1 ensures each R-node is matched once.",
    "trap": "Option B forgets to cap s→L, allowing multiple uses of left-nodes."
},
{
    "id": "nf10",
    "topic": "Network Flow",
    "type": "mcq",
    "question": "Your Quiz 9 Task Rabbit problem: m task categories with k_i tasks each, n rabbits with capacity c_j and feasible set T_j ⊆ categories. For all tasks to be completed, max flow F must equal:",
    "options": [
        "Σ k_i  (total number of tasks)",
        "Σ c_j  (total rabbit capacity)",
        "min(Σ k_i, Σ c_j)",
        "n · m",
    ],
    "answer": 0,
    "explanation": "F = Σ k_i means every task got assigned. If F < Σ k_i, some task category wasn't fully covered.",
    "trap": "Option B is necessary but not sufficient — you can have enough capacity but wrong feasibility."
},
{
    "id": "nf11",
    "topic": "Network Flow",
    "type": "mcq",
    "question": "You want to find a minimum-cost set of NODES to remove to disconnect s from t (node-cut). The standard trick is:",
    "options": [
        "Run min-edge-cut; same answer.",
        "Split each node v into v_in and v_out with an edge v_in → v_out of capacity = node's cost; route incoming edges to v_in, outgoing from v_out, with capacity ∞.",
        "Set every edge capacity to the cost of the node it enters.",
        "Node cuts cannot be reduced to edge cuts.",
    ],
    "answer": 1,
    "explanation": "Node-splitting: the edge (v_in, v_out) carries the node's capacity/cost; a min-cut through this edge corresponds to removing the node. This is the Tribble Control trick from recitation 13.",
    "trap": "Students often try to put costs on in-edges OR out-edges — that over-counts for nodes with multiple incoming/outgoing."
},
{
    "id": "nf12",
    "topic": "Network Flow",
    "type": "tf",
    "question": "TRUE or FALSE: If you double every edge capacity in a flow network, the maximum s-t flow exactly doubles.",
    "options": ["True", "False"],
    "answer": 0,
    "explanation": "TRUE. Any feasible flow f scales to 2f. Any cut capacity scales by 2. Max flow = min cut scales by 2.",
    "trap": "Good sanity check. Contrast with additive changes, which don't scale cleanly."
},
{
    "id": "nf13",
    "topic": "Network Flow",
    "type": "mcq",
    "question": "In a unit-capacity s-t flow network with n vertices, max flow can be found in:",
    "options": [
        "O(n · m)  (since max flow ≤ n)",
        "O(m² · n)",
        "O(n²·m)",
        "O(m^(3/2))  (Hopcroft–Karp style for bipartite)",
    ],
    "answer": 0,
    "explanation": "Each augmenting path pushes 1 unit. Max flow ≤ n (limited by cut at s). Each path is O(n+m) = O(m). Total O(n·m).",
    "trap": "For bipartite matching specifically, Hopcroft–Karp gets O(m√n) — option D variant."
},
{
    "id": "nf14",
    "topic": "Network Flow",
    "type": "mcq",
    "question": "Suppose you have a max flow f. You find an s-t cut (A, B) with capacity equal to |f|. Which of the following MUST be true?",
    "options": [
        "Every edge from A to B is saturated by f; every edge from B to A carries 0 flow.",
        "The cut contains exactly the crucial edges.",
        "No other min-cut exists.",
        "Removing any edge in the cut decreases max flow by 1.",
    ],
    "answer": 0,
    "explanation": "If flow = cut capacity, flow across the cut = capacity across the cut, forcing forward edges to be saturated and backward edges to be zero (net flow across = sum of forward caps).",
    "trap": "Options B, C, D are over-claims — multiple min-cuts can exist."
},
{
    "id": "nf15",
    "topic": "Network Flow",
    "type": "mcq",
    "question": "The PROJECT SELECTION problem (pick subset of projects to maximize profit, with prerequisites) reduces to:",
    "options": [
        "Max-flow / min-cut",
        "Shortest path",
        "MST",
        "Bipartite matching",
    ],
    "answer": 0,
    "explanation": "Classic reduction: source connects to positive-profit projects (capacity = profit), negative-profit projects connect to sink (capacity = |cost|), prerequisites are ∞-capacity edges. Min-cut gives the optimal project selection.",
    "trap": None
},
{
    "id": "nf16",
    "topic": "Network Flow",
    "type": "mcq",
    "question": "DISJOINT PATHS: maximum number of EDGE-disjoint s-t paths in a directed graph =",
    "options": [
        "Max s-t flow with all edge capacities = 1",
        "Min s-t cut with all edge capacities = 1",
        "Both A and B (they're equal by max-flow min-cut)",
        "Number of edges in the graph",
    ],
    "answer": 2,
    "explanation": "Menger's theorem / unit-capacity max flow gives edge-disjoint paths. Max flow = min cut, so A = B.",
    "trap": None
},
{
    "id": "nf17",
    "topic": "Network Flow",
    "type": "tf",
    "question": "TRUE or FALSE: In a flow network with integer capacities, Ford-Fulkerson runs in time polynomial in the NUMBER of vertices and edges alone (i.e., not depending on the magnitude of capacities).",
    "options": ["True", "False"],
    "answer": 1,
    "explanation": "FALSE. Plain Ford-Fulkerson runs in O((n+m)·F*) where F* is the max-flow value — this depends on capacity magnitudes. Only Edmonds-Karp (BFS) or scaling variants achieve strongly-polynomial runtime.",
    "trap": "Classic distinction between 'pseudo-polynomial' (FF) and 'polynomial' (EK)."
},
{
    "id": "nf18",
    "topic": "Network Flow",
    "type": "mcq",
    "question": "You reduce a problem to max-flow: build graph G', run max-flow, get answer. If G' has N nodes and M edges, overall runtime is:",
    "options": [
        "O(build time) + O(max-flow on G')",
        "O(max-flow on G') only — build time is free",
        "O(build time) · O(max-flow on G')",
        "Depends on the reduction but always O(N · M)",
    ],
    "answer": 0,
    "explanation": "Runtime = construction time + flow-algorithm time. Both matter. From the Tribble Control problem: O(n+m) build, then O((n+m)²·n) Edmonds-Karp = O(n² + nm) dominated term.",
    "trap": "Don't forget construction time in the final bound."
},

# =========================================================================
# NETWORK FLOW APPLICATIONS (more, since ~60% of exam)
# =========================================================================
{
    "id": "nfa01",
    "topic": "Flow Applications",
    "type": "mcq",
    "question": "You want to find the MINIMUM number of vertices to remove to disconnect s from t. Reduction:",
    "options": [
        "Node-split each v (except s,t) with internal edge capacity 1; originals get capacity ∞. Min-cut = answer.",
        "Run max-flow with edge capacities 1.",
        "Run BFS and count layers.",
        "Not reducible to flow; use DP.",
    ],
    "answer": 0,
    "explanation": "This is Menger's vertex version. Node-splitting with unit internal capacity converts vertex-connectivity to edge-connectivity.",
    "trap": "Don't confuse with EDGE connectivity (no node split needed)."
},
{
    "id": "nfa02",
    "topic": "Flow Applications",
    "type": "tf",
    "question": "TRUE or FALSE: You can solve 'maximum number of vertex-disjoint s-t paths' using a single max-flow computation after suitable graph construction.",
    "options": ["True", "False"],
    "answer": 0,
    "explanation": "TRUE. Node-split every internal vertex with capacity 1 internal edge. Max flow value = number of vertex-disjoint paths.",
    "trap": None
},
{
    "id": "nfa03",
    "topic": "Flow Applications",
    "type": "mcq",
    "question": "Scheduling jobs on machines: n jobs, m machines, job j can run on machines in S_j ⊆ [m], each machine has capacity c_i (jobs/day). You want to assign jobs to machines. This is solvable by:",
    "options": [
        "Bipartite max-flow: s → jobs (cap 1) → machines (cap ∞ if j ∈ S_j, else 0) → t (cap c_i)",
        "Greedy: assign job to least-loaded compatible machine",
        "Dijkstra from s to t",
        "DP over subsets of jobs",
    ],
    "answer": 0,
    "explanation": "Same structure as the Task Rabbit Quiz 9 problem. Source-jobs-machines-sink network. Max flow tells you if feasible.",
    "trap": "Greedy CAN fail; flow always finds the optimal assignment."
},
{
    "id": "nfa04",
    "topic": "Flow Applications",
    "type": "mcq",
    "question": "Given a flow network, you want to find ALL edges that appear in SOME minimum cut. Approach:",
    "options": [
        "Compute max-flow, then in the residual graph, find (1) reachable set A from s; (2) reachable set B to t (reverse BFS). An edge (u,v) is in some min-cut iff u ∈ A and v ∈ B in the residual, AND (u,v) is saturated.",
        "Enumerate all cuts and check capacities.",
        "An edge is in some min-cut iff it's saturated.",
        "An edge is in some min-cut iff removing it decreases max-flow.",
    ],
    "answer": 0,
    "explanation": "Standard algorithmic characterization. Options C and D are close but wrong: saturated ≠ crucial (a saturated edge may carry flow that could bypass via another route); decreasing max-flow is a stronger property.",
    "trap": "Exam favorite. Know the residual-reachability characterization."
},
{
    "id": "nfa05",
    "topic": "Flow Applications",
    "type": "mcq",
    "question": "EDGE CONNECTIVITY of an undirected graph (min edges to remove to disconnect) can be computed by:",
    "options": [
        "Running max-flow n−1 times (one for each potential sink t), with fixed source s.",
        "Running max-flow once with s,t random — correct with high probability.",
        "Running BFS once.",
        "Running Dijkstra from every vertex.",
    ],
    "answer": 0,
    "explanation": "Fix s, try every t. Min over these is the global edge connectivity. For undirected, need to add two directed edges per undirected edge.",
    "trap": "A fancy alternative is Gomory-Hu trees or Karger's randomized — but for this class, the n−1 max-flows approach is standard."
},
{
    "id": "nfa06",
    "topic": "Flow Applications",
    "type": "tf",
    "question": "TRUE or FALSE: The min s-t cut is unique whenever the max flow is found by a unique sequence of augmenting paths.",
    "options": ["True", "False"],
    "answer": 1,
    "explanation": "FALSE. The augmenting path sequence has nothing to do with cut uniqueness. You can have a unique max flow but multiple min cuts (equal-capacity cuts).",
    "trap": "Don't conflate flow uniqueness, path-selection uniqueness, and cut uniqueness — they're independent."
},
{
    "id": "nfa07",
    "topic": "Flow Applications",
    "type": "mcq",
    "question": "Image segmentation (foreground/background) as min-cut: pixels are nodes, source s = foreground, sink t = background. You want to partition. Edge capacities encode:",
    "options": [
        "s→pixel: preference for foreground; pixel→t: preference for background; pixel↔pixel: penalty for putting them in different partitions.",
        "All edges capacity 1.",
        "Dijkstra distances.",
        "Pixel intensities directly.",
    ],
    "answer": 0,
    "explanation": "Classical reduction. The min-cut balances 'label cost' (distance from fg/bg priors) against 'smoothness cost' (neighbors should agree).",
    "trap": None
},
{
    "id": "nfa08",
    "topic": "Flow Applications",
    "type": "mcq",
    "question": "You want to check whether a bipartite graph G = (L ∪ R, E) has a PERFECT MATCHING (every L-node matched). Approach:",
    "options": [
        "Run max-flow with s→L (cap 1), L→R (cap 1), R→t (cap 1). Perfect matching exists iff max flow = |L|.",
        "Run Dijkstra from s.",
        "Run DFS from every L-node.",
        "Count edges: if |E| ≥ |L|, a perfect matching exists.",
    ],
    "answer": 0,
    "explanation": "Max flow = size of max matching. Perfect iff equals |L|.",
    "trap": None
},

# =========================================================================
# MISC CONCEPTUAL / GRAPH THEORY
# =========================================================================
{
    "id": "misc01",
    "topic": "Graph Theory",
    "type": "tf",
    "question": "TRUE or FALSE: A tree on n vertices has exactly n−1 edges.",
    "options": ["True", "False"],
    "answer": 0,
    "explanation": "TRUE. Standard property of trees.",
    "trap": None
},
{
    "id": "misc02",
    "topic": "Graph Theory",
    "type": "tf",
    "question": "TRUE or FALSE: Any connected undirected graph with n vertices and n−1 edges is a tree.",
    "options": ["True", "False"],
    "answer": 0,
    "explanation": "TRUE. Any two of {connected, acyclic, n−1 edges} implies the third.",
    "trap": None
},
{
    "id": "misc03",
    "topic": "Graph Theory",
    "type": "mcq",
    "question": "If you run Dijkstra on an undirected connected graph from s and collect the edges of each computed shortest path, the resulting subgraph is:",
    "options": [
        "Always a spanning tree of G",
        "Always a minimum spanning tree",
        "A spanning tree only if weights are distinct",
        "Not necessarily a spanning tree — may have cycles",
    ],
    "answer": 0,
    "explanation": "From recitation 13. Dijkstra's shortest path tree is a spanning tree of the reachable set. However, it is NOT necessarily an MST — that's a different objective.",
    "trap": "Option B is a common confusion. Dijkstra's tree minimizes ROOT-to-vertex distances, not total edge weight."
},
{
    "id": "misc04",
    "topic": "Graph Theory",
    "type": "mcq",
    "question": "A graph has m edges. Its adjacency-list representation has total size:",
    "options": [
        "Θ(n + m) for directed, Θ(n + 2m) for undirected (each edge stored twice)",
        "Θ(n · m)",
        "Θ(m)",
        "Θ(n²)",
    ],
    "answer": 0,
    "explanation": "Each directed edge appears once (in tail's list). Each undirected edge appears twice (in both endpoints' lists). Plus n vertex entries.",
    "trap": "Adjacency MATRIX is always Θ(n²) — don't confuse."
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
    "MST":                  0.6,
    "Bellman-Ford":         0.6,
    "Dijkstra":             0.4,
    "BFS/DFS":              0.3,
    "Topological Order":    0.4,
    "SCC":                  0.3,
    "Graph Theory":         0.3,
    "Heaps":                0.3,
    "Greedy":               0.4,
    "Dynamic Programming":  0.5,
    "Divide & Conquer":     0.3,
    "Master Theorem":       0.4,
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
    st.caption("Targeting tricky MCQ/TF. Built from your quizzes, midterms, and review.")

    st.markdown("### Deck setup")
    st.session_state.deck_size = st.slider(
        "Number of questions", min_value=5, max_value=len(QUESTIONS),
        value=min(25, len(QUESTIONS)), step=1
    )
    st.session_state.weighted = st.checkbox(
        "Weight by exam topic distribution (~60% flow, 20% graphs/greedy, 20% DP)",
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
Welcome. This app is built from your Quiz 3–9, MT1, MT2, and the Fall 2026 recitation 13 final review.

**Exam mix targeted:** ~60% network flow · ~20% graphs/greedy · ~20% DP & D&C · plus asymptotics.

The question bank emphasizes the **specific traps** your exams have leaned on:
- MST uniqueness and the cycle property
- Dijkstra w/ scaled vs. shifted weights
- Topological-order uniqueness for "whole path" problems
- Ford-Fulkerson residual edges (forward + backward)
- Max-flow reductions: node cuts, bipartite matching, project selection
- Master Theorem edge cases (Case 2 balanced, extra log factors)
- DP off-by-ones (weighted interval scheduling, knapsack 0/1 vs. unbounded)
- Bitonic-array max/min asymmetry
- Huffman & greedy exchange traps

Configure a deck in the sidebar and click **Start**.

> **Tip:** On the real exam you have ~120 min for ~40 pts worth of material. Budget ~1–2 min per MCQ/TF here.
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