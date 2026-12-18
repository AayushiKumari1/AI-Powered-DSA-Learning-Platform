import sys
from collections import Counter, defaultdict

# CHANGE to the real function that runs the full router (keywords -> ML model)
from app.utils.chatbot_service import classify_intent

path = sys.argv[1]
rows = []
for line in open(path, encoding="utf-8"):
    line = line.strip()
    if line and "|" in line:
        msg, label = line.rsplit("|", 1)
        rows.append((msg.strip(), label.strip().upper()))

print(f"Loaded {len(rows)} messages from {path}")

per = defaultdict(lambda: [0, 0])
wrong = []
for msg, expected in rows:
    got = classify_intent(msg)
    if isinstance(got, (tuple, list)):
        got = got[0]
    got = str(getattr(got, "name", got)).strip().upper()
    ok = got == expected
    per[expected][1] += 1
    per[expected][0] += ok
    if not ok:
        wrong.append((expected, got, msg))

correct = sum(v[0] for v in per.values())
print(f"\nAccuracy: {correct}/{len(rows)} = {100*correct/len(rows):.1f}%\n")
for mode, (c, t) in sorted(per.items()):
    print(f"  {mode:12s} {c}/{t}")
print("\nMisses:")
for e, g, m in wrong:
    print(f"  expected={e:12s} got={g:12s} | {m[:70]}")