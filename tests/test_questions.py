import pandas as pd
import requests

API = "http://localhost:8000/ask"
df = pd.read_csv("AI_Intern_test_questions.csv")

def test_all():
    for _, r in df.iterrows():
        res = requests.post(API, json={"question": r["question"]}).json()
        assert "answer" in res
