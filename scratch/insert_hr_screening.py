"""Insert _generate_hr_screening_questions function into uploded.py"""

filepath = r"c:\Users\sagar\Downloads\mock-interview\backend\uploded.py"

with open(filepath, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Find the insertion point: after "    return questions" in _generate_offline_questions
# and before "def score_answer"
insert_at = None
for i in range(len(lines)):
    if lines[i].strip() == "return questions" and i + 1 < len(lines):
        # Check if the next non-empty line is "def score_answer"
        j = i + 1
        while j < len(lines) and lines[j].strip() == "":
            j += 1
        if j < len(lines) and lines[j].strip().startswith("def score_answer"):
            insert_at = i + 1  # Insert after "return questions"
            break

if insert_at is None:
    print("ERROR: Could not find insertion point!")
    exit(1)

print(f"Found insertion point at line {insert_at + 1}")

new_code = '''

def _generate_hr_screening_questions(hr_screening: dict, jd_text: str) -> List[Dict[str, str]]:
    """
    Generate HR screening questions based on admin preferences.
    Tries to extract relevant info from the JD first for contextual questions.
    Falls back to well-crafted static questions if AI is unavailable.
    """
    questions = []
    if not hr_screening:
        return questions

    ask_work_mode = hr_screening.get("ask_work_mode", False)
    ask_preferred_location = hr_screening.get("ask_preferred_location", False)
    ask_current_location = hr_screening.get("ask_current_location", False)
    ask_bond = hr_screening.get("ask_bond", False)

    if not any([ask_work_mode, ask_preferred_location, ask_current_location, ask_bond]):
        return questions

    # Try AI-powered contextual question generation
    try:
        topics = []
        if ask_work_mode:
            topics.append("work mode preference (on-site, remote, or hybrid)")
        if ask_preferred_location:
            topics.append("preferred work location and willingness to relocate")
        if ask_current_location:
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
    if ask_work_mode:
        questions.append({
            "question": "This role may require a specific work arrangement. What is your preferred work mode - on-site, remote, or hybrid? Are you flexible if the company requires a particular arrangement?",
            "difficulty": "Easy",
            "type": "HR Screening",
            "category": "Work Mode"
        })
    if ask_preferred_location:
        questions.append({
            "question": "What is your preferred work location? If the role is based in a different city, would you be open to relocating? Do you have any location constraints we should be aware of?",
            "difficulty": "Easy",
            "type": "HR Screening",
            "category": "Preferred Location"
        })
    if ask_current_location:
        questions.append({
            "question": "Where are you currently located? If the office is in a different city, how would you manage the commute or transition? Are you already based near the job location?",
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
    return questions

'''

# Split into lines and add newlines
new_lines = [line + '\n' for line in new_code.split('\n')]

# Insert
lines = lines[:insert_at] + new_lines + lines[insert_at:]

with open(filepath, 'w', encoding='utf-8', newline='') as f:
    f.writelines(lines)

print(f"Done! Inserted {len(new_lines)} lines. New total: {len(lines)}")
