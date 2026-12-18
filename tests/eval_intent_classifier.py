# # """
# # Intent-router evaluation for EduMentor (app/utils/chatbot_service.py -> classify_intent).
# # Run from the project root:  python -m tests.eval_intent_classifier

# # Offline test harness for EduMentor's intent router (app/utils/chatbot_service.py -> ask_chatbot).

# # classify_intent() below is an exact copy of the if-chain in ask_chatbot(), but it returns
# # a label instead of calling Gemini, so you can measure routing without spending API calls.
# # Recommended: move this function into chatbot_service.py and have ask_chatbot() call it,
# # so the test always exercises the real code.

# # Run:  pip install scikit-learn --break-system-packages   (or just: pip install scikit-learn)
# #       python test_intent_classifier.py
# # """
# # from collections import Counter

# # try:
# #     from sklearn.metrics import classification_report, confusion_matrix
# #     HAVE_SK = True
# # except ImportError:
# #     HAVE_SK = False


# # from app.utils.chatbot_service import classify_intent


# # # (message, expected_label, group)
# # # group: A = clear keyword match, B = natural paraphrase (no exact keyword),
# # #        C = two intents' keywords in one message (tests priority order),
# # #        D = substring trap / edge case
# # TESTS = [
# #     # ---------- HINT ----------
# #     ("Give me a hint for Two Sum", "HINT", "A"),
# #     ("I'm stuck on Longest Substring Without Repeating Characters", "HINT", "A"),
# #     ("Can you help solve Trapping Rain Water?", "HINT", "A"),
# #     ("Nudge me in the right direction for Coin Change, don't give the answer", "HINT", "B"),
# #     ("I can't figure out how to start Merge Intervals", "HINT", "B"),
# #     ("What's the first step for Number of Islands?", "HINT", "B"),

# #     # ---------- NEXT_HINT (follow-up after a hint) ----------
# #     ("next hint", "NEXT_HINT", "A"),
# #     ("another hint", "NEXT_HINT", "A"),
# #     ("more hint", "NEXT_HINT", "A"),
# #     ("Next hint please", "NEXT_HINT", "D"),
# #     ("give me one more clue", "NEXT_HINT", "B"),

# #     # ---------- CODE_REVIEW ----------
# #     ("Review code: def two_sum(a,t): return [i for i in a]", "CODE_REVIEW", "A"),
# #     ("Rate code quality of my binary search", "CODE_REVIEW", "A"),
# #     ("Can you review my code for reversing a linked list?", "CODE_REVIEW", "B"),
# #     ("Is this solution clean? def rev(s): return s[::-1]", "CODE_REVIEW", "B"),
# #     ("Give feedback on my DFS implementation", "CODE_REVIEW", "B"),

# #     # ---------- DEBUG ----------
# #     ("I'm getting an IndexError in my sliding window code", "DEBUG", "A"),
# #     ("Wrong answer on test case 23 of Valid Parentheses", "DEBUG", "A"),
# #     ("There's a bug in my quicksort", "DEBUG", "A"),
# #     ("My code fails for an empty array input", "DEBUG", "B"),
# #     ("Why does my recursion never stop?", "DEBUG", "B"),
# #     ("TLE on the last test case of LIS", "DEBUG", "B"),

# #     # ---------- COMPLEXITY ----------
# #     ("What is the time complexity of merge sort?", "COMPLEXITY", "A"),
# #     ("How do I optimize this O(n^2) two-sum?", "COMPLEXITY", "A"),
# #     ("Space complexity of BFS on a grid?", "COMPLEXITY", "A"),
# #     ("Is this O(n log n) or O(n)?", "COMPLEXITY", "B"),
# #     ("Can this run faster than nested loops?", "COMPLEXITY", "B"),
# #     ("How much memory does this recursion use?", "COMPLEXITY", "B"),

# #     # ---------- STUDY_PLAN ----------
# #     ("Make me a study plan for the next week", "STUDY_PLAN", "A"),
# #     ("Give me a DSA roadmap", "STUDY_PLAN", "A"),
# #     ("Am I placement ready?", "STUDY_PLAN", "A"),
# #     ("Plan my next 7 days of practice", "STUDY_PLAN", "B"),
# #     ("How should I prepare for Amazon interviews in a month?", "STUDY_PLAN", "B"),

# #     # ---------- WEAK_TOPICS ----------
# #     ("What are my weak topics?", "WEAK_TOPICS", "A"),
# #     ("Show my weak areas", "WEAK_TOPICS", "A"),
# #     ("Which topics am I bad at?", "WEAK_TOPICS", "B"),
# #     ("Where am I struggling the most?", "WEAK_TOPICS", "B"),

# #     # ---------- NEXT_TOPIC ----------
# #     ("What should I study next?", "NEXT_TOPIC", "A"),
# #     ("what should i study today", "NEXT_TOPIC", "A"),
# #     ("Which topic should I pick up next?", "NEXT_TOPIC", "B"),
# #     ("What do I learn after arrays?", "NEXT_TOPIC", "B"),

# #     # ---------- CONCEPT ----------
# #     ("What is a segment tree?", "CONCEPT", "A"),
# #     ("Explain dynamic programming", "CONCEPT", "A"),
# #     ("Explain Kadane's algorithm with an example", "CONCEPT", "A"),
# #     ("How does a heap work?", "CONCEPT", "B"),
# #     ("Teach me backtracking", "CONCEPT", "B"),
# #     ("Difference between BFS and DFS?", "CONCEPT", "B"),

# #     # ---------- GENERAL (fallback) ----------
# #     ("Hi", "GENERAL", "A"),
# #     ("Thanks, that helped!", "GENERAL", "A"),
# #     ("Tell me a joke", "GENERAL", "A"),

# #     # ---------- C: priority-order conflicts ----------
# #     ("I'm stuck because of a bug in my code", "DEBUG", "C"),
# #     ("Explain why I get a runtime error here", "DEBUG", "C"),
# #     ("What is the complexity of my code and can you review code style?", "CODE_REVIEW", "C"),
# #     ("Give me a hint to optimize this from O(n^2)", "HINT", "C"),
# #     ("Explain the time complexity of heapify", "COMPLEXITY", "C"),
# #     ("Make a study plan focused on my weak topics", "STUDY_PLAN", "C"),

# #     # ---------- D: substring traps / edge cases ----------
# #     ("How do I debug faster in general?", "GENERAL", "D"),
# #     ("Can I tweak the window size in sliding window?", "CONCEPT", "D"),
# #     ("I think my approach is right, is it?", "GENERAL", "D"),
# #     ("   EXPLAIN   TRIES   ", "CONCEPT", "D"),
# #     ("", "GENERAL", "D"),
# #     ("whats a trie", "CONCEPT", "D"),
# # ]


# # def main():
# #     y_true, y_pred, fails = [], [], []
# #     for msg, expected, group in TESTS:
# #         pred = classify_intent(msg, has_last_problem=True)
# #         y_true.append(expected)
# #         y_pred.append(pred)
# #         if pred != expected:
# #             fails.append((group, msg, expected, pred))

# #     n = len(TESTS)
# #     acc = sum(t == p for t, p in zip(y_true, y_pred)) / n
# #     print(f"Overall accuracy: {acc:.1%}  ({n - len(fails)}/{n})\n")

# #     by_group = Counter(g for _, _, g in TESTS)
# #     fail_group = Counter(f[0] for f in fails)
# #     names = {"A": "Clear keyword", "B": "Paraphrase", "C": "Conflicting intents", "D": "Edge cases"}
# #     for g in "ABCD":
# #         ok = by_group[g] - fail_group[g]
# #         print(f"  {names[g]:<20} {ok}/{by_group[g]}  ({ok / by_group[g]:.0%})")
# #     print()

# #     if HAVE_SK:
# #         labels = sorted(set(y_true) | set(y_pred))
# #         print(classification_report(y_true, y_pred, labels=labels, zero_division=0))
# #         print("Confusion matrix (rows = expected, cols = predicted):")
# #         print("            " + " ".join(l[:6].rjust(6) for l in labels))
# #         for l, row in zip(labels, confusion_matrix(y_true, y_pred, labels=labels)):
# #             print(l[:11].ljust(12) + " ".join(str(v).rjust(6) for v in row))
# #         print()

# #     print("Misrouted messages:")
# #     for g, msg, exp, pred in fails:
# #         print(f"  [{g}] {msg!r:<65} expected={exp:<12} got={pred}")


# # if __name__ == "__main__":
# #     main()

# """
# Intent-router evaluation for EduMentor (app/utils/chatbot_service.py -> classify_intent).
# Run from the project root:
#     python -m tests.eval_intent_classifier          # keywords only (free)
#     python -m tests.eval_intent_classifier --llm    # hybrid, needs GEMINI_API_KEY in .env

# Offline test harness for EduMentor's intent router (app/utils/chatbot_service.py -> ask_chatbot).

# classify_intent() below is an exact copy of the if-chain in ask_chatbot(), but it returns
# a label instead of calling Gemini, so you can measure routing without spending API calls.
# Recommended: move this function into chatbot_service.py and have ask_chatbot() call it,
# so the test always exercises the real code.

# Run:  pip install scikit-learn --break-system-packages   (or just: pip install scikit-learn)
#       python test_intent_classifier.py
# """
# from collections import Counter

# try:
#     from sklearn.metrics import classification_report, confusion_matrix
#     HAVE_SK = True
# except ImportError:
#     HAVE_SK = False


# import sys
# import time

# from app.utils.chatbot_service import classify_intent, route_intent, classify_intent_llm

# USE_LLM = "--llm" in sys.argv
# if USE_LLM:
#     from dotenv import load_dotenv
#     load_dotenv()
#     import os
#     if not os.getenv("GEMINI_API_KEY"):
#         sys.exit("GEMINI_API_KEY not found. Add it to .env in the project root, then re-run with --llm.")


# # (message, expected_label, group)
# # group: A = clear keyword match, B = natural paraphrase (no exact keyword),
# #        C = two intents' keywords in one message (tests priority order),
# #        D = substring trap / edge case
# TESTS = [
#     # ---------- HINT ----------
#     ("Give me a hint for Two Sum", "HINT", "A"),
#     ("I'm stuck on Longest Substring Without Repeating Characters", "HINT", "A"),
#     ("Can you help solve Trapping Rain Water?", "HINT", "A"),
#     ("Nudge me in the right direction for Coin Change, don't give the answer", "HINT", "B"),
#     ("I can't figure out how to start Merge Intervals", "HINT", "B"),
#     ("What's the first step for Number of Islands?", "HINT", "B"),

#     # ---------- NEXT_HINT (follow-up after a hint) ----------
#     ("next hint", "NEXT_HINT", "A"),
#     ("another hint", "NEXT_HINT", "A"),
#     ("more hint", "NEXT_HINT", "A"),
#     ("Next hint please", "NEXT_HINT", "D"),
#     ("give me one more clue", "NEXT_HINT", "B"),

#     # ---------- CODE_REVIEW ----------
#     ("Review code: def two_sum(a,t): return [i for i in a]", "CODE_REVIEW", "A"),
#     ("Rate code quality of my binary search", "CODE_REVIEW", "A"),
#     ("Can you review my code for reversing a linked list?", "CODE_REVIEW", "B"),
#     ("Is this solution clean? def rev(s): return s[::-1]", "CODE_REVIEW", "B"),
#     ("Give feedback on my DFS implementation", "CODE_REVIEW", "B"),

#     # ---------- DEBUG ----------
#     ("I'm getting an IndexError in my sliding window code", "DEBUG", "A"),
#     ("Wrong answer on test case 23 of Valid Parentheses", "DEBUG", "A"),
#     ("There's a bug in my quicksort", "DEBUG", "A"),
#     ("My code fails for an empty array input", "DEBUG", "B"),
#     ("Why does my recursion never stop?", "DEBUG", "B"),
#     ("TLE on the last test case of LIS", "DEBUG", "B"),

#     # ---------- COMPLEXITY ----------
#     ("What is the time complexity of merge sort?", "COMPLEXITY", "A"),
#     ("How do I optimize this O(n^2) two-sum?", "COMPLEXITY", "A"),
#     ("Space complexity of BFS on a grid?", "COMPLEXITY", "A"),
#     ("Is this O(n log n) or O(n)?", "COMPLEXITY", "B"),
#     ("Can this run faster than nested loops?", "COMPLEXITY", "B"),
#     ("How much memory does this recursion use?", "COMPLEXITY", "B"),

#     # ---------- STUDY_PLAN ----------
#     ("Make me a study plan for the next week", "STUDY_PLAN", "A"),
#     ("Give me a DSA roadmap", "STUDY_PLAN", "A"),
#     ("Am I placement ready?", "STUDY_PLAN", "A"),
#     ("Plan my next 7 days of practice", "STUDY_PLAN", "B"),
#     ("How should I prepare for Amazon interviews in a month?", "STUDY_PLAN", "B"),

#     # ---------- WEAK_TOPICS ----------
#     ("What are my weak topics?", "WEAK_TOPICS", "A"),
#     ("Show my weak areas", "WEAK_TOPICS", "A"),
#     ("Which topics am I bad at?", "WEAK_TOPICS", "B"),
#     ("Where am I struggling the most?", "WEAK_TOPICS", "B"),

#     # ---------- NEXT_TOPIC ----------
#     ("What should I study next?", "NEXT_TOPIC", "A"),
#     ("what should i study today", "NEXT_TOPIC", "A"),
#     ("Which topic should I pick up next?", "NEXT_TOPIC", "B"),
#     ("What do I learn after arrays?", "NEXT_TOPIC", "B"),

#     # ---------- CONCEPT ----------
#     ("What is a segment tree?", "CONCEPT", "A"),
#     ("Explain dynamic programming", "CONCEPT", "A"),
#     ("Explain Kadane's algorithm with an example", "CONCEPT", "A"),
#     ("How does a heap work?", "CONCEPT", "B"),
#     ("Teach me backtracking", "CONCEPT", "B"),
#     ("Difference between BFS and DFS?", "CONCEPT", "B"),

#     # ---------- GENERAL (fallback) ----------
#     ("Hi", "GENERAL", "A"),
#     ("Thanks, that helped!", "GENERAL", "A"),
#     ("Tell me a joke", "GENERAL", "A"),

#     # ---------- C: priority-order conflicts ----------
#     ("I'm stuck because of a bug in my code", "DEBUG", "C"),
#     ("Explain why I get a runtime error here", "DEBUG", "C"),
#     ("What is the complexity of my code and can you review code style?", "CODE_REVIEW", "C"),
#     ("Give me a hint to optimize this from O(n^2)", "HINT", "C"),
#     ("Explain the time complexity of heapify", "COMPLEXITY", "C"),
#     ("Make a study plan focused on my weak topics", "STUDY_PLAN", "C"),

#     # ---------- D: substring traps / edge cases ----------
#     ("How do I debug faster in general?", "GENERAL", "D"),
#     ("Can I tweak the window size in sliding window?", "CONCEPT", "D"),
#     ("I think my approach is right, is it?", "GENERAL", "D"),
#     ("   EXPLAIN   TRIES   ", "CONCEPT", "D"),
#     ("", "GENERAL", "D"),
#     ("whats a trie", "CONCEPT", "D"),
# ]


# def main():
#     y_true, y_pred, fails = [], [], []
#     llm_calls, llm_time = 0, 0.0

#     def counting_llm(m):
#         nonlocal llm_calls, llm_time
#         t0 = time.perf_counter()
#         label = classify_intent_llm(m)
#         llm_time += time.perf_counter() - t0
#         llm_calls += 1
#         return label

#     mode = "HYBRID (keywords + Gemini Flash fallback)" if USE_LLM else "KEYWORDS ONLY"
#     print(f"Mode: {mode}\n")
#     for msg, expected, group in TESTS:
#         if USE_LLM:
#             pred = route_intent(msg, has_last_problem=True, llm=counting_llm)
#         else:
#             pred = classify_intent(msg, has_last_problem=True)
#         y_true.append(expected)
#         y_pred.append(pred)
#         if pred != expected:
#             fails.append((group, msg, expected, pred))

#     n = len(TESTS)
#     acc = sum(t == p for t, p in zip(y_true, y_pred)) / n
#     print(f"Overall accuracy: {acc:.1%}  ({n - len(fails)}/{n})")
#     if USE_LLM:
#         avg = (llm_time / llm_calls * 1000) if llm_calls else 0
#         print(f"LLM calls: {llm_calls}/{n} messages   avg LLM latency: {avg:.0f} ms")
#     print()

#     by_group = Counter(g for _, _, g in TESTS)
#     fail_group = Counter(f[0] for f in fails)
#     names = {"A": "Clear keyword", "B": "Paraphrase", "C": "Conflicting intents", "D": "Edge cases"}
#     for g in "ABCD":
#         ok = by_group[g] - fail_group[g]
#         print(f"  {names[g]:<20} {ok}/{by_group[g]}  ({ok / by_group[g]:.0%})")
#     print()

#     if HAVE_SK:
#         labels = sorted(set(y_true) | set(y_pred))
#         print(classification_report(y_true, y_pred, labels=labels, zero_division=0))
#         print("Confusion matrix (rows = expected, cols = predicted):")
#         print("            " + " ".join(l[:6].rjust(6) for l in labels))
#         for l, row in zip(labels, confusion_matrix(y_true, y_pred, labels=labels)):
#             print(l[:11].ljust(12) + " ".join(str(v).rjust(6) for v in row))
#         print()

#     print("Misrouted messages:")
#     for g, msg, exp, pred in fails:
#         print(f"  [{g}] {msg!r:<65} expected={exp:<12} got={pred}")


# if __name__ == "__main__":
#     main()

"""
Intent-router evaluation for EduMentor (app/utils/chatbot_service.py -> classify_intent).
Run from the project root:
    python -m tests.eval_intent_classifier          # keywords only (free)
    python -m tests.eval_intent_classifier --ml     # keywords + local ML model (free)
    python -m tests.eval_intent_classifier --llm    # full 3-tier, needs GEMINI_API_KEY in .env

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


def main():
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
    fail_group = Counter(f[0] for f in fails)
    names = {"A": "Clear keyword", "B": "Paraphrase", "C": "Conflicting intents", "D": "Edge cases"}
    for g in "ABCD":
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