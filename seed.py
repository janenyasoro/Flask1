from app import app, db, User, Post

with app.app_context():
    # Clear database
    db.drop_all()
    db.create_all()
    
    # ✅ CREATE users with db.session.add() + commit()
    users = [
        User(username='admin', password='pass', name='Admin'),
        User(username='jane', password='pass', name='Jane'),
        User(username='bob', password='pass', name='Bob')
    ]
    db.session.add_all(users)  # ✅ ADD all
    db.session.commit()        # ✅ SAVE
    
    # ✅ CREATE posts
    posts = [
        Post(title='First Post', content='Hello World!', user_id=users[0].id),
        Post(title='Second Post', content='Flask is great!', user_id=users[1].id),
        Post(title='Draft', content='Not published yet', published=False, user_id=users[0].id)
    ]
    db.session.add_all(posts)  # ✅ ADD all
    db.session.commit()        # ✅ SAVE
    
    # ✅ UPDATE without db.session.add()
    first_post = Post.query.first()
    first_post.content = 'Updated content!'  # Modify directly
    db.session.commit()  # ✅ Just commit - no add() needed!
    
    print('✅ Database seeded!')
    print(f'Users: {len(users)}, Posts: {len(posts)}')
    print('\n🔑 Login: admin/pass, jane/pass, bob/pass')