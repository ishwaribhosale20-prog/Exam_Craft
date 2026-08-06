from config import supabase


def save_paper(
    user_email,
    subject,
    chapter,
    difficulty,
    total_marks,
    question_count,
):
    data = {
        "user_email": user_email,
        "subject": subject,
        "chapter": chapter,
        "difficulty": difficulty,
        "total_marks": total_marks,
        "question_count": question_count,
    }

    return supabase.table("generated_papers").insert(data).execute()