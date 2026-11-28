"""The course map: everything the site knows about the material, in one place.

Paths are relative to the project root (E:\\Formal Proof). Slides are named by the *title*
of the slide (its first <h1>/<h2>, tags stripped); the build looks each title up in the deck and
fails if it is missing or ambiguous, so a renamed or reordered slide can never produce a wrong link.
"""

SITE_TITLE = "Formal Proof in the Age of AI"
SITE_TAGLINE = "Logic, proof and numbers: from first ideas to three research papers"

# ---------------------------------------------------------------- stages
STAGES = [
    dict(id="prerequisite", n=1, name="Prerequisite", accent="stage1",
         tagline="Ideas before tools",
         lectures=["b1", "b2"], practice="prereq"),
    dict(id="undergraduate", n=2, name="Undergraduate", accent="stage2",
         tagline="The tools, and the ideas made precise",
         lectures=["u1", "u2", "u3"], practice="leanintro"),
    dict(id="graduate", n=3, name="Graduate", accent="stage3",
         tagline="The theory behind the papers",
         lectures=["g1", "g2"], practice="graduate"),
]

# ---------------------------------------------------------------- slide-deck series
# Each series folder is copied byte-for-byte to site/slides/<key>/.
SERIES = {
    "beginner": "prerequisites/beginner/slides",
    "leanintro": "lecture/slides",
    "compact": "prerequisites/slides",
    "graduate": "prerequisites/graduate/slides",
}

PL = "prerequisites/prereq-lean/Prereq/"
LECTURES = {
    "b1": dict(code="B1", stage="prerequisite", minutes=60,
               title="When is a formula right?",
               subtitle="Logic and order for specifications",
               series="beginner", deck="lecture1.html",
               notes="prerequisites/beginner/lecture1-notes.md",
               code_files=[PL + "Warmup.lean", PL + "Logic.lean", PL + "Order.lean"]),
    "b2": dict(code="B2", stage="prerequisite", minutes=60,
               title="Machines that check, machines that guess, numbers that round",
               subtitle="Proof assistants, solvers, AI models and floating point",
               series="beginner", deck="lecture2.html",
               notes="prerequisites/beginner/lecture2-notes.md",
               code_files=[PL + "Specs.lean", PL + "Numerics.lean", "prerequisites/smt/entailment.smt2"]),
    "u1": dict(code="U1", stage="undergraduate", minutes=60,
               title="Programs you can trust",
               subtitle="Lean 4 as a programming language",
               series="leanintro", deck="lecture1.html",
               notes="lecture/lecture1-notes.md",
               code_files=["lecture/lean-intro/LeanIntro/Lecture1.lean"]),
    "u2": dict(code="U2", stage="undergraduate", minutes=60,
               title="Propositions are types, proofs are programs",
               subtitle="Curry–Howard, tactics and induction",
               series="leanintro", deck="lecture2.html",
               notes="lecture/lecture2-notes.md",
               code_files=["lecture/lean-intro/LeanIntro/Lecture2.lean", "lecture/extras/MathlibTaste.lean"]),
    "u3": dict(code="U3", stage="undergraduate", minutes=90,
               title="Before you read",
               subtitle="Logic, order, proof assistants and numerics, with Lean in hand",
               series="compact", deck="prereq.html",
               notes="prerequisites/notes.md",
               code_files=[PL + "Logic.lean", PL + "Order.lean", PL + "Specs.lean", PL + "Numerics.lean",
                           "prerequisites/smt/entailment.smt2"]),
    "g1": dict(code="G1", stage="graduate", minutes=90,
               title="Specifications as a lattice",
               subtitle="Entailment, adjunctions and certified selection",
               series="graduate", deck="lecture1.html",
               notes="prerequisites/graduate/lecture1-notes.md",
               code_files=[PL + "Graduate/Algebra.lean", PL + "Graduate/Frontier.lean",
                           "prerequisites/smt/eg_build.py"]),
    "g2": dict(code="G2", stage="graduate", minutes=90,
               title="Trust, search and finite precision",
               subtitle="What the kernel certifies, verified search, and numerics for formalizers",
               series="graduate", deck="lecture2.html",
               notes="prerequisites/graduate/lecture2-notes.md",
               code_files=[PL + "Graduate/Trust.lean", PL + "Graduate/NumericsG.lean",
                           "prerequisites/prereq-lean/Unsound/NativeDecide.lean",
                           "prerequisites/smt/cores.smt2"]),
}
PATH = ["b1", "b2", "u1", "u2", "u3", "g1", "g2"]   # the reading order

# ---------------------------------------------------------------- practice sets
# thread_of(id) tags each exercise with the thread it strengthens.
PRACTICE = {
    "prereq": dict(stage="prerequisite", title="Practice: logic, order, proof and numbers",
                   exercises="prerequisites/exercises.md", solutions="prerequisites/solutions.md",
                   lean=[PL + "Exercises.lean", PL + "Solutions.lean"],
                   goes_with=["b1", "b2", "u3"]),
    "leanintro": dict(stage="undergraduate", title="Practice: Lean 4, from functions to induction",
                      exercises="lecture/exercises.md", solutions="lecture/solutions.md",
                      lean=["lecture/lean-intro/LeanIntro/Exercises.lean",
                            "lecture/lean-intro/LeanIntro/Solutions.lean"],
                      goes_with=["u1", "u2"]),
    "graduate": dict(stage="graduate", title="Graduate problem set",
                     exercises="prerequisites/graduate/problems.md",
                     solutions="prerequisites/graduate/solutions.md",
                     lean=[PL + "Graduate/Problems.lean", PL + "Graduate/ProblemSolutions.lean"],
                     goes_with=["g1", "g2"]),
}


def thread_of(practice, item):
    """Which thread an exercise strengthens (item is an ID like 'A7' or 'P10')."""
    part, n = item[0], int(item[1:])
    if practice == "prereq":
        if part == "A":
            return {8: "numbers", 9: "numbers", 10: "numbers", 11: "trust"}.get(n, "formula")
        return "formula" if n in (9, 10) else "trust"
    if practice == "leanintro":
        return "trust"
    if part == "P":
        return "formula" if n <= 6 else "trust" if n <= 8 else "numbers"
    return {1: "guess", 2: "formula", 3: "numbers", 4: "trust", 5: "trust"}.get(n, "formula")


# ---------------------------------------------------------------- papers
PAPERS = {
    "p1": dict(n=1, arxiv="2611.31571", short="Safe Autoformalization",
               pdf="papers/2611.31571_Safe_Autoformalization_Entailment_Graphs.pdf",
               thread="formula", oracle="imperfect", regime="Imperfect verifier · one-sided target",
               oracle_line="The oracle is an LLM judging small edge questions. Safety holds if it never wrongly says yes."),
    "p2": dict(n=2, arxiv="2611.31762", short="Verified Proof Refactoring",
               pdf="papers/2611.31762_Verified_Proof_Refactoring_Codex_Qwen.pdf",
               thread="trust", oracle="perfect", regime="Perfect verifier · fixed statement",
               oracle_line="The verifier is Lean's kernel and the statement is frozen, so the model may guess wildly."),
    "p3": dict(n=3, arxiv="2611.31033", short="AI-Assisted Scientific Computing",
               pdf="papers/2611.31033_AI-Assisted_Autoformalization_Scientific_Computing.pdf",
               thread="numbers", oracle="unfixed", regime="Perfect verifier · unfixed statement",
               oracle_line="The kernel guarantees the proof; only a human can guarantee the statement. Neither alone suffices."),
}

# ---------------------------------------------------------------- the four threads
# stations: (lecture, slide title or unique prefix, one-line idea). Order = order met.
THREADS = [
    dict(id="formula", short="Is it right?", n=1, glyph="①", name="When is a formula right?", paper="p1",
         question="An AI turns an English rule into a formula. How do you know it got it right?",
         aha_lecture="g1", aha_slide="The ambiguity residue",
         aha="“Right” is two questions, not one. You can certify one side safely, and the residue "
             "tells you exactly what only a human can decide.",
         stations=[
             ("b1", "A story: one sentence, four meanings", "One English rule, four precise readings."),
             ("b1", "A formula sorts situations into pass / fail", "A formula is a filter on situations."),
             ("b1", "\"u entails v\"", "Entailment: every pass of u is a pass of v."),
             ("b1", "Sufficient and necessary", "“Right” splits into two directions."),
             ("b1", "Step 3: find the two frontiers", "Two frontiers bracket the right answer."),
             ("b1", "Why majority vote can be unsafe", "Agreement is not safety."),
             ("b2", "SMT solvers: push-button counterexample hunters", "A solver hunts the counterexample for you."),
             ("u3", "Entailment = no counterexample", "Entailment becomes unsatisfiability."),
             ("u3", "DAGs, Hasse diagrams, frontiers", "Candidates form a picture you can search."),
             ("u3", "Residual, co-residual and the edge checks", "Each edge check is a small, local question."),
             ("u3", "Entailment in SMT-LIB", "The whole check, as solver input."),
             ("g1", "⊨ versus ⊢, and the refutation trick", "Truth versus proof, and why refutation works."),
             ("g1", "The Lindenbaum–Tarski algebra", "Formulas up to equivalence form an algebra."),
             ("g1", "Galois connections", "The pattern behind “weakest” and “strongest”."),
             ("g1", "The co-residual decomposition is excluded middle", "One direction secretly needs classical logic."),
             ("g1", "Theorem 23 (safety) and its proof", "Why the frontier search never accepts a wrong answer."),
             ("g1", "The ambiguity residue", "What no check can settle without asking a human."),
             ("g1", "The first-order twist", "Z3 finds two requests that break the simple story."),
         ]),
    dict(id="trust", short="Who checks?", n=2, glyph="②", name="Who checks the checker?", paper="p2",
         question="A machine says “proved”. What exactly did it check, and what must you still trust?",
         aha_lecture="g2", aha_slide="Why Paper 2 bans native_decide",
         aha="Checking a proof is type-checking a program, so the writer, even an LLM, needs no trust "
             "at all. Trust is exactly the list of axioms, and #print axioms is the receipt.",
         stations=[
             ("b1", "Vacuous truth: impossible assumptions prove anything", "A true statement can say nothing."),
             ("b1", "Specification drift", "A proof of the wrong statement is still a proof."),
             ("b2", "You (or an AI) write; a small kernel checks", "Anyone may write; a tiny kernel checks."),
             ("b2", "Statement vs proof", "The kernel checks the proof, never your intent."),
             ("b2", "How Paper 2 scores a proof", "A shorter proof of the same statement wins."),
             ("u1", "What is an interactive theorem prover?", "You and the machine build proofs together."),
             ("u1", "Types are values too", "Types are things you can compute with."),
             ("u2", "The Curry–Howard correspondence", "Propositions are types; proofs are programs."),
             ("u2", "Decision procedures: omega and decide", "Some proofs are found by an algorithm."),
             ("u2", "Induction", "Recursion and induction are the same idea."),
             ("u3", "The kernel and the trusted base", "Exactly what you must trust, written down."),
             ("u3", "sorry, axioms, native_decide", "Three ways to make the kernel take your word."),
             ("u3", "Refactoring: same statement, different proof", "Change the proof, keep the statement."),
             ("g2", "Architecture: the de Bruijn criterion", "A small checker makes a large system trustworthy."),
             ("g2", "The three axioms", "Everything rests on three named axioms."),
             ("g2", "Why Paper 2 bans native_decide", "One switch, and Lean proves False."),
             ("g2", "Statement preservation is a kernel check", "“Same statement” is itself machine-checked."),
         ]),
    dict(id="numbers", short="Rounding", n=3, glyph="③", name="Numbers that round", paper="p3",
         question="A computation is “correct in theory”. What does the computer actually produce?",
         aha_lecture="g2", aha_slide="Discretization: consistency and the optimal step",
         aha="The error curve is a V. The best step is a balance you can compute, near 1e-8 and not "
             "1e-16. A theorem about the reals says nothing about floats until rounding is an explicit hypothesis.",
         stations=[
             ("b2", "Computers can't store 0.1 exactly", "0.1 has no exact binary form."),
             ("b2", "The order of additions matters", "Addition stops being associative."),
             ("b2", "Experiment: smaller h is better", "Shrinking h helps… until it hurts."),
             ("b2", "The rule: the spectral radius must be below 1", "One number decides if guessing converges."),
             ("b2", "Three ways Paper 3's AI went wrong", "Where an AI's numerics proofs went astray."),
             ("u3", "Experiment: truncation vs rounding", "Two errors pulling in opposite directions."),
             ("u3", "Experiment: Jacobi converges, or not", "Same method, two matrices, two fates."),
             ("u3", "Floating point (IEEE-754 binary64)", "The precise model: unit roundoff u = 2⁻⁵³."),
             ("u3", "Summation error: recursive vs tree", "The order of summation changes the bound."),
             ("g2", "Floating point: the model is a hypothesis", "Rounding enters a proof as an assumption."),
             ("g2", "Summation error bounds", "Higham’s γₙ, proved."),
             ("g2", "Discretization: consistency and the optimal step", "The best step size is computable."),
             ("g2", "Stationary iterations and the spectral radius", "Jacobi diverges where Gauss–Seidel converges."),
             ("g2", "Conjugate gradients", "Exact in at most n steps, in exact arithmetic."),
             ("g2", "Paper 3's evidence, organised by failure mode", "The failures, sorted by cause."),
         ]),
    dict(id="guess", short="Guessing", n=4, glyph="④", name="Machines that guess", paper=None,
         question="Language models are brilliant and unreliable. How do you use one safely?",
         aha_lecture="g2", aha_slide="Three ways to make an unreliable generator safe",
         aha="An unreliable generator becomes safe when you pair it with a sound checker and a precise statement.",
         stations=[
             ("b1", "Step 1: group the AI's guesses", "An AI gives you candidates, not answers."),
             ("b2", "How AI language models answer", "A language model samples; it does not look things up."),
             ("b2", "Coding agents: an AI in a loop with tools", "Put the model in a loop with tools."),
             ("b2", "Why agents drift, and three defences", "Agents drift; here is how to stop them."),
             ("u1", "AI-assisted formalisation: current research", "The three papers, in one slide."),
             ("u3", "LLMs: sampling and selection", "Sample many, then select well."),
             ("u3", "Serving vocabulary, and why agents drift", "The words you need for Paper 2."),
             ("g1", "The statistical baselines", "Majority vote and its cousins, measured."),
             ("g1", "Reading the evaluation critically", "What the numbers do and do not show."),
             ("g2", "Contrast with Paper 1: the oracle is perfect here", "When the checker is perfect, guess freely."),
             ("g2", "LLMs as samplers and as oracles", "Two jobs for one model."),
             ("g2", "Three ways to make an unreliable generator safe", "Generate, check, and say what is unchecked."),
         ]),
]
THREAD = {t["id"]: t for t in THREADS}

# ---------------------------------------------------------------- the concept (spiral) index
# Each step: (lecture, slide title or prefix). Listed in the order the course meets them.
CONCEPTS = [
    ("Entailment", "u ⊨ v: every situation that passes u passes v.", "formula",
     [("b1", "\"u entails v\""), ("u3", "Entailment and logical strength"), ("g1", "⊨ versus ⊢")]),
    ("Sufficient vs necessary", "Two one-sided ways a formula can be adequate.", "formula",
     [("b1", "Sufficient and necessary"), ("u3", "Sufficient vs necessary"), ("g1", "The problem, stated precisely")]),
    ("Frontier", "The best candidates on each side of the intent.", "formula",
     [("b1", "Step 3: find the two frontiers"), ("u3", "Computing the frontiers"),
      ("g1", "The searches and the oracle contract")]),
    ("Lattice, Heyting and Boolean algebra", "Orders with meets and joins; how much logic they support.", "formula",
     [("b1", "Lattices, Boolean and Heyting algebras"), ("u3", "Lattices, Boolean and Heyting algebras"),
      ("g1", "Heyting, co-Heyting, Boolean")]),
    ("Galois connection (adjunction)", "l a ≤ b ⟺ a ≤ u b: the shape of every “best approximation”.", "formula",
     [("b1", "Adjunctions: residual and co-residual"), ("u3", "Adjunctions (Galois connections)"),
      ("g1", "Galois connections")]),
    ("Ambiguity residue", "What remains undecided after the searches.", "formula",
     [("b1", "Step 4: the gap tells you what to ask"), ("g1", "The ambiguity residue")]),
    ("Vacuous truth", "From impossible assumptions, anything follows.", "trust",
     [("b1", "Vacuous truth"), ("u3", "Contexts, and vacuous truth")]),
    ("Specification drift", "The statement quietly changes while the proof still checks.", "trust",
     [("b1", "Specification drift"), ("u3", "Specification drift"),
      ("g2", "Paper 3's evidence, organised by failure mode")]),
    ("Kernel and trusted base", "The small checker, and everything you must trust besides it.", "trust",
     [("b2", "You (or an AI) write; a small kernel checks"), ("u3", "The kernel and the trusted base"),
      ("g2", "Architecture: the de Bruijn criterion")]),
    ("Curry–Howard", "Propositions are types, proofs are programs.", "trust",
     [("u2", "The Curry–Howard correspondence"), ("u2", "Term-mode proofs"), ("g2", "Definitional equality")]),
    ("Tactics", "Commands that build proof terms for you.", "trust",
     [("b2", "Tactics: commands that build proofs for you"), ("u2", "Tactics: building the proof step by step"),
      ("u3", "Tactics and libraries you will meet")]),
    ("Inductive types and induction", "Data defined by constructors, and proofs by recursion.", "trust",
     [("u1", "Inductive types: enumerations"), ("u1", "Build your own natural numbers"), ("u2", "Induction")]),
    ("Axioms and native_decide", "What the kernel takes on faith, and how to see it.", "trust",
     [("b2", "native_decide and the trusted base"), ("u3", "sorry, axioms, native_decide"),
      ("g2", "Why Paper 2 bans native_decide")]),
    ("SMT solver", "A push-button hunter for counterexamples.", "formula",
     [("b2", "SMT solvers"), ("u3", "SAT and SMT solvers"), ("g2", "Inside an SMT solver")]),
    ("Soundness and completeness", "Never wrong when it says yes; never silent when it should.", "formula",
     [("b2", "Sound and complete: the bouncer"), ("u3", "Soundness and completeness"),
      ("g1", "Theorem 23 (safety)")]),
    ("Floating point and unit roundoff", "binary64 rounds every result; u = 2⁻⁵³.", "numbers",
     [("b2", "Computers can't store 0.1 exactly"), ("u3", "Floating point (IEEE-754 binary64)"),
      ("g2", "Floating point: the model is a hypothesis")]),
    ("Summation error (γₙ)", "How rounding accumulates over n additions.", "numbers",
     [("b2", "The order of additions matters"), ("u3", "Summation error: recursive vs tree"),
      ("g2", "Summation error bounds")]),
    ("Truncation vs rounding", "Small h cuts one error and feeds the other.", "numbers",
     [("b2", "Experiment: smaller h is better"), ("u3", "Experiment: truncation vs rounding"),
      ("g2", "Discretization: consistency and the optimal step")]),
    ("Spectral radius", "The largest |eigenvalue|: below 1, the iteration converges.", "numbers",
     [("b2", "The rule: the spectral radius must be below 1"), ("u3", "Iterative solvers and the spectral radius"),
      ("g2", "Stationary iterations and the spectral radius")]),
    ("Conjugate gradient", "The Krylov method that is exact in n steps.", "numbers",
     [("b2", "Conjugate gradient (CG)"), ("u3", "Krylov methods: conjugate gradient"), ("g2", "Conjugate gradients")]),
    ("Kronecker products", "Grids as vectors, and the index lemma that proves code equal.", "numbers",
     [("b2", "Kronecker products and program equivalence"), ("u3", "Kronecker products and program equivalence"),
      ("g2", "Implementation layer: the Kronecker index lemma")]),
    ("Sampling and selection", "Draw many answers, then choose: vote, rank or check.", "guess",
     [("b2", "How AI language models answer"), ("u3", "LLMs: sampling and selection"),
      ("g2", "LLMs as samplers and as oracles")]),
    ("Coding agents", "A model in a loop with tools, and why it drifts.", "guess",
     [("b2", "Coding agents"), ("u3", "Coding agents"), ("g2", "Three ways to make an unreliable generator safe")]),
]
