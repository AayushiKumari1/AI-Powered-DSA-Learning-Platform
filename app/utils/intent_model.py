"""
Local ML intent classifier for EduMentor (TF-IDF + Logistic Regression).

Why: the keyword router only understands exact trigger words, so paraphrases
("Teach me backtracking") fell through to GENERAL. This model learns from
example phrasings and generalises to new wordings. It runs locally, is free,
takes about 1 ms per message, and trains in under a second at startup, so
there is no .pkl file and no scikit-learn version mismatch.

IMPORTANT: never copy messages from tests/eval_intent_classifier.py into
TRAINING_DATA. The eval set must stay unseen, or the accuracy number is fake.
"""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import FeatureUnion, Pipeline

TRAINING_DATA = {
    "HINT": [
        "give me a small clue for container with most water",
        "point me in the right direction on jump game",
        "I don't know how to begin this problem",
        "how should I approach valid anagram",
        "no spoilers please, just a push on house robber",
        "what pattern does this problem use",
        "help me get started on rotting oranges",
        "I have no idea where to begin with word break",
        "can you nudge me toward the idea for 3sum",
        "which technique fits this question",
        "I've been staring at this for an hour, how do I start",
        "don't give me the code, just the idea for climbing stairs",
        "what's the trick for product of array except self",
        "how do I even think about this graph problem",
        "guide me without revealing the solution",
        "I'm lost on how to start the knapsack question",
        "help me crack longest palindromic substring",
        "what approach should I try for course schedule",
        "give me a starting point for this dp problem",
        "I can't think of any approach for kth largest element",
    ],
    "NEXT_HINT": [
        "one more nudge please",
        "give me the next clue",
        "another clue",
        "still not getting it, go further",
        "a bit more help",
        "next step please",
        "can you give me a little more",
        "I need one more push",
        "what comes after that",
        "go one level deeper",
        "more help on the same problem",
        "next clue please",
        "a little more detail on the hint",
        "continue the hint",
        "ok and then what",
        "still stuck, another one",
    ],
    "CODE_REVIEW": [
        "is my sliding window code well written",
        "check the quality of my solution",
        "how clean is this implementation",
        "can you look over my code and suggest improvements",
        "is this good interview style code",
        "critique my solution",
        "rate my approach out of 10",
        "would an interviewer accept this code",
        "any style issues in this function",
        "please review this: def solve(nums): return sorted(nums)",
        "is my variable naming okay",
        "suggest improvements for my recursion code",
        "could this code be more readable",
        "what do you think of my solution for two pointers",
        "give me feedback on this code",
        "is this the best way to write this",
        "look at my code and tell me what's wrong with the style",
        "how would you improve my implementation",
    ],
    "DEBUG": [
        "my dfs returns None for the second test",
        "my code crashes on large input",
        "getting an exception when the list is empty",
        "my output is off by one",
        "it works locally but fails on submit",
        "infinite loop in my while condition",
        "my recursion goes too deep and crashes",
        "segmentation fault in my c++ code",
        "the answer is wrong for negative numbers",
        "it prints the wrong result",
        "my solution is failing hidden test cases",
        "why is my output different from expected",
        "stack overflow in my recursive function",
        "my loop never terminates",
        "this passes sample but fails on submission",
        "time limit exceeded on large cases",
        "returns -1 when it should return 0",
        "my binary search misses the last element",
        "null pointer when I access node.next",
        "my program hangs on this input",
    ],
    "COMPLEXITY": [
        "will this pass for n equal to 10^5",
        "what's the big o of this function",
        "how fast is this algorithm",
        "is this linear or quadratic",
        "how much extra space does this take",
        "can I make this more efficient",
        "is there a faster way to do this",
        "what is the runtime of binary search",
        "how does this scale with input size",
        "reduce the time of my solution",
        "is this solution efficient enough",
        "memory usage of my dp table",
        "is O(n^2) good enough here",
        "can this be done in constant space",
        "how many operations does this loop do",
        "speed up my brute force approach",
        "this is too slow, how do I make it quicker",
        "what is the space used by the recursion stack",
    ],
    "STUDY_PLAN": [
        "plan my prep for the next two weeks",
        "make a schedule for my interview preparation",
        "how should I prepare for placements in 30 days",
        "create a weekly practice plan for me",
        "what should my daily dsa routine be",
        "give me a 3 month preparation timeline",
        "I have an interview in 10 days, plan it for me",
        "build a practice schedule for google",
        "how do I structure my preparation",
        "make me a timetable for dsa",
        "am I ready for interviews",
        "what should I do every day this week",
        "prepare a 14 day plan",
        "how many problems per day should I do this month",
        "map out my learning path",
        "set goals for my next month of practice",
    ],
    "WEAK_TOPICS": [
        "what am I worst at",
        "which areas do I need to improve",
        "show topics where my score is low",
        "where do I make the most mistakes",
        "which topics should I revise",
        "what are my weakest areas",
        "tell me my problem areas",
        "which subjects am I failing in",
        "what am I not good at",
        "which concepts do I keep getting wrong",
        "where is my accuracy lowest",
        "list the topics I'm poor at",
        "what needs the most work",
        "which topics hurt my progress",
    ],
    "NEXT_TOPIC": [
        "after linked lists what comes next for me",
        "what topic should I start now",
        "which chapter is next",
        "recommend my next topic",
        "what to learn after recursion",
        "I finished trees, what now",
        "what's next in my learning",
        "suggest the next concept to study",
        "which topic comes after stacks",
        "what should I move on to",
        "done with sorting, what next",
        "pick the next topic for me",
        "what do I learn next",
        "next topic please",
    ],
    "CONCEPT": [
        "how do tries store words",
        "teach me union find",
        "what does memoization mean",
        "describe how quicksort works",
        "difference between stack and queue",
        "how is a hash map implemented",
        "tell me about topological sort",
        "intuition behind two pointers",
        "when should I use a heap",
        "compare arrays and linked lists",
        "how does dijkstra's algorithm work",
        "what are segment trees used for",
        "help me understand recursion",
        "break down the sliding window technique",
        "how does binary search work",
        "what's a monotonic stack",
        "why do we use dynamic programming",
        "give me an overview of graphs",
        "what is the idea behind greedy algorithms",
        "teach me bit manipulation basics",
    ],
    "GENERAL": [
        "good morning",
        "hello there",
        "thank you so much",
        "you are helpful",
        "who made you",
        "what can you do",
        "how are you",
        "nice",
        "bye for now",
        "tell me something fun",
        "I'm tired today",
        "what's the weather like",
        "lol",
        "can we chat",
        "how do I use this website",
        "where is my profile page",
        "I like coding",
        "motivate me",
    ],
}


def _build_model():
    texts, labels = [], []
    for label, examples in TRAINING_DATA.items():
        texts += examples
        labels += [label] * len(examples)

    features = FeatureUnion([
        # whole words and word pairs: "teach me", "big o", "next clue"
        ("words", TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)),
        # character chunks: handles typos and word forms ("recursion"/"recursive")
        ("chars", TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), sublinear_tf=True)),
    ])
    model = Pipeline([
        ("features", features),
        ("clf", LogisticRegression(C=10, max_iter=2000)),
    ])
    model.fit(texts, labels)
    return model


_MODEL = _build_model()


def predict_intent(msg):
    """Returns (label, confidence between 0 and 1)."""
    probs = _MODEL.predict_proba([msg.lower()])[0]
    best = probs.argmax()
    return str(_MODEL.classes_[best]), float(probs[best])