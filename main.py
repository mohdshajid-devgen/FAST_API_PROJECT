from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from database import engine,SessionLocal
import models,schemas

app = FastAPI()


@app.on_event("startup")
def startup():
    try:
        models.Base.metadata.create_all(bind=engine)
    except Exception as e:
        print(f"Could not connect to database at startup: {e}")

#db dependencies
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


#home route
@app.get("/")
def home():
    return {"message": "Hello from FastAPI!"}

#creating Blog
@app.post("/Blog", response_model=schemas.BlogResponse)
def post_blog(blog : schemas.BlogCreate, db:Session = Depends(get_db)):
    new_blog = models.blog(
        title = blog.title,
        content = blog.content
    )
    db.add(new_blog)
    db.commit()
    db.refresh(new_blog)
    return new_blog

#real all blogs
@app.get("/blogs", response_model=list[schemas.BlogResponse])
def get_blogs(db:Session = Depends(get_db)):
    return db.query(models.blog).all()

#read blogs by id
@app.get("/blogs/{blog_id}", response_model=schemas.BlogResponse)
def get_blog(blog_id : int, db:Session = Depends(get_db)):
    Blog = db.query(models.blog).filter(models.blog.id == blog_id).first()

    if not Blog:
        raise HTTPException(
            status_code=404,
            detail="blog not found"
        )
    return Blog

#update blog

@app.put("/blogs/{blog_id}", response_model= schemas.BlogResponse)
def update_blog(blog_id : int, blog : schemas.BlogCreate, db:Session = Depends(get_db)):
    Blog = db.query(models.blog).filter(models.blog.id == blog_id).first()
    if not Blog:
        raise HTTPException(
            status_code=404,
            detail="blog not found"          
        )
     
    Blog.title = blog.title
    Blog.content = blog.content
     
    db.commit()
     
    return Blog

     



#delete blog
@app.delete("/blogs/{blog_id}")
def del_blog(blog_id : int,db:Session = Depends(get_db)):
    Blog = db.query(models.blog).filter(models.blog.id == blog_id).first()
    if not Blog:
        raise HTTPException(
            status_code=404,
            detail="blod not found"
        )
    db.delete(Blog)
    db.commit()
    return {"message":"deleted"}
