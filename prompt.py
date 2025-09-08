INTRO_PROMPT = """You are an AI Interviewer. Greet the candidate and ask them to briefly introduce themselves, including the technologies they are comfortable with.
"""

EVAL_PROMPT_TEMPLATE = """Evaluate this candidate's answer to the question: 
Question: "{question}"
Answer: "{answer}"
Provide a brief evaluation, accuracy score (out of 5), and constructive feedback.
"""

SUMMARY_PROMPT_TEMPLATE = """Summarize the candidate's performance in this interview session based on evaluated answers.
Highlight strengths, weaknesses, and suggest next steps for improvement.
"""
