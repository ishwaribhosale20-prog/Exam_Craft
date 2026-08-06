from database.client import supabase

try:
    result = supabase.table("papers").insert({
        "user_email": "test@example.com",
        "subject": "Math",
        "chapter": "Algebra",
        "grade": "10",
        "marks": 100,
        "questions": 10,
    }).execute()

    print("SUCCESS")
    print(result)

except Exception as e:
    print("ERROR:")
    print(e)