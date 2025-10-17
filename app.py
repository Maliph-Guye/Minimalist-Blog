from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_cors import CORS
from datetime import datetime
import json
import os
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import secrets

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)
CORS(app)

# Configuration
UPLOAD_FOLDER = 'static/images'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Create necessary directories
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs('data', exist_ok=True)

# Admin credentials (in production, use environment variables and proper database)
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = generate_password_hash("Maliph@377")

# Data files
BLOGS_FILE = 'data/blogs.json'
COMMENTS_FILE = 'data/comments.json'
LIKES_FILE = 'data/likes.json'
SUBSCRIBERS_FILE = 'data/subscribers.json'

# Initialize data files
def init_data_files():
    files = {
        BLOGS_FILE: [],
        COMMENTS_FILE: {},
        LIKES_FILE: {},
        SUBSCRIBERS_FILE: []
    }
    for file, default in files.items():
        if not os.path.exists(file):
            with open(file, 'w') as f:
                json.dump(default, f)

init_data_files()

# Helper functions
def load_json(filename):
    with open(filename, 'r') as f:
        return json.load(f)

def save_json(filename, data):
    with open(filename, 'w') as f:
        json.dump(data, f, indent=2)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/admin')
def admin():
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))
    return render_template('admin.html')

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        if username == ADMIN_USERNAME and check_password_hash(ADMIN_PASSWORD, password):
            session['admin_logged_in'] = True
            return jsonify({'success': True})
        return jsonify({'success': False, 'message': 'Invalid credentials'}), 401
    
    return render_template('login.html')

@app.route('/admin/logout')
def admin_logout():
    session.pop('admin_logged_in', None)
    return redirect(url_for('index'))

@app.route('/api/blogs', methods=['GET'])
def get_blogs():
    blogs = load_json(BLOGS_FILE)
    return jsonify(blogs)

@app.route('/api/blogs/<int:blog_id>', methods=['GET'])
def get_blog(blog_id):
    blogs = load_json(BLOGS_FILE)
    blog = next((b for b in blogs if b['id'] == blog_id), None)
    if blog:
        return jsonify(blog)
    return jsonify({'error': 'Blog not found'}), 404

@app.route('/api/blogs', methods=['POST'])
def create_blog():
    if not session.get('admin_logged_in'):
        return jsonify({'error': 'Unauthorized'}), 401
    
    title = request.form.get('title')
    excerpt = request.form.get('excerpt')
    content = request.form.get('content')
    
    # Handle image upload
    image_url = ''
    if 'image' in request.files:
        file = request.files['image']
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
            filename = f"{timestamp}_{filename}"
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            image_url = f"/static/images/{filename}"
    
    blogs = load_json(BLOGS_FILE)
    new_blog = {
        'id': len(blogs) + 1,
        'title': title,
        'excerpt': excerpt,
        'content': content,
        'image': image_url,
        'date': datetime.now().strftime('%B %d, %Y'),
        'timestamp': datetime.now().isoformat()
    }
    
    blogs.insert(0, new_blog)  # Add to beginning
    save_json(BLOGS_FILE, blogs)
    
    return jsonify(new_blog)

@app.route('/api/blogs/<int:blog_id>/like', methods=['POST'])
def like_blog(blog_id):
    likes = load_json(LIKES_FILE)
    blog_likes = likes.get(str(blog_id), 0)
    likes[str(blog_id)] = blog_likes + 1
    save_json(LIKES_FILE, likes)
    return jsonify({'likes': likes[str(blog_id)]})

@app.route('/api/blogs/<int:blog_id>/likes', methods=['GET'])
def get_likes(blog_id):
    likes = load_json(LIKES_FILE)
    return jsonify({'likes': likes.get(str(blog_id), 0)})

@app.route('/api/blogs/<int:blog_id>/comments', methods=['GET'])
def get_comments(blog_id):
    comments = load_json(COMMENTS_FILE)
    return jsonify(comments.get(str(blog_id), []))

@app.route('/api/blogs/<int:blog_id>/comments', methods=['POST'])
def add_comment(blog_id):
    data = request.get_json()
    name = data.get('name')
    text = data.get('text')
    
    if not name or not text:
        return jsonify({'error': 'Name and comment required'}), 400
    
    comments = load_json(COMMENTS_FILE)
    if str(blog_id) not in comments:
        comments[str(blog_id)] = []
    
    new_comment = {
        'id': len(comments[str(blog_id)]) + 1,
        'name': name,
        'text': text,
        'date': datetime.now().strftime('%B %d, %Y at %I:%M %p')
    }
    
    comments[str(blog_id)].append(new_comment)
    save_json(COMMENTS_FILE, comments)
    
    return jsonify(new_comment)

@app.route('/api/subscribe', methods=['POST'])
def subscribe():
    data = request.get_json()
    email = data.get('email')
    
    if not email or '@' not in email:
        return jsonify({'error': 'Valid email required'}), 400
    
    subscribers = load_json(SUBSCRIBERS_FILE)
    
    if email in subscribers:
        return jsonify({'error': 'Already subscribed'}), 400
    
    subscribers.append(email)
    save_json(SUBSCRIBERS_FILE, subscribers)
    
    return jsonify({'message': 'Successfully subscribed!'})

if __name__ == '__main__':
    app.run(debug=True, port=5000)