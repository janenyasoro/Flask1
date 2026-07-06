from flask import render_template, request, redirect, url_for, flash, session
from app import app
from models import db, User, Post
from datetime import datetime

# ✅ Instead, use the app from the imported module
# The app will be available because routes.py is imported into app.py

# Home route

@app.route('/')
def index():
    """Home page - shows all published posts"""
    user = None
    if 'user_id' in session:
        user = User.query.get(session['user_id'])
    
    posts = Post.query.filter_by(published=True).order_by(Post.created_at.desc()).all()
    return render_template('index.html', user=user, posts=posts)

# Test route to verify Flask is working

@app.route('/test')
def test():
    """Test route to verify Flask is working"""
    return "✅ Flask is working! Routes are loaded."

#  Authentication routes (login, logout, register)

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login route"""
    if 'user_id' in session:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username, password=password).first()
        
        if user:
            session['user_id'] = user.id
            session['username'] = user.username
            flash(f'Welcome {user.name}!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Invalid credentials!', 'error')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    """Logout route"""
    session.clear()
    flash('Logged out!', 'info')
    return redirect(url_for('index'))

# register/add user route

@app.route('/register', methods=['GET', 'POST'])
def register():
    """✅ CREATE USER: Uses db.session.add() + commit()"""
    if 'user_id' in session:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username = request.form.get('username').strip()
        password = request.form.get('password')
        name = request.form.get('name').strip()
        
        # Check if username exists
        if User.query.filter_by(username=username).first():
            flash('Username already exists!', 'error')
            return render_template('register.html', username=username, name=name)
        
        # ✅ Create new user
        new_user = User(
            username=username,
            password=password,
            name=name
        )
        
        db.session.add(new_user)
        db.session.commit()
        
        flash(f'Registration successful! Welcome {name}!', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

# Create post route

@app.route('/create_post', methods=['GET', 'POST'])
def create_post():
    """✅ CREATE POST: Uses db.session.add() + commit()"""
    if 'user_id' not in session:
        flash('Please login first!', 'warning')
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        title = request.form.get('title').strip()
        content = request.form.get('content').strip()
        published = 'published' in request.form
        
        new_post = Post(
            title=title,
            content=content,
            published=published,
            user_id=session['user_id']
        )
        
        db.session.add(new_post)
        db.session.commit()
        
        flash('Post created successfully!', 'success')
        return redirect(url_for('index'))
    
    return render_template('create_post.html')

# Edit post route

@app.route('/edit_post/<int:id>', methods=['GET', 'POST'])
def edit_post(id):
    """✅ UPDATE POST: Uses ONLY db.session.commit() - no add() needed!"""
    if 'user_id' not in session:
        flash('Please login first!', 'warning')
        return redirect(url_for('login'))
    
    post = Post.query.get_or_404(id)
    
    if post.user_id != session['user_id']:
        flash('You can only edit your own posts!', 'error')
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        post.title = request.form.get('title').strip()
        post.content = request.form.get('content').strip()
        post.published = 'published' in request.form
        db.session.commit()
        
        flash('Post updated successfully!', 'success')
        return redirect(url_for('index'))
    
    return render_template('edit_post.html', post=post)

# Delete post route

@app.route('/delete_post/<int:id>')
def delete_post(id):
    """✅ DELETE POST: Uses db.session.delete() + commit()"""
    if 'user_id' not in session:
        flash('Please login first!', 'warning')
        return redirect(url_for('login'))
    
    post = Post.query.get_or_404(id)
    
    if post.user_id == session['user_id']:
        db.session.delete(post)
        db.session.commit()
        flash('Post deleted!', 'success')
    else:
        flash('You can only delete your own posts!', 'error')
    
    return redirect(url_for('index'))

# =My Posts route

@app.route('/my_posts')
def my_posts():
    """Show current user's posts"""
    # ✅ Check if user is logged in FIRST
    if 'user_id' not in session:
        flash('Please login first!', 'warning')
        return redirect(url_for('login'))
    
    # ✅ Now get the user (we know they're logged in)
    user = User.query.get(session['user_id'])
    
    # ✅ Check if user exists in database
    if not user:
        session.clear()  # Clear invalid session
        flash('User not found! Please login again.', 'error')
        return redirect(url_for('login'))
    
    # ✅ Get user's posts
    posts = Post.query.filter_by(user_id=user.id).order_by(Post.created_at.desc()).all()
    
    return render_template('my_posts.html', user=user, posts=posts)

# Profile route

@app.route('/profile/<username>')
def profile(username):
    """User profile page"""
    user = User.query.filter_by(username=username).first_or_404()
    return render_template('profile.html', user=user)

    # Bulk create posts route
@app.route('/bulk_create', methods=['GET', 'POST'])
def bulk_create():
    """✅ BULK CREATE: Uses db.session.add_all() + commit()"""
    if 'user_id' not in session:
        flash('Please login first!', 'warning')
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        titles = request.form.get('titles', '').split('\n')
        titles = [t.strip() for t in titles if t.strip()]
        
        if not titles:
            flash('Please enter at least one title!', 'error')
            return render_template('bulk_create.html')
        
        posts = []
        for title in titles:
            post = Post(
                title=title,
                content=f'Content for {title}',
                published=True,
                user_id=session['user_id']
            )
            posts.append(post)
        
        db.session.add_all(posts)
        db.session.commit()
        
        flash(f'Created {len(posts)} posts!', 'success')
        return redirect(url_for('my_posts'))
    
    return render_template('bulk_create.html')

# Context processor to inject current year into templates

@app.context_processor
def inject_year():
    return {'year': datetime.now().year}