from sqlalchemy.orm import Session
from app.models.comments_model import Comment

def save(db : Session,curr : Comment) :
    db.add(curr)
    db.commit()
    db.refresh(curr)
    return curr

def find_comments_by_id(db : Session,comment_id: int) :
    return db.query(Comment).filter(Comment.id == comment_id).first()

def find_comments_by_taskid(db : Session,task_id : int) :
    return db.query(Comment).filter(Comment.task_id == task_id).all()

def delete_comment(db : Session,curr: Comment):
    db.delete(curr)
    db.commit()