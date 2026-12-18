# # # """pytest unit tests for the intent router. Run from project root:  pytest -v"""
# # # import pytest
# # # from app.utils.chatbot_service import classify_intent


# # # @pytest.mark.parametrize("msg, expected", [
# # #     ("Give me a hint for Two Sum", "HINT"),
# # #     ("I'm stuck on Merge Intervals", "HINT"),
# # #     ("Review code: def f(): pass", "CODE_REVIEW"),
# # #     ("Wrong answer on test case 23", "DEBUG"),
# # #     ("What is the time complexity of merge sort?", "COMPLEXITY"),
# # #     ("Give me a DSA roadmap", "STUDY_PLAN"),
# # #     ("What are my weak topics?", "WEAK_TOPICS"),
# # #     ("What should I study next?", "NEXT_TOPIC"),
# # #     ("Explain dynamic programming", "CONCEPT"),
# # #     ("Hi", "GENERAL"),
# # # ])
# # # def test_each_mode_routes(msg, expected):
# # #     assert classify_intent(msg) == expected


# # # @pytest.mark.parametrize("msg", ["next hint", "another hint", "more hint", "  Next Hint  "])
# # # def test_next_hint_follow_up(msg):
# # #     assert classify_intent(msg, has_last_problem=True) == "NEXT_HINT"


# # # def test_next_hint_without_previous_problem():
# # #     assert classify_intent("next hint", has_last_problem=False) == "NEXT_HINT_NO_CONTEXT"


# # # def test_priority_error_beats_explain():
# # #     assert classify_intent("Explain why I get a runtime error") == "DEBUG"


# # # def test_empty_message_falls_back():
# # #     assert classify_intent("") == "GENERAL"


# # """pytest unit tests for the intent router. Run from project root:  pytest -v"""
# # import pytest
# # from app.utils.chatbot_service import classify_intent


# # @pytest.mark.parametrize("msg, expected", [
# #     ("Give me a hint for Two Sum", "HINT"),
# #     ("I'm stuck on Merge Intervals", "HINT"),
# #     ("Review code: def f(): pass", "CODE_REVIEW"),
# #     ("Wrong answer on test case 23", "DEBUG"),
# #     ("What is the time complexity of merge sort?", "COMPLEXITY"),
# #     ("Give me a DSA roadmap", "STUDY_PLAN"),
# #     ("What are my weak topics?", "WEAK_TOPICS"),
# #     ("What should I study next?", "NEXT_TOPIC"),
# #     ("Explain dynamic programming", "CONCEPT"),
# #     ("Hi", "GENERAL"),
# # ])
# # def test_each_mode_routes(msg, expected):
# #     assert classify_intent(msg) == expected


# # @pytest.mark.parametrize("msg", ["next hint", "another hint", "more hint", "  Next Hint  "])
# # def test_next_hint_follow_up(msg):
# #     assert classify_intent(msg, has_last_problem=True) == "NEXT_HINT"


# # def test_next_hint_without_previous_problem():
# #     assert classify_intent("next hint", has_last_problem=False) == "NEXT_HINT_NO_CONTEXT"


# # def test_priority_error_beats_explain():
# #     assert classify_intent("Explain why I get a runtime error") == "DEBUG"


# # def test_empty_message_falls_back():
# #     assert classify_intent("") == "GENERAL"


# # # ---------------- keyword fixes (whole-word matching) ----------------

# # @pytest.mark.parametrize("msg, expected", [
# #     ("How do I debug faster in general?", "GENERAL"),      # 'debug' is not 'bug'
# #     ("Can I tweak the window size?", "GENERAL"),            # 'tweak' is not 'weak'
# #     ("Next hint please", "NEXT_HINT"),
# #     ("TLE on the last test case", "DEBUG"),
# #     ("I get an IndexError on line 4", "DEBUG"),            # error inside a word
# #     ("whats a trie", "CONCEPT"),
# # ])
# # def test_keyword_edge_cases(msg, expected):
# #     assert classify_intent(msg, has_last_problem=True) == expected


# # # ---------------- hybrid router (LLM is mocked: no API calls) ----------------
# # from app.utils.chatbot_service import route_intent


# # def test_keyword_hit_skips_llm():
# #     def llm_should_not_run(m):
# #         raise AssertionError("LLM called for a keyword match")
# #     assert route_intent("Explain heaps", llm=llm_should_not_run) == "CONCEPT"


# # def test_small_talk_skips_llm():
# #     def llm_should_not_run(m):
# #         raise AssertionError("LLM called for small talk")
# #     assert route_intent("Thanks!", llm=llm_should_not_run) == "GENERAL"


# # def test_paraphrase_goes_to_llm():
# #     assert route_intent("Teach me backtracking", llm=lambda m: "CONCEPT") == "CONCEPT"


# # def test_llm_next_hint_needs_previous_problem():
# #     assert route_intent("one more clue", has_last_problem=False,
# #                         llm=lambda m: "NEXT_HINT") == "NEXT_HINT_NO_CONTEXT"
# #     assert route_intent("one more clue", has_last_problem=True,
# #                         llm=lambda m: "NEXT_HINT") == "NEXT_HINT"


# # def test_llm_failure_falls_back_to_general():
# #     from app.utils.chatbot_service import classify_intent_llm
# #     # No GEMINI_API_KEY in the test env -> client raises -> must return GENERAL, not crash
# #     import os
# #     key = os.environ.pop("GEMINI_API_KEY", None)
# #     try:
# #         assert classify_intent_llm("Teach me backtracking") in ("GENERAL", "CONCEPT")
# #     finally:
# #         if key:
# #             os.environ["GEMINI_API_KEY"] = key

# """pytest unit tests for the intent router. Run from project root:  pytest -v"""
# import pytest
# from app.utils.chatbot_service import classify_intent


# @pytest.mark.parametrize("msg, expected", [
#     ("Give me a hint for Two Sum", "HINT"),
#     ("I'm stuck on Merge Intervals", "HINT"),
#     ("Review code: def f(): pass", "CODE_REVIEW"),
#     ("Wrong answer on test case 23", "DEBUG"),
#     ("What is the time complexity of merge sort?", "COMPLEXITY"),
#     ("Give me a DSA roadmap", "STUDY_PLAN"),
#     ("What are my weak topics?", "WEAK_TOPICS"),
#     ("What should I study next?", "NEXT_TOPIC"),
#     ("Explain dynamic programming", "CONCEPT"),
#     ("Hi", "GENERAL"),
# ])
# def test_each_mode_routes(msg, expected):
#     assert classify_intent(msg) == expected


# @pytest.mark.parametrize("msg", ["next hint", "another hint", "more hint", "  Next Hint  "])
# def test_next_hint_follow_up(msg):
#     assert classify_intent(msg, has_last_problem=True) == "NEXT_HINT"


# def test_next_hint_without_previous_problem():
#     assert classify_intent("next hint", has_last_problem=False) == "NEXT_HINT_NO_CONTEXT"


# def test_priority_error_beats_explain():
#     assert classify_intent("Explain why I get a runtime error") == "DEBUG"


# def test_empty_message_falls_back():
#     assert classify_intent("") == "GENERAL"


# # ---------------- keyword fixes (whole-word matching) ----------------

# @pytest.mark.parametrize("msg, expected", [
#     ("How do I debug faster in general?", "GENERAL"),      # 'debug' is not 'bug'
#     ("Can I tweak the window size?", "GENERAL"),            # 'tweak' is not 'weak'
#     ("Next hint please", "NEXT_HINT"),
#     ("TLE on the last test case", "DEBUG"),
#     ("I get an IndexError on line 4", "DEBUG"),            # error inside a word
# ])
# def test_keyword_edge_cases(msg, expected):
#     assert classify_intent(msg, has_last_problem=True) == expected


# # ---------------- hybrid router (LLM is mocked: no API calls) ----------------
# from app.utils.chatbot_service import route_intent


# def test_keyword_hit_skips_llm():
#     def llm_should_not_run(m):
#         raise AssertionError("LLM called for a keyword match")
#     assert route_intent("Explain heaps", llm=llm_should_not_run) == "CONCEPT"


# def test_small_talk_skips_llm():
#     def llm_should_not_run(m):
#         raise AssertionError("LLM called for small talk")
#     assert route_intent("Thanks!", llm=llm_should_not_run) == "GENERAL"


# NO_LLM = lambda m: "GENERAL"   # simulates Gemini being unavailable


# @pytest.mark.parametrize("msg, expected", [
#     ("Teach me backtracking", "CONCEPT"),
#     ("whats a trie", "CONCEPT"),
#     ("Which topics am I bad at?", "WEAK_TOPICS"),
#     ("give me one more clue", "NEXT_HINT"),
#     ("Is this O(n log n) or O(n)?", "COMPLEXITY"),
# ])
# def test_ml_model_handles_paraphrases_without_llm(msg, expected):
#     assert route_intent(msg, has_last_problem=True, llm=NO_LLM) == expected


# def test_unsure_ml_asks_llm():
#     # gibberish -> ML confidence is low -> the LLM's answer is used
#     assert route_intent("qwzx plmk", llm=lambda m: "CONCEPT") == "CONCEPT"


# def test_debug_beats_hint():
#     assert classify_intent("I'm stuck because of a bug in my code") == "DEBUG"


# def test_llm_next_hint_needs_previous_problem():
#     assert route_intent("one more clue", has_last_problem=False,
#                         llm=lambda m: "NEXT_HINT") == "NEXT_HINT_NO_CONTEXT"
#     assert route_intent("one more clue", has_last_problem=True,
#                         llm=lambda m: "NEXT_HINT") == "NEXT_HINT"


# def test_llm_failure_falls_back_to_general():
#     from app.utils.chatbot_service import classify_intent_llm
#     # No GEMINI_API_KEY in the test env -> client raises -> must return GENERAL, not crash
#     import os
#     key = os.environ.pop("GEMINI_API_KEY", None)
#     try:
#         assert classify_intent_llm("Teach me backtracking") in ("GENERAL", "CONCEPT")
#     finally:
#         if key:
#             os.environ["GEMINI_API_KEY"] = key


# @pytest.mark.parametrize("msg", ["Thanks, that helped!", "ok thank you", "hello there"])
# def test_small_talk_never_becomes_next_hint(msg):
#     # 'thanks' must never trigger NEXT_HINT, which would reveal more of the solution
#     assert route_intent(msg, has_last_problem=True, llm=NO_LLM) == "GENERAL"


# def test_ok_prefix_still_classified():
#     assert route_intent("ok whats the next clue", has_last_problem=True, llm=NO_LLM) == "NEXT_HINT"

"""
Intent-router evaluation for EduMentor (app/utils/chatbot_service.py -> classify_intent).
Run from the project root:
    python -m tests.eval_intent_classifier          # keywords only (free)
    python -m tests.eval_intent_classifier --ml     # keywords + local ML model (free)
    python -m tests.eval_intent_classifier --llm    # full 3-tier, needs GEMINI_API_KEY in .env
    python -m tests.eval_intent_classifier --ml --holdout                      # unseen messages
    python -m tests.eval_intent_classifier --ml --holdout tests/my_messages.txt  # your own file

Offline test harness for EduMentor's intent router (app/utils/chatbot_service.py -> ask_chatbot).

classify_intent() below is an exact copy of the if-chain in ask_chatbot(), but it returns
a label instead of calling Gemini, so you can measure routing without spending API calls.
Recommended: move this function into chatbot_service.py and have ask_chatbot() call it,
so the test always exercises the real code.

Run:  pip install scikit-learn --break-system-packages   (or just: pip install scikit-learn)
      python test_intent_classifier.py
"""
from collections import Counter

try:
    from sklearn.metrics import classification_report, confusion_matrix
    HAVE_SK = True
except ImportError:
    HAVE_SK = False


import sys
import time

from app.utils.chatbot_service import classify_intent, route_intent, classify_intent_llm

USE_LLM = "--llm" in sys.argv
USE_ML = USE_LLM or "--ml" in sys.argv
if USE_LLM:
    from dotenv import load_dotenv
    load_dotenv()
    import os
    if not os.getenv("GEMINI_API_KEY"):
        sys.exit("GEMINI_API_KEY not found. Add it to .env in the project root, then re-run with --llm.")


# (message, expected_label, group)
# group: A = clear keyword match, B = natural paraphrase (no exact keyword),
#        C = two intents' keywords in one message (tests priority order),
#        D = substring trap / edge case
TESTS = [
    # ---------- HINT ----------
    ("Give me a hint for Two Sum", "HINT", "A"),
    ("I'm stuck on Longest Substring Without Repeating Characters", "HINT", "A"),
    ("Can you help solve Trapping Rain Water?", "HINT", "A"),
    ("Nudge me in the right direction for Coin Change, don't give the answer", "HINT", "B"),
    ("I can't figure out how to start Merge Intervals", "HINT", "B"),
    ("What's the first step for Number of Islands?", "HINT", "B"),

    # ---------- NEXT_HINT (follow-up after a hint) ----------
    ("next hint", "NEXT_HINT", "A"),
    ("another hint", "NEXT_HINT", "A"),
    ("more hint", "NEXT_HINT", "A"),
    ("Next hint please", "NEXT_HINT", "D"),
    ("give me one more clue", "NEXT_HINT", "B"),

    # ---------- CODE_REVIEW ----------
    ("Review code: def two_sum(a,t): return [i for i in a]", "CODE_REVIEW", "A"),
    ("Rate code quality of my binary search", "CODE_REVIEW", "A"),
    ("Can you review my code for reversing a linked list?", "CODE_REVIEW", "B"),
    ("Is this solution clean? def rev(s): return s[::-1]", "CODE_REVIEW", "B"),
    ("Give feedback on my DFS implementation", "CODE_REVIEW", "B"),

    # ---------- DEBUG ----------
    ("I'm getting an IndexError in my sliding window code", "DEBUG", "A"),
    ("Wrong answer on test case 23 of Valid Parentheses", "DEBUG", "A"),
    ("There's a bug in my quicksort", "DEBUG", "A"),
    ("My code fails for an empty array input", "DEBUG", "B"),
    ("Why does my recursion never stop?", "DEBUG", "B"),
    ("TLE on the last test case of LIS", "DEBUG", "B"),

    # ---------- COMPLEXITY ----------
    ("What is the time complexity of merge sort?", "COMPLEXITY", "A"),
    ("How do I optimize this O(n^2) two-sum?", "COMPLEXITY", "A"),
    ("Space complexity of BFS on a grid?", "COMPLEXITY", "A"),
    ("Is this O(n log n) or O(n)?", "COMPLEXITY", "B"),
    ("Can this run faster than nested loops?", "COMPLEXITY", "B"),
    ("How much memory does this recursion use?", "COMPLEXITY", "B"),

    # ---------- STUDY_PLAN ----------
    ("Make me a study plan for the next week", "STUDY_PLAN", "A"),
    ("Give me a DSA roadmap", "STUDY_PLAN", "A"),
    ("Am I placement ready?", "STUDY_PLAN", "A"),
    ("Plan my next 7 days of practice", "STUDY_PLAN", "B"),
    ("How should I prepare for Amazon interviews in a month?", "STUDY_PLAN", "B"),

    # ---------- WEAK_TOPICS ----------
    ("What are my weak topics?", "WEAK_TOPICS", "A"),
    ("Show my weak areas", "WEAK_TOPICS", "A"),
    ("Which topics am I bad at?", "WEAK_TOPICS", "B"),
    ("Where am I struggling the most?", "WEAK_TOPICS", "B"),

    # ---------- NEXT_TOPIC ----------
    ("What should I study next?", "NEXT_TOPIC", "A"),
    ("what should i study today", "NEXT_TOPIC", "A"),
    ("Which topic should I pick up next?", "NEXT_TOPIC", "B"),
    ("What do I learn after arrays?", "NEXT_TOPIC", "B"),

    # ---------- CONCEPT ----------
    ("What is a segment tree?", "CONCEPT", "A"),
    ("Explain dynamic programming", "CONCEPT", "A"),
    ("Explain Kadane's algorithm with an example", "CONCEPT", "A"),
    ("How does a heap work?", "CONCEPT", "B"),
    ("Teach me backtracking", "CONCEPT", "B"),
    ("Difference between BFS and DFS?", "CONCEPT", "B"),

    # ---------- GENERAL (fallback) ----------
    ("Hi", "GENERAL", "A"),
    ("Thanks, that helped!", "GENERAL", "A"),
    ("Tell me a joke", "GENERAL", "A"),

    # ---------- C: priority-order conflicts ----------
    ("I'm stuck because of a bug in my code", "DEBUG", "C"),
    ("Explain why I get a runtime error here", "DEBUG", "C"),
    ("What is the complexity of my code and can you review code style?", "CODE_REVIEW", "C"),
    ("Give me a hint to optimize this from O(n^2)", "HINT", "C"),
    ("Explain the time complexity of heapify", "COMPLEXITY", "C"),
    ("Make a study plan focused on my weak topics", "STUDY_PLAN", "C"),

    # ---------- D: substring traps / edge cases ----------
    ("How do I debug faster in general?", "GENERAL", "D"),
    ("Can I tweak the window size in sliding window?", "CONCEPT", "D"),
    ("I think my approach is right, is it?", "GENERAL", "D"),
    ("   EXPLAIN   TRIES   ", "CONCEPT", "D"),
    ("", "GENERAL", "D"),
    ("whats a trie", "CONCEPT", "D"),
]


def load_holdout(path):
    """Read 'message | LABEL' lines; '#' lines are comments."""
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            msg, label = line.rsplit("|", 1)
            rows.append((msg.strip(), label.strip().upper(), "H"))
    return rows


def main():
    global TESTS
    if "--holdout" in sys.argv:
        i = sys.argv.index("--holdout")
        path = sys.argv[i + 1] if i + 1 < len(sys.argv) else "tests/holdout_messages.txt"
        TESTS = load_holdout(path)
        print(f"Test set: {path} ({len(TESTS)} unseen messages)")
    y_true, y_pred, fails = [], [], []
    llm_calls, llm_time = 0, 0.0

    def counting_llm(m):
        nonlocal llm_calls, llm_time
        t0 = time.perf_counter()
        label = classify_intent_llm(m)
        llm_time += time.perf_counter() - t0
        llm_calls += 1
        return label

    if USE_LLM:
        mode = "FULL: keywords -> ML model -> Gemini Flash"
    elif USE_ML:
        mode = "keywords -> ML model (no API calls)"
    else:
        mode = "KEYWORDS ONLY"
    print(f"Mode: {mode}\n")
    for msg, expected, group in TESTS:
        if USE_LLM:
            pred = route_intent(msg, has_last_problem=True, llm=counting_llm)
        elif USE_ML:
            pred = route_intent(msg, has_last_problem=True, llm=lambda m: "GENERAL")
        else:
            pred = classify_intent(msg, has_last_problem=True)
        y_true.append(expected)
        y_pred.append(pred)
        if pred != expected:
            fails.append((group, msg, expected, pred))

    n = len(TESTS)
    acc = sum(t == p for t, p in zip(y_true, y_pred)) / n
    print(f"Overall accuracy: {acc:.1%}  ({n - len(fails)}/{n})")
    if USE_LLM:
        avg = (llm_time / llm_calls * 1000) if llm_calls else 0
        print(f"LLM calls: {llm_calls}/{n} messages   avg LLM latency: {avg:.0f} ms")
    print()

    by_group = Counter(g for _, _, g in TESTS)
    if "H" in by_group:
        by_group = Counter()   # holdout has no A/B/C/D groups
    fail_group = Counter(f[0] for f in fails)
    names = {"A": "Clear keyword", "B": "Paraphrase", "C": "Conflicting intents", "D": "Edge cases"}
    for g in [g for g in "ABCD" if by_group[g]]:
        ok = by_group[g] - fail_group[g]
        print(f"  {names[g]:<20} {ok}/{by_group[g]}  ({ok / by_group[g]:.0%})")
    print()

    if HAVE_SK:
        labels = sorted(set(y_true) | set(y_pred))
        print(classification_report(y_true, y_pred, labels=labels, zero_division=0))
        print("Confusion matrix (rows = expected, cols = predicted):")
        print("            " + " ".join(l[:6].rjust(6) for l in labels))
        for l, row in zip(labels, confusion_matrix(y_true, y_pred, labels=labels)):
            print(l[:11].ljust(12) + " ".join(str(v).rjust(6) for v in row))
        print()

    print("Misrouted messages:")
    for g, msg, exp, pred in fails:
        print(f"  [{g}] {msg!r:<65} expected={exp:<12} got={pred}")


if __name__ == "__main__":
    main()