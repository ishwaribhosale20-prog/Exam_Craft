from database.client import supabase
from supabase import Client

def save_paper(user_email, request, paper):

    data = {
        "user_email": user_email,
        "subject": request.subject,
        "chapter": request.chapter,
        "grade": request.grade,
        "marks": paper.total_marks,
        "questions": len(paper.questions),
    }



    result = supabase.table("papers").insert(data).execute()

    print(result)

    return result