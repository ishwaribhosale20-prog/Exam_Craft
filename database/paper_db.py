from supabase import create_client
from config import settings

# Create Supabase client
supabase = create_client(
    settings.supabase_url,
    settings.supabase_key,
)


def save_paper(user_email, request, paper):
    """
    Save a generated question paper to the Supabase 'papers' table.
    """

    data = {
        "user_email": user_email,
        "subject": request.subject,
        "chapter": request.chapter,
        "grade": request.grade,
        "marks": paper.total_marks,
        "questions": len(paper.questions),
    }

    return supabase.table("papers").insert(data).execute()