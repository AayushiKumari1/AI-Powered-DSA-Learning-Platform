import csv
from collections import defaultdict

# CHANGE THIS to your real import (file path and function name)
from app.services.intent_service import detect_intent

# If the function needs the Flask app (database, config), uncomment these:
# from app import create_app
# app = create_app()
# ctx = app.app_context(); ctx.push()

# (question, expected_mode). Replace mode names with YOUR 8 modes.
TESTS = [
    ("Explain how a min-heap works.", "concept"),
    ("What is dynamic programming in simple words?", "concept"),
    ("How does a hash map handle collisions?", "concept"),
    ("Give me a hint for Two Sum, don't show the solution.", "hint"),
    ("I'm stuck on Valid Parentheses. Just nudge me in the right direction.", "hint"),
    ("What should I think about first for Longest Substring Without Repeating Characters? Hint only.", "hint"),
    ("Show me the complete solution for reversing a linked list.", "solution"),
    ("Write the full code for binary search in Python.", "solution"),
    ("Give me the full solution for the Climbing Stairs problem.", "solution"),
    ("My binary search loops forever: while low < high: mid = (low+high)//2. What's wrong?", "debug"),
    ("This gives an index out of range error: for i in range(len(arr)+1): print(arr[i])", "debug"),
    ("My DFS prints nodes twice. Can you find the bug?", "debug"),
    ("What is the time complexity of merge sort and why?", "complexity"),
    ("Is my nested loop solution O(n^2)? Can it be better?", "complexity"),
    ("What is the space complexity of recursive Fibonacci?", "complexity"),
    ("BFS vs DFS: when should I use which?", "compare"),
    ("Array vs linked list, which one is better for insertions?", "compare"),
    ("Compare recursion and iteration for tree traversal.", "compare"),
    ("Give me 5 practice problems on stacks.", "practice"),
    ("Quiz me on binary trees.", "practice"),
    ("Suggest some easy array problems to practice today.", "practice"),
    ("How should I prepare DSA in 30 days?", "roadmap"),
    ("Make me a weekly plan to learn graphs.", "roadmap"),
    ("What topics should I study first as a beginner?", "roadmap"),
]

def main():
    rows, per_mode = [], defaultdict(lambda: [0, 0])
    for q, expected in TESTS:
        actual = detect_intent(q)          # if it returns a dict/tuple, pick the mode out here
        actual = str(actual).strip().lower()
        ok = actual == expected.lower()
        rows.append((q, expected, actual, "YES" if ok else "NO"))
        per_mode[expected][1] += 1
        per_mode[expected][0] += ok

    correct = sum(1 for r in rows if r[3] == "YES")
    print(f"\nOverall: {correct}/{len(TESTS)} = {100*correct/len(TESTS):.0f}%\n")
    for mode, (c, t) in per_mode.items():
        print(f"  {mode:12s} {c}/{t}")
    print("\nMisroutes:")
    for q, e, a, ok in rows:
        if ok == "NO":
            print(f"  expected={e:10s} got={a:10s} | {q[:70]}")

    with open("intent_results.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Question", "Expected", "Actual", "Match"])
        w.writerows(rows)
    print("\nSaved intent_results.csv")

main()