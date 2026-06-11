import os

filepath = r'c:\Users\sagar\Downloads\mock-interview\backend\uploded.py'
with open(filepath, 'r', encoding='utf-8') as f:
    content = f.read()

# Replace the HRScreening class
old_hr_model = '''class HRScreening(BaseModel):
    ask_work_mode: bool = False
    ask_preferred_location: bool = False
    ask_current_location: bool = False
    ask_bond: bool = False'''

new_hr_model = '''class HRScreening(BaseModel):
    work_mode: str = ""
    location: str = ""
    ask_bond: bool = False'''

content = content.replace(old_hr_model, new_hr_model)

# Replace the _generate_hr_screening_questions function
import re

start_pattern = r"def _generate_hr_screening_questions\(.*?return questions"

new_function = '''def _generate_hr_screening_questions(hr_screening: dict, jd_text: str) -> List[Dict[str, str]]:
    """
    Generate HR screening questions based on admin preferences.
    Tries to extract relevant info from the JD first for contextual questions.
    Falls back to well-crafted static questions if AI is unavailable.
    """
    questions = []
    if not hr_screening:
        return questions

    work_mode = hr_screening.get("work_mode", "")
    location = hr_screening.get("location", "")
    ask_bond = hr_screening.get("ask_bond", False)

    if not any([work_mode, location, ask_bond]):
        return questions

    # Try AI-powered contextual question generation
    try:
        topics = []
        if work_mode:
            topics.append(f"confirmation of {work_mode} work mode preference")
        if location == "Preferred":
            topics.append("preferred work location and willingness to relocate")
        elif location == "Current":
            topics.append("current location and commute feasibility")
        if ask_bond:
            topics.append("current bond/service agreement status, notice period, and availability to join")

        topic_list = "\\n".join(f"- {t}" for t in topics)
        prompt = (
            f"You are an HR interviewer. Based on the following job description, "
            f"generate exactly {len(topics)} screening question(s) for these topics:\\n"
            f"{topic_list}\\n\\n"
            f"Job Description:\\n{jd_text[:3000]}\\n\\n"
            "Rules:\\n"
            "- Extract any relevant details from the JD (like location, work mode) and reference them.\\n"
            "- Each question should be conversational and professional.\\n"
            '- Return ONLY a valid JSON array of objects with keys: "question", "difficulty", "type", "category".\\n'
            '- difficulty should be "Easy" for all.\\n'
            '- type should be "HR Screening".\\n'
            '- category: "Work Mode", "Preferred Location", "Current Location", or "Bond/Notice Period".\\n'
        )

        raw = chat_completion(
            messages=[{"role": "user", "content": prompt}],
            model="google/gemini-2.0-flash-001"
        )
        ai_questions = extract_json(raw)
        if ai_questions and isinstance(ai_questions, list) and len(ai_questions) > 0:
            for q in ai_questions:
                if isinstance(q, dict) and q.get("question"):
                    questions.append({
                        "question": q["question"],
                        "difficulty": q.get("difficulty", "Easy"),
                        "type": "HR Screening",
                        "category": q.get("category", "HR Screening")
                    })
            print(f"AI generated {len(questions)} HR screening questions")
            return questions
    except Exception as e:
        print(f"AI HR screening question generation failed: {e}")

    # Fallback: Static contextual questions
    if work_mode:
        questions.append({
            "question": f"This role requires a {work_mode} work arrangement. Are you comfortable with this setup?",
            "difficulty": "Easy",
            "type": "HR Screening",
            "category": "Work Mode"
        })
    if location == "Preferred":
        questions.append({
            "question": "What is your preferred work location? If the role is based in a different city, would you be open to relocating?",
            "difficulty": "Easy",
            "type": "HR Screening",
            "category": "Preferred Location"
        })
    elif location == "Current":
        questions.append({
            "question": "Where are you currently located? How would you manage the commute or transition to our office?",
            "difficulty": "Easy",
            "type": "HR Screening",
            "category": "Current Location"
        })
    if ask_bond:
        questions.append({
            "question": "Are you currently under any service agreement or bond with your current employer? What is your notice period, and how soon would you be available to join if selected?",
            "difficulty": "Easy",
            "type": "HR Screening",
            "category": "Bond/Notice Period"
        })

    print(f"Added {len(questions)} static HR screening questions")
    return questions'''

content = re.sub(start_pattern, new_function, content, flags=re.DOTALL)

with open(filepath, 'w', encoding='utf-8') as f:
    f.write(content)

print("Updated uploded.py successfully.")
