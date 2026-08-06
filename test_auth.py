from auth.auth import sign_up

email = input("Email: ")
password = input("Password: ")

response = sign_up(email, password)

print(response)