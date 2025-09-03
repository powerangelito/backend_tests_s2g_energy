from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
password_to_hash = "password"
hashed_password = pwd_context.hash(password_to_hash)

print(hashed_password)