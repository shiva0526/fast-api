from jose import JWTError, jwt
from datetime import timedelta,datetime, timezone
from . import schemas,database,models
from fastapi import HTTPException, status, Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from .config import settings


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

# sceret key to encode and decode JWT tokens
# algo = "HS256" is the algorithm used to sign the JWT token
# expiration time is set to 30 minutes

SECRET_KEY = settings.secret_key
ALGORITHM = settings.algorithm
ACCESS_TOKEN_EXPIRE_MINUTES = settings.access_token_expire_minutes

def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()

    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})

    # encode the data with the secret key and algorithm
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    # return the encoded JWT token
    return encoded_jwt

def verify_access_token(token: str, credentials_exception):
    try:
        # decode the token using the secret key and algorithm
        # the jwt.decode will verify the signature and will store the payload data in some variable is that correct 
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        # extract the user_id from the payload
        idd: str = payload.get("user_id")
        if idd is None:
            raise credentials_exception
        token_data = schemas.TokenData(id=idd)
    except JWTError:
        raise credentials_exception
    return token_data


''''
What Depends Does
Depends() in FastAPI is like saying:

“Before you run my function, please run another function first and give me its return value as my parameter.”
'''
    
def get_current_user(token:str = Depends(oauth2_scheme),db: Session = Depends(database.get_db)):
    credentials_exception: HTTPException = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    token = verify_access_token(token, credentials_exception)
    user = db.query(models.User).filter(models.User.id == token.id).first()
    # verify the access token and get the user data
    return user