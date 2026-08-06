from database.client import supabase

print(supabase.table("papers").select("*").limit(1).execute())