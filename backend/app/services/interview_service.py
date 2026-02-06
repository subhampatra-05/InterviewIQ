from app.core.questions import QUESTIONS

def get_next_question(current_index: int):
    if current_index >= len(QUESTIONS):
        return None
    return QUESTIONS[current_index]
