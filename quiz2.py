#!/usr/bin/env python3
# quiz app using api
import urllib.request
import urllib.parse
import json
import html
import random
import csv
import datetime
import os

# custom exceptions
class APIError(Exception):
    pass

# data classes
class Question:
    def __init__(self, text, choices, correct_answer):
        self.text=text
        self.choices=choices[:]
        self.correct_answer=correct_answer

    def is_correct(self, selected_choice_index):
        # check if answer is correct
        try:
            return self.choices[selected_choice_index].strip().lower()==self.correct_answer.strip().lower()
        except (IndexError, TypeError):
            return False

class Quiz:
    API_ENDPOINT = "https://opentdb.com/api.php"

    def __init__(self, amount=10, category=None, difficulty=None):
        self.amount=max(1, int(amount))
        self.category=category
        self.difficulty=difficulty
        self.questions=[]

    def fetch_questions(self, timeout=8):
        params={"amount": str(self.amount)}
        if self.category is not None:
            params["category"]=str(self.category)
        if self.difficulty is not None:
            params["difficulty"]=self.difficulty

        url=f"{self.API_ENDPOINT}?{urllib.parse.urlencode(params)}"
        try:
            with urllib.request.urlopen(url, timeout=timeout) as r:
                raw=r.read().decode("utf-8")
                data=json.loads(raw)
        except Exception as e:
            raise APIError(f"failed to call api: {e}")

        code=data.get("response_code", 1)
        if code!=0:
            raise APIError(f"api returned response_code={code}")

        qlist=[]
        for item in data.get("results", []):
            q_text=html.unescape(item.get("question", ""))
            correct=html.unescape(item.get("correct_answer", ""))
            incorrects=[html.unescape(i) for i in item.get("incorrect_answers", [])]

            choices=incorrects + [correct]
            random.shuffle(choices)
            qlist.append(Question(text=q_text, choices=choices, correct_answer=correct))

        if not qlist:
            raise APIError("api returned no questions")
        self.questions=qlist

    def run(self, user_name="Player"):
        if not self.questions:
            raise ValueError("no questions loaded")

        print("\n--- quiz start ---")
        print(f"player: {user_name}")
        print(f"total questions: {len(self.questions)}\n")

        score=0
        details=[]

        # start loop
        for i, q in enumerate(self.questions, start=1):
            print(f"Q{i}. {q.text}")
            
            for idx, choice in enumerate(q.choices, start=1):
                print(f"   {idx}. {choice}")
            
            while True:
                try:
                    ans=input("your answer (enter option number): ").strip()
                    if ans=="":
                        print("please type a number")
                        continue
                    selected=int(ans)-1
                    if selected<0 or selected>=len(q.choices):
                        print(f"choose number between 1 and {len(q.choices)}")
                        continue
                    break
                except ValueError:
                    print("invalid input")

            correct_flag=q.is_correct(selected)
            if correct_flag:
                print("correct!\n")
                score+=1
            else:
                print(f"incorrect. correct answer: {q.correct_answer}\n")

            details.append({
                "question": q.text,
                "chosen": q.choices[selected],
                "correct": q.correct_answer,
                "is_correct": correct_flag
            })

        percentage=round((score/len(self.questions))*100, 2)
        print("--- quiz complete ---")
        print(f"player: {user_name}  score: {score}/{len(self.questions)}  ({percentage}%)\n")

        return {
            "username": user_name,
            "score": score,
            "total": len(self.questions),
            "percentage": percentage,
            "details": details,
            "category": self.category,
            "difficulty": self.difficulty,
            "timestamp": datetime.datetime.now().isoformat()
        }

# fallback questions
SAMPLE_QUESTIONS = [
    Question(
        text="What is the capital city of France?",
        choices=["Paris", "Berlin", "Madrid", "Rome"],
        correct_answer="Paris"
    ),
    Question(
        text="Which language is known as the language of the web?",
        choices=["Python", "JavaScript", "C++", "Java"],
        correct_answer="JavaScript"
    ),
    Question(
        text="Which planet is known as the Red Planet?",
        choices=["Earth", "Venus", "Mars", "Jupiter"],
        correct_answer="Mars"
    ),
]

def save_result_to_csv(result, filename="quiz_scores.csv"):
    download_folder = (r"E:\python lab\python project")
    if not os.path.exists(download_folder):
        os.makedirs(download_folder)

    file_path = os.path.join(download_folder, filename)
    
    header=["username", "score", "total", "percentage", "category", "difficulty", "timestamp"]
    file_exists=os.path.exists(file_path)
    
    with open(file_path,"a",newline="",encoding="utf-8") as f:
        writer=csv.writer(f)
        if not file_exists:
            writer.writerow(header)
        writer.writerow([
            result.get("username"),
            result.get("score"),
            result.get("total"),
            result.get("percentage"),
            result.get("category") if result.get("category") is not None else "",
            result.get("difficulty") if result.get("difficulty") is not None else "",
            result.get("timestamp")
        ])
    print(f"result saved to '{file_path}'")

def main():
    print("=== quiz app ===")
    name=input("enter your name: ").strip() or "Player"

    while True:
        try:
            amt_input=input("how many questions? (default 10): ").strip()
            amount=int(amt_input) if amt_input else 10
            if amount<=0:
                print("enter positive number")
                continue
            break
        except ValueError:
            print("please enter valid number")

    diff=input("difficulty (easy / medium / hard) or enter for any: ").strip().lower()
    if diff not in ("easy", "medium", "hard"):
        diff=None

    quiz=Quiz(amount=amount, difficulty=diff)

    try:
        print("\nfetching questions...")
        quiz.fetch_questions()
        print("questions fetched successfully\n")
    except APIError as e:
        print(f"warning: could not fetch: {e}")
        print("falling back to sample questions\n")
        quiz.questions=SAMPLE_QUESTIONS[:min(amount, len(SAMPLE_QUESTIONS))]

    result=quiz.run(user_name=name)

    save_result_to_csv(result)

    print("\nthanks for playing bye\n")

if __name__ == "__main__":
    main()