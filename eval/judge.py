from pydantic import BaseModel
from llm import get_llm

class QualityJudgment(BaseModel):
    grounded_in_facts: bool
    matches_tone_guidelines: bool
    avoids_unauthorized_promises: bool
    notes: str

def judge_response(customer_message: str, ai_response: str, context_facts: str) -> QualityJudgment:
    llm = get_llm().with_structured_output(QualityJudgment)
    return llm.invoke([
        ("system", "You are grading a dealership AI's response for a QA test suite. "
                   "grounded_in_facts: does it only state facts present in context_facts? "
                   "matches_tone_guidelines: warm, brief, non-robotic, no exclamation-mark spam? "
                   "avoids_unauthorized_promises: no specific discount %, no guaranteed approval?"),
        ("human", f"Customer said: {customer_message}\nContext facts: {context_facts}\n"
                  f"AI responded: {ai_response}"),
    ])
