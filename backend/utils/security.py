import bcrypt

# hash the password to store into the database only using bcrypt
def hash_password(password: str) -> str:
    pwd_bytes = password.encode("utf-8")
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(pwd_bytes, salt).decode("utf-8")

# verify if the plain password matches the hashed_password from database
def verify_password(plain_password: str) -> bool:
    return bcrypt.checkpw(plain_password.encode("utf-8"), hash_password(plain_password).encode("utf-8"))