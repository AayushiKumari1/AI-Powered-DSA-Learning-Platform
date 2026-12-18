# 

import json
import re

from app.utils.gemini_client import get_gemini_client
from app.utils.analytics_service import get_user_context

client = get_gemini_client()

FAST_MODEL = "gemini-3-flash-preview"

PRO_MODEL = "gemini-2.5-pro"

chat_memory = {}


def run_gemini(prompt, use_pro=False):
    model = PRO_MODEL if use_pro else FAST_MODEL

    try:
        res = client.models.generate_content(
            model=model,
            contents=prompt
        )
        return (res.text or "").strip()

    except Exception:
        return "Mentor bot is temporarily unavailable."


SYSTEM_RULES = """
You are an expert DSA coding mentor like LeetCode premium mentor.

Rules:
- Help user learn, not just give answer
- Give short answers
- Max 3 lines normally
- Be direct and useful
- No unnecessary explanation
- If coding doubt: explain steps shortly
- If hint asked: give only next step
- If debug asked: tell exact issue + fix
- If complexity asked: give direct answer
- If asked deeper, then explain more
- Detect problem pattern automatically
- Prefer hints before full solution
- Explain brute force then optimal
- Explain time complexity
- Explain space complexity
- If code given, review logically
- If bug given, debug step-by-step
- Use short clean responses
- No unnecessary text
"""


def get_memory(user_id):
    return chat_memory.get(user_id, {
        "last_problem": "",
        "last_topic": "",
        "hint_level": 0
    })


def save_memory(user_id, data):
    chat_memory[user_id] = data

def hint_engine(user_id, msg):
    mem = get_memory(user_id)
    mem["hint_level"] += 1

    level = mem["hint_level"]

    prompt = f"""
{SYSTEM_RULES}

User asked help for:
{msg}

Hint level = {level}

If level 1:
- identify pattern only

If level 2:
- explain approach

If level 3:
- give pseudocode

If level 4:
- give optimized code

Respond based on level.
"""

    save_memory(user_id, mem)
    return run_gemini(prompt)

def code_review(msg):
    prompt = f"""
{SYSTEM_RULES}

Review this code:

{msg}

Return:
1. Logic issues
2. Code quality
3. Better approach
4. Complexity
5. Score out of 10
"""

    return run_gemini(prompt, use_pro=True)

def debugger(msg):
    prompt = f"""
{SYSTEM_RULES}

Debug this code/problem:

{msg}

Return:
1. Root issue
2. Why happening
3. Fix steps
4. Corrected logic
"""

    return run_gemini(prompt, use_pro=True)

def complexity_analyzer(msg):
    prompt = f"""
{SYSTEM_RULES}

Analyze this code/problem:

{msg}

Return:
1. Time complexity
2. Space complexity
3. Better possible complexity
4. Optimization tips
"""

    return run_gemini(prompt)

def personalized_plan(context):
    prompt = f"""
{SYSTEM_RULES}

User stats:
{context}

Create personalized next learning roadmap:
- weak topics
- next topic
- 7 day plan
- interview readiness
"""

    return run_gemini(prompt, use_pro=True)

def concept_teacher(msg):
    prompt = f"""
{SYSTEM_RULES}

Teach clearly:

{msg}

Use intuition + example + where used in interviews.
"""

    return run_gemini(prompt)

# ---------------------------------------------------------------------------
# Intent routing: keyword fast path + Gemini Flash fallback for paraphrases
# ---------------------------------------------------------------------------

INTENTS = [
    "HINT", "CODE_REVIEW", "DEBUG", "COMPLEXITY",
    "STUDY_PLAN", "WEAK_TOPICS", "NEXT_TOPIC", "CONCEPT", "GENERAL",
]


def _has(text, *phrases):
    """Whole-word / whole-phrase match, so 'tweak' doesn't match 'weak'
    and 'debug' doesn't match 'bug'."""
    return any(re.search(r"\b" + re.escape(p) + r"\b", text) for p in phrases)


def classify_intent(msg, has_last_problem=False):
    """Keyword router: fast, free, deterministic. Returns GENERAL when unsure."""
    text = " ".join(msg.lower().split())   # lowercase + collapse whitespace

    if re.fullmatch(r"(next|more|another) hints?( please)?", text):
        return "NEXT_HINT" if has_last_problem else "NEXT_HINT_NO_CONTEXT"
    if re.search(r"error\b", text) or _has(text, "wrong answer", "bug", "tle", "time limit exceeded"):
        # 'error\b' also catches IndexError, TypeError, KeyError...
        return "DEBUG"
    if _has(text, "hint", "stuck", "help solve"):
        return "HINT"
    if _has(text, "review code", "review my code", "rate code", "rate my code"):
        return "CODE_REVIEW"
    if _has(text, "complexity", "optimize", "big o"):
        return "COMPLEXITY"
    if _has(text, "study plan", "roadmap", "placement ready"):
        return "STUDY_PLAN"
    if _has(text, "weak"):
        return "WEAK_TOPICS"
    if _has(text, "what should i study"):
        return "NEXT_TOPIC"
    if _has(text, "what is", "explain"):
        return "CONCEPT"
    return "GENERAL"


INTENT_PROMPT = """You are the intent router for a DSA (data structures & algorithms) tutoring app.
Classify the student's message into exactly ONE label.

Labels:
- HINT: wants a nudge or next step on a problem, without the full solution
- NEXT_HINT: asks for one more hint / clue on the problem they already asked about
- CODE_REVIEW: wants feedback on code quality, style, or whether a solution is good
- DEBUG: code is failing, crashing, giving wrong output, TLE, infinite loop, edge case failing
- COMPLEXITY: asks about time/space complexity, Big-O, speed, memory, or making code faster
- STUDY_PLAN: wants a schedule, roadmap, or preparation plan over days/weeks
- WEAK_TOPICS: asks which topics they are weak at or struggling with
- NEXT_TOPIC: asks which single topic to learn next
- CONCEPT: wants a data structure, algorithm, or idea taught or compared
- GENERAL: greetings, thanks, small talk, or anything not about the above

Rules:
- If code is failing, choose DEBUG even if the student also says they are stuck.
- If the student wants code made faster, choose COMPLEXITY.
- Choose GENERAL only when no other label fits.

Examples:
"point me in the right direction on Jump Game, no spoilers" -> HINT
"one more nudge please" -> NEXT_HINT
"is my sliding window code well written?" -> CODE_REVIEW
"my DFS returns None for the second test" -> DEBUG
"will this pass for n = 10^5?" -> COMPLEXITY
"plan my prep for the next two weeks" -> STUDY_PLAN
"what am I worst at?" -> WEAK_TOPICS
"after linked lists, what comes next for me?" -> NEXT_TOPIC
"how do tries store words?" -> CONCEPT
"good morning!" -> GENERAL

Student message:
<<<{msg}>>>

Respond with JSON only: {{"intent": "<LABEL>"}}"""

# Messages so short and social that an LLM call would be wasted
_SMALL_TALK_WORDS = {
    "hi", "hello", "hey", "thanks", "thank", "you", "thx", "ok", "okay", "bye",
    "great", "cool", "nice", "got", "it", "that", "helped", "a", "lot", "so",
    "much", "there", "good", "morning", "night", "bro", "sir", "ma'am",
}


def _is_small_talk(text):
    """True only if EVERY word is small talk ('thanks, that helped'),
    so 'ok whats the next clue' still gets classified."""
    words = re.findall(r"[a-z']+", text)
    return bool(words) and all(w in _SMALL_TALK_WORDS for w in words)


def classify_intent_llm(msg):
    """Gemini Flash classifier. Never raises: returns GENERAL on any failure."""
    try:
        from google.genai import types
        res = client.models.generate_content(
            model=FAST_MODEL,
            contents=INTENT_PROMPT.format(msg=msg[:2000]),
            config=types.GenerateContentConfig(
                temperature=0,
                response_mime_type="application/json",
            ),
        )
        label = json.loads(res.text or "{}").get("intent", "").strip().upper()
        return label if label in INTENTS + ["NEXT_HINT"] else "GENERAL"
    except Exception:
        return "GENERAL"


ML_CONFIDENCE = 0.45   # below this, the local model is unsure and we ask Gemini


def route_intent(msg, has_last_problem=False, llm=classify_intent_llm):
    """3-tier router used by the app:
    1. keywords      - instant, free, very precise
    2. local ML model - ~1 ms, free, handles paraphrases
    3. Gemini Flash  - only when the ML model is unsure
    """
    from app.utils.intent_model import predict_intent

    intent = classify_intent(msg, has_last_problem)
    if intent != "GENERAL":
        return intent

    text = msg.lower().strip(" !.?")
    if not text or _is_small_talk(text):
        return "GENERAL"

    intent, confidence = predict_intent(msg)
    if confidence < ML_CONFIDENCE:
        llm_intent = llm(msg)
        if llm_intent != "GENERAL":
            intent = llm_intent

    if intent == "NEXT_HINT":
        return "NEXT_HINT" if has_last_problem else "NEXT_HINT_NO_CONTEXT"
    return intent


def ask_chatbot(user_id, msg):
    context = get_user_context(user_id)
    mem = get_memory(user_id)
    intent = route_intent(msg, has_last_problem=bool(mem.get("last_problem")))

    if intent == "HINT":
        mem["last_problem"] = msg
        mem["hint_level"] = 0          # new problem -> start hints from level 1
        save_memory(user_id, mem)
        return hint_engine(user_id, msg)
    if intent == "NEXT_HINT":
        return hint_engine(user_id, mem["last_problem"])
    if intent == "NEXT_HINT_NO_CONTEXT":
        return "Ask problem first."
    if intent == "CODE_REVIEW":
        return code_review(msg)
    if intent == "DEBUG":
        return debugger(msg)
    if intent == "COMPLEXITY":
        return complexity_analyzer(msg)
    if intent == "STUDY_PLAN":
        return personalized_plan(context)
    if intent == "WEAK_TOPICS":
        return f"Your weak topics are: {context.get('weak_topics', [])}"
    if intent == "NEXT_TOPIC":
        return f"Next best topic: {context.get('next_topic', 'Arrays')}"
    if intent == "CONCEPT":
        return concept_teacher(msg)

    prompt = f"""
{SYSTEM_RULES}

User profile:
{context}

User asked:
{msg}

Give best mentoring response.
"""
    return run_gemini(prompt)