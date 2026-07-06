from flask import Flask
from models import db
from flask_migrate import Migrate

# Create the Flask app 
app = Flask(__name__)
app.secret_key = 'secret'

# Database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///blog.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize the database and migration objects
db.init_app(app)
migrate = Migrate(app, db)

# ✅ Import routes AFTER app is created
# ✅ Use 'from routes import *' to register all routes
from routes import *

if __name__ == '__main__':
    app.run(debug=True, host="127.0.0.1", port=5000)