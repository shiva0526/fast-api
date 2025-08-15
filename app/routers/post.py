from .. import models, schemas, oauth2
from fastapi import FastAPI ,Response,status,HTTPException,Depends,APIRouter
from sqlalchemy.orm import Session
from ..database import engine, get_db
from typing import List, Optional
from sqlalchemy import func
router = APIRouter(
    prefix="/posts",
    tags=["Posts"]
)

@router.get("/",response_model=List[schemas.PostOut])
def get_post(db: Session = Depends(get_db),current_user:int=Depends(oauth2.get_current_user),limit:int=10,
                    skip:int=0,search: Optional[str] = ""):
    '''
    cursor.execute("""Select * from posts""")
    posts=cursor.fetchall()
    '''

    posts=db.query(models.Post).filter(models.Post.title.contains(search)).limit(limit).offset(skip).all()

    results = db.query(models.Post, func.count(models.Vote.post_id).label("votes")).join(models.Vote, models.Post.id == models.Vote.post_id,isouter=True).group_by(models.Post.id).filter(models.Post.title.contains(search)).limit(limit).offset(skip).all()
    # print(results)
    # return{"data": posts}
    return results

# @app.get("/posts")
# def get_post():
#     cursor.execute("""Select * from posts""")
#     post=cursor.fetchall()
#     return {"data":post}


# if fast api it will go through all the link or url or paths 
# if it matches then it will st op and execute the program 
# if there is to same path, first one will be executed and the 
# other would be not be exceted because as soon as it find the 
# match it will stop

# @app.post("/createpost")
# def create_post(payLoad: dict=Body(...)):
#     print(payLoad)
#     return {"new_post": f"title:{payLoad['title']}  content:{payLoad['content']}"}
# #  title str,content str

@router.post("/",status_code=status.HTTP_201_CREATED,response_model=schemas.Post)
def create_post(post:schemas.PostCrete, db: Session = Depends(get_db),current_user:int=Depends(oauth2.get_current_user)):
    # # print(post)
    # # print( post.model_dump())
    # post_dict=post.model_dump()
    # post_dict['id']=randrange(0,1000000)
    # my_posts.append(post_dict)

    # cursor.execute("""insert into posts(title,content,published) values(%s,%s,%s) RETURNING *""",(post.title,post.content,post.published))
    # new_post=cursor.fetchone()
    # conn.commit()  # commit the changes to the database
    
    print(current_user.email)
    # new_post=models.Post(title=post.title, content=post.content, published=post.published)
    new_post=models.Post(owner_id = current_user.id,**post.model_dump()) 
    """ create a new Post instance using the data from the Pydantic model and (**post.dict()) will not work in the older version of sqlalchemy
     The ** operator unpacks the dictionary into keyword arguments for the Post constructor.
    """
    db.add(new_post)
    db.commit()  # commit the changes to the database
    db.refresh(new_post)  # to add the default values like id and created_at
    # return {"data":new_post}
    return new_post  # return the newly created post
#  title str,content str


@router.get("/{id}",response_model=schemas.PostOut) # {id}  -> path parameter (it will return only string)
def get_post(id:int,response:Response,db: Session = Depends(get_db),current_user:int=Depends(oauth2.get_current_user)):
    # print(id)
    # cursor.execute("""select * from posts where id = %s""", (str(id),))

    # post=cursor.fetchone()
    # post =find_post(id)
    post= db.query(models.Post, func.count(models.Vote.post_id).label("votes")).join(models.Vote, models.Post.id == models.Vote.post_id,isouter=True).group_by(models.Post.id).filter(models.Post.id == id).first()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"post with id: {id} was not found")
        # response.status_code=status.HTTP_404_NOT_FOUND
        # return {"message":f"post with id: {id} was not found"}
    # return{"post_detail":post}
    return post  # return the post if found

@router.delete("/{id}",status_code=status.HTTP_204_NO_CONTENT)
def delete_post(id:int,db: Session = Depends(get_db),current_user:int=Depends(oauth2.get_current_user)):

    # cursor.execute("""delete from posts where id =%s returning *""",(str(id),))
    # delete_post=cursor.fetchone()
    # conn.commit()
    # find the index in the array that has the required ID
    # index=find_index_post(id)
    delete_post = db.query(models.Post).filter(models.Post.id == id).first()
    if delete_post is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"post with id:{id} does not exist")
    
    if delete_post.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="Not authorized to perform requested action")

    # return{"message":f"post with id:{id} has been deleted successfully , deleted post: {delete_post}"}  not woring becasue of
    #  status code 204 no content 
    # my_posts.pop(index)
    db.delete(delete_post)  # delete the post from the database
    # db.query(models.Post).filter(models.Post.id == id).delete()
    db.commit()
    return {Response(status_code=status.HTTP_204_NO_CONTENT), f"post with id:{id} has been deleted successfully"}  # return a success message



# to update 
@router.put("/{id}",response_model=schemas.Post)
def update_post(id:int,post:schemas.PostCrete,db: Session = Depends(get_db),current_user:int=Depends(oauth2.get_current_user)):
    # print(post)
    #  cursor.execute("""update posts set title =%s, content = %s, published = %s where id = %s returning *""",
    #                 (post.title,post.content,post.published,str(id)))
    #  updated_post=cursor.fetchone()
    #  conn.commit()
    #  index=find_index_post(id)
     post_query = db.query(models.Post).filter(models.Post.id == id)
     existing_post = post_query.first()
     if existing_post == None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"post with id:{id} does not exist")
     
     if existing_post.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="Not authorized to perform requested action")
     
     post_query.update(post.model_dump(), synchronize_session=False)
     db.commit()

    #  post_dict=post.model_dump()
    #  post_dict['id']=id
    #  my_posts[index]=post_dict
    #  return {"message":post_query.first()}
     return post_query.first()  # return the updated post