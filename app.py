from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'secret'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///blog.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
migrate = Migrate(app, db)

# ============= MODELS =============
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True)
    password = db.Column(db.String(100))
    name = db.Column(db.String(100))
    posts = db.relationship('Post', backref='author', lazy=True)

class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200))
    content = db.Column(db.Text)
    published = db.Column(db.Boolean, default=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))

# ============= ROUTES =============
@app.route('/')
def index():
    user = User.query.get(session.get('user_id')) if 'user_id' in session else None
    posts = Post.query.filter_by(published=True).all()
    return render_template('index.html', user=user, posts=posts)

@app.route('/profile/<username>')
def profile(username):
    user = User.query.filter_by(username=username).first()
    return render_template('profile.html', user=user)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(
            username=request.form['username'],
            password=request.form['password']
        ).first()
        if user:
            session['user_id'] = user.id
            flash(f'Welcome {user.name}!', 'success')
        else:
            flash('Invalid credentials', 'error')
        return redirect(url_for('index'))
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out', 'info')
    return redirect(url_for('index'))

# ============= CRUD WITH db.session.add() and db.session.commit() =============

@app.route('/register', methods=['GET', 'POST'])
def register():
    """✅ CREATE: Uses db.session.add() + commit()"""
    if request.method == 'POST':
        # ✅ Create new user
        new_user = User(
            username=request.form['username'],
            password=request.form['password'],
            name=request.form['name']
        )
        db.session.add(new_user)  # ✅ ADD to session
        db.session.commit()       # ✅ SAVE to database
        flash('Registration successful!', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/create_post', methods=['GET', 'POST'])
def create_post():
    """✅ CREATE: Uses db.session.add() + commit()"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        # ✅ Create new post
        new_post = Post(
            title=request.form['title'],
            content=request.form['content'],
            published='published' in request.form,
            user_id=session['user_id']
        )
        db.session.add(new_post)  # ✅ ADD to session
        db.session.commit()       # ✅ SAVE to database
        flash('Post created!', 'success')
        return redirect(url_for('index'))
    return render_template('create_post.html')

@app.route('/edit_post/<int:id>', methods=['GET', 'POST'])
def edit_post(id):
    """✅ UPDATE: Uses ONLY db.session.commit() - no add() needed!"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    post = Post.query.get_or_404(id)
    if post.user_id != session['user_id']:
        flash('Not your post!', 'error')
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        # ✅ Update directly - NO db.session.add() needed!
        post.title = request.form['title']
        post.content = request.form['content']
        post.published = 'published' in request.form
        db.session.commit()  # ✅ Just commit
        flash('Post updated!', 'success')
        return redirect(url_for('index'))
    
    return render_template('edit_post.html', post=post)

@app.route('/delete_post/<int:id>')
def delete_post(id):
    """✅ DELETE: Uses db.session.delete() + commit()"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    post = Post.query.get_or_404(id)
    if post.user_id == session['user_id']:
        db.session.delete(post)  # ✅ DELETE
        db.session.commit()      # ✅ SAVE
        flash('Post deleted!', 'success')
    return redirect(url_for('index'))

@app.route('/my_posts')
def my_posts():
    """Show current user's posts"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    posts = Post.query.filter_by(user_id=user.id).all()
    return render_template('my_posts.html', user=user, posts=posts)

@app.route('/bulk_create', methods=['GET', 'POST'])
def bulk_create():
    """✅ BULK CREATE: Uses db.session.add_all() + commit()"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        titles = [t.strip() for t in request.form['titles'].split('\n') if t.strip()]
        
        # ✅ Create multiple posts
        posts = [Post(title=t, content=f'Content for {t}', user_id=session['user_id']) for t in titles]
        db.session.add_all(posts)  # ✅ ADD ALL at once
        db.session.commit()        # ✅ Single commit
        flash(f'Created {len(posts)} posts!', 'success')
        return redirect(url_for('my_posts'))
    
    return render_template('bulk_create.html')

@app.context_processor
def inject_year():
    return {'year': datetime.now().year}

if __name__ == '__main__':
    app.run(debug=True)