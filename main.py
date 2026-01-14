from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from fastapi.middleware.cors import CORSMiddleware
from database import get_db, engine, Base
from sqlalchemymodel import User
from pydanticmodel import UserCreate, UserResponse

Base.metadata.create_all(bind=engine)

app = FastAPI()

origins = ["http://localhost:3000",
            "https://rush-preferred-enemies-alabama.trycloudflare.com"
    ]

app.add_middleware( CORSMiddleware , 
        allow_origins=origins ,
        allow_methods=["*"],
        allow_headers=["*"],
)


@app.post("/users", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(User.email == user.email).first()
    if existing_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Email already registered")

    db_user = User(
        name=user.name,
        email=user.email,
        is_active=True
    )

    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


@app.get("/users", response_model=list[UserResponse])
def get_users(db: Session = Depends(get_db)):

    return db.query(User).all()


@app.get("/users/{id}", response_model=UserResponse)
def get_user(id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="User not found")
    return user


@app.put("/users/{id}", response_model=UserResponse)
def update_user(id: int, user: UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.id == id).first()
    if not db_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="User not found" )

    email_owner = db.query(User).filter(User.email == user.email,User.id != id).first()

    if email_owner:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Email already in use by another user")

    db_user.name = user.name
    db_user.email = user.email

    db.commit()
    db.refresh(db_user)
    return db_user


@app.delete("/users/{id}", status_code=status.HTTP_200_OK)
def delete_user(id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="User not found")

    db.delete(user)
    db.commit()
    return {"message": "User deleted successfully"}
