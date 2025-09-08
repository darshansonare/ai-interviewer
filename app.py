from fastapi import FastAPI, Form
from fastapi.middleware.cors import CORSMiddleware
import os
import google.generativeai as genai
from dotenv import load_dotenv
from prompt import INTRO_PROMPT, EVAL_PROMPT_TEMPLATE, SUMMARY_PROMPT_TEMPLATE

load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-1.5-flash")

app = FastAPI()

# Enable CORS for frontend to call backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # You can replace * with your frontend's origin
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Session State
session = {
    "stage": 0,
    "answers": [],
    "evaluations": [],
    "dynamic_questions": [],
    "summary": ""
}

def gemini_call(prompt):
    response = model.generate_content(prompt)
    return response.text.strip()

def extract_questions(intro):
    prompt = f"""
You are an AI Excel Interviewer.

A candidate introduced themselves as: "{intro}"

Based on their background and technologies mentioned, generate 3 personalized Excel interview questions that are relevant to their experience.

Return the questions in this exact format:
1. ...
2. ...
3. ...
"""
    response = gemini_call(prompt)
    questions = [line[3:].strip() for line in response.splitlines() if line.strip().startswith(tuple("123"))]
    return questions

@app.post("/interview")
def interview(user_input: str = Form(...)):
    global session

    if session["stage"] == 0:
        session["stage"] += 1
        return {"response": gemini_call(INTRO_PROMPT)}

    elif session["stage"] == 1:
        session["answers"].append(user_input)
        session["dynamic_questions"] = extract_questions(user_input)
        session["stage"] += 1
        return {"response": "Great! Let's begin.\n\n" + session["dynamic_questions"][0]}

    elif 2 <= session["stage"] <= len(session["dynamic_questions"]) + 1:
        q_index = session["stage"] - 2
        eval_prompt = EVAL_PROMPT_TEMPLATE.format(
            question=session["dynamic_questions"][q_index],
            answer=user_input
        )
        evaluation = gemini_call(eval_prompt)
        session["evaluations"].append(evaluation)
        session["answers"].append(user_input)

        if session["stage"] - 1 < len(session["dynamic_questions"]):
            session["stage"] += 1
            return {"response": session["dynamic_questions"][session["stage"] - 2]}

        else:
            session["summary"] = gemini_call(SUMMARY_PROMPT_TEMPLATE)
            session["stage"] += 1

            # Save Transcript
            os.makedirs("transcripts", exist_ok=True)
            with open("transcripts/sample_interview_1.txt", "w", encoding="utf-8") as f:
                f.write(f"Intro: {session['answers'][0]}\n\n")
                for i, q in enumerate(session["dynamic_questions"]):
                    f.write(f"Q{i+1}: {q}\n")
                    f.write(f"A{i+1}: {session['answers'][i+1]}\n")
                    f.write(f"Feedback: {session['evaluations'][i]}\n\n")
                f.write("Summary:\n" + session["summary"])

            return {"response": "Interview complete! Transcript saved."}

    else:
        return {"response": "Interview already complete!"}
@app.post("/reset")
def reset_session():
    global session
    session = {
        "stage": 0,
        "answers": [],
        "evaluations": [],
        "dynamic_questions": [],
        "summary": ""
    }
    return {"message": "Session reset."}
