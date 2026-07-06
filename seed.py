from app import app
from models import db, User, Post

def seed_database():
    """Seed the database with sample data"""
    with app.app_context():
        # Clear database
        print("🗑️ Dropping existing tables...")
        db.drop_all()
        
        print("📋 Creating tables...")
        db.create_all()
        
        # ✅ Create users
        print("👤 Creating users...")
        users = [
            User(username='admin', password='pass', name='Admin User', role='admin'),
            User(username='jane', password='pass', name='Jane Smith'),
            User(username='bob', password='pass', name='Bob Johnson')
        ]
        db.session.add_all(users)
        db.session.commit()
        print(f"✅ Created {len(users)} users")
        
        # ✅ Create posts
        print("📝 Creating posts...")
        posts = [
            Post(title='First Post', content='Hello World! This is my first post.', user_id=1),
            Post(title='Flask is Great', content='Learning Flask is fun and easy!', user_id=2),
            Post(title='My Draft', content='This is not published yet.', published=False, user_id=1),
            Post(title='Python Tips', content='Python is awesome for web development.', user_id=3)
        ]
        db.session.add_all(posts)
        db.session.commit()
        print(f"✅ Created {len(posts)} posts")
        
        print("\n" + "="*50)
        print("🎉 DATABASE SEEDED SUCCESSFULLY!")
        print("="*50)
        print("🔑 Login Credentials:")
        print("   admin / pass  (Admin)")
        print("   jane / pass   (User)")
        print("   bob / pass    (User)")
        print("="*50)

if __name__ == '__main__':
    seed_database()