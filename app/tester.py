import pandas as pd
from .agent import route_question, handle_task


def run_test(csv_path="AI_Intern_test_questions.csv"):
    df = pd.read_csv(csv_path)

    results = []
    correct = 0

    for i, row in df.iterrows():

        q = row.get("question", None)
        expected = row.get("expected_answer", "")

        # ---- FIX 1: Skip empty / NaN questions ----
        if not isinstance(q, str) or q.strip() == "":
            print(f"[SKIP] Empty or invalid question at row {i}")
            continue
        # -------------------------------------------

        expected = str(expected).strip()

        # ---- ROUTING + RESPONSE ----
        task, params = route_question(q)
        answer = str(handle_task(task, params)).strip()

        # ---- FIX 2: Ensure safe compare even if answer is None ----
        if answer is None:
            answer = ""
        # ------------------------------------------------------------

        # approximate match on first 50 non-space chars
        is_match = expected.replace(" ", "")[:50] in answer.replace(" ", "")

        results.append({
            "question": q,
            "expected": expected[:2000],
            "answer": answer[:2000],
            "correct": is_match
        })

        if is_match:
            correct += 1

    total = len(results)
    score = round((correct / total) * 100, 2) if total > 0 else 0

    return {
        "total": total,
        "correct": correct,
        "score": score,
        "details": results
    }
