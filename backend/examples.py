from fastapi import FastAPI, File, UploadFile, HTTPException
from typing import Annotated
from pydantic import BaseModel, EmailStr, HttpUrl, Field, List

app = FastAPI()

# user base model, shared by user in and user out
class UserBase(BaseModel):
    username: str
    email: EmailStr
    full_name: str | None = None

# user in model, used to create a user, when in input, it must have a password
class UserIn(UserBase):
    password: str

# user out model, used to return a user, when out output, it must not have a password
class UserOut(UserBase):
    pass

# user in db model, used to save a user, when in db, it must have a hashed password
class UserInDB(UserBase):
    hashed_password: str

# fake password hasher
def fake_password_hasher(raw_password: str):
    return "supersecret" + raw_password

# fake save user
def fake_save_user(user_in: UserIn):
    hashed_password = fake_password_hasher(user_in.password)
    user_in_db = UserInDB(**user_in.dict(), hashed_password=hashed_password)
    print("User saved! ..not really")
    return user_in_db

# create user
@app.post("/user/", response_model=UserOut)
async def create_user(user_in: UserIn):
    user_saved = fake_save_user(user_in)
    return user_saved



# examples of urls and models
class Image(BaseModel):
    url: HttpUrl
    name: str

class Item(BaseModel):
    # This will forbid any extra fields that are not defined in the model
    model_config = {"extra": "forbid"}

    name: str
    description: str | None = Field(
        default=None, title="The description of the item", max_length=300, examples=["A very nice Item"]
    )
    price: float
    tax: float | None = None
    tags: List[str] = []
    images: List[Image] | None = None

# example
# {
#     "name": "Foo",
#     "description": "The pretender",
#     "price": 42.0,
#     "tax": 3.2,
#     "tags": [
#         "rock",
#         "metal",
#         "bar"
#     ],
#     "images": [
#         {
#             "url": "http://example.com/baz.jpg",
#             "name": "The Foo live"
#         },
#         {
#             "url": "http://example.com/dave.jpg",
#             "name": "The Baz"
#         }
#     ]
# }

items = {"foo": "The Foo fighters", "bar": "The Baz", "baz": "The Foo"}
# Path Parameters, /items/123?q=foo
@app.get("/items/{item_id}", status_code=200)
async def read_item(item_id: str, q: str | None = None):
    if item_id not in items:
        raise HTTPException(status_code=404, detail="Item not found", headers={"X-Error": "There goes my error"})
    
    if q:
        return {"item_id": item_id, "q": q}
    return {"item_id": item_id}

@app.put("/items/{item_id}", status_code=200)
async def update_item(item_id: int, item: Item):
    return {"item_id": item_id, "item": item}

# Query Parameters, /items/?skip=0&limit=10
@app.get("/items/", status_code=200)
async def read_item_query(skip: int = 0, limit: int = 10):
    return {"skip": skip, "limit": limit}

# Request Body, /items/
@app.post("/items/", status_code=201)
async def create_item(item: Item) -> Item:
    return item

# files management
@app.post("/files/")
async def create_file(file: Annotated[bytes, File()]):
    return {"file_size": len(file)}


@app.post("/uploadfile/")
async def create_upload_file(file: UploadFile):
    return {"filename": file.filename}