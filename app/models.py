from datetime import datetime, timedelta
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(db.Model, UserMixin):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    bio = db.Column(db.String(256), default="Aspiring developer & student.")
    avatar_url = db.Column(db.String(256), default="")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # New columns for Community features
    last_seen = db.Column(db.DateTime, default=datetime.utcnow)
    role = db.Column(db.String(20), default='student')  # 'student' or 'admin' / 'moderator'
    
    # Relationships
    projects = db.relationship('Project', backref='author', lazy='dynamic', cascade="all, delete-orphan")
    likes = db.relationship('Like', backref='user', lazy='dynamic', cascade="all, delete-orphan")
    bookmarks = db.relationship('Bookmark', backref='user', lazy='dynamic', cascade="all, delete-orphan")
    
    # Community Relationships
    help_requests = db.relationship('HelpRequest', backref='author', lazy='dynamic', cascade="all, delete-orphan")
    help_replies = db.relationship('HelpReply', backref='author', lazy='dynamic', cascade="all, delete-orphan")
    chat_messages = db.relationship('ChatMessage', backref='author', lazy='dynamic', cascade="all, delete-orphan")
    
    # Notification relationships (received vs sent)
    notifications = db.relationship('Notification', foreign_keys='Notification.user_id', backref='recipient', lazy='dynamic', cascade="all, delete-orphan")
    triggered_notifications = db.relationship('Notification', foreign_keys='Notification.sender_id', backref='sender', lazy='dynamic', cascade="all, delete-orphan")
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
        
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
        
    @property
    def is_online(self):
        if self.last_seen:
            # User is online if active in the last 2 minutes
            return datetime.utcnow() - self.last_seen < timedelta(minutes=2)
        return False
        
    def unread_notifications_count(self):
        return self.notifications.filter_by(is_read=False).count()
        
    def __repr__(self):
        return f'<User {self.username}>'


class Project(db.Model):
    __tablename__ = 'projects'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    tagline = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    github_link = db.Column(db.String(256), nullable=True)
    demo_link = db.Column(db.String(256), nullable=True)
    image_filename = db.Column(db.String(120), nullable=True)
    video_filename = db.Column(db.String(120), nullable=True)
    tags = db.Column(db.String(256), nullable=True)  # Comma-separated tags, e.g., "Python, Flask, Web"
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    
    # Relationships
    likes = db.relationship('Like', backref='project', lazy='dynamic', cascade="all, delete-orphan")
    bookmarks = db.relationship('Bookmark', backref='project', lazy='dynamic', cascade="all, delete-orphan")
    
    @property
    def tag_list(self):
        if self.tags:
            return [tag.strip() for tag in self.tags.split(',') if tag.strip()]
        return []

    def get_likes_count(self):
        return self.likes.count()

    def get_bookmarks_count(self):
        return self.bookmarks.count()

    def __repr__(self):
        return f'<Project {self.title}>'


class Like(db.Model):
    __tablename__ = 'likes'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id', ondelete='CASCADE'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    __table_args__ = (db.UniqueConstraint('user_id', 'project_id', name='unique_user_project_like'),)

    def __repr__(self):
        return f'<Like User:{self.user_id} Project:{self.project_id}>'


class Bookmark(db.Model):
    __tablename__ = 'bookmarks'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id', ondelete='CASCADE'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    __table_args__ = (db.UniqueConstraint('user_id', 'project_id', name='unique_user_project_bookmark'),)

    def __repr__(self):
        return f'<Bookmark User:{self.user_id} Project:{self.project_id}>'


# ==========================================
# New Models for Community Features
# ==========================================

class HelpRequest(db.Model):
    __tablename__ = 'help_requests'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(64), nullable=False, index=True)  # E.g., Frontend, Backend, AI/ML, CLI
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    
    # Relationships
    replies = db.relationship('HelpReply', backref='help_request', lazy='dynamic', cascade="all, delete-orphan")
    
    def __repr__(self):
        return f'<HelpRequest {self.title}>'


class HelpReply(db.Model):
    __tablename__ = 'help_replies'
    
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    help_request_id = db.Column(db.Integer, db.ForeignKey('help_requests.id', ondelete='CASCADE'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    parent_id = db.Column(db.Integer, db.ForeignKey('help_replies.id', ondelete='CASCADE'), nullable=True)
    
    # Relationships for threaded replies
    replies = db.relationship('HelpReply', backref=db.backref('parent', remote_side=[id]), cascade="all, delete-orphan")
    
    def __repr__(self):
        return f'<HelpReply id:{self.id} Request:{self.help_request_id}>'


class ChatMessage(db.Model):
    __tablename__ = 'chat_messages'
    
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    
    def __repr__(self):
        return f'<ChatMessage User:{self.user_id} Content:{self.content[:20]}>'


class Notification(db.Model):
    __tablename__ = 'notifications'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False) # Recipient
    sender_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False) # Triggering user
    type = db.Column(db.String(64), nullable=False) # E.g., 'reply', 'chat_mention'
    message = db.Column(db.Text, nullable=False)
    link = db.Column(db.String(256), nullable=True)
    is_read = db.Column(db.Boolean, default=False, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    def __repr__(self):
        return f'<Notification Recipient:{self.user_id} Read:{self.is_read}>'
