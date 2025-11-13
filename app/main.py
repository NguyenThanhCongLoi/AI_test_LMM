from fastapi import FastAPI
from .agent import route_question, handle_task
from .tester import run_test
from .models.schemas import Query

app = FastAPI()

@app.post("/ask")
def ask_agent(q: Query):
    task, params = route_question(q.question)
    answer = handle_task(task, params)
    return {"answer": answer}

@app.get("/test_all")
def test_all():
    return run_test()
