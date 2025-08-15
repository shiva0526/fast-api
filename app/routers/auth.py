from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session
from fastapi.security.oauth2 import OAuth2PasswordRequestForm
from .. import models, schemas, utils, oauth2
from ..database import get_db

router = APIRouter(
    tags=["Auth"]
)

@router.post("/login", response_model=schemas.Token)
def login(user_credentials: OAuth2PasswordRequestForm=Depends(), db: Session = Depends(get_db)):


    # user_credentials is an instance of OAuth2PasswordRequestForm which contains the email and password
    # it will return only the "username" and "password" fields
    # if you want to use email instead of username, you can change the field name in the OAuth2PasswordRequestForm
    # to "email" and use user_credentials.email instead of user_credentials.username

    # Query the database for the user with the provided email
    db_user = db.query(models.User).filter(
        models.User.email == user_credentials.username).first()
    # Even though we filter by email, SQLAlchemy returns the entire row.
    # db_user is a User object with all columns as attributes, incl. password.

    # Check if user exists 
    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid credentials"
        )
    
    # Verify password
    if not utils.verify(user_credentials.password, db_user.password):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid credentials"
        )
    
    access_token = oauth2.create_access_token(data={"user_id": db_user.id})

    # create a token (this is a placeholder, implement your own token creation logic\
    # return token
    return {"access_token": access_token, "token_type": "bearer"}