
// Load all blog posts
async function loadBlogs() {
    try {
        const response = await fetch('/api/blogs');
        const blogs = await response.json();
        const container = document.getElementById('blog-posts');
        
        if (blogs.length === 0) {
            container.innerHTML = '<p style="color: #999;">No blog posts yet.</p>';
            return;
        }
        
        container.innerHTML = blogs.map(blog => `
            <article class="post" data-id="${blog.id}">
                ${blog.image ? `<img src="${blog.image}" alt="${blog.title}" class="post-image">` : ''}
                <div class="post-date">${blog.date}</div>
                <h2 class="post-title">${blog.title}</h2>
                <div class="post-excerpt">${blog.excerpt}</div>
                
                <div class="post-actions">
                    <button class="like-btn" data-id="${blog.id}">
                        ♥ <span class="like-count">0</span> Likes
                    </button>
                    <button class="comment-toggle" data-id="${blog.id}">
                        💬 Comments
                    </button>
                </div>
                
                <div class="comments-section" id="comments-${blog.id}" style="display: none;">
                    <form class="comment-form" data-id="${blog.id}">
                        <input type="text" placeholder="Your name" required class="comment-name">
                        <textarea placeholder="Your comment" required class="comment-text"></textarea>
                        <button type="submit">Post Comment</button>
                    </form>
                    <div class="comments-list" id="comments-list-${blog.id}"></div>
                </div>
            </article>
        `).join('');
        
        // Load likes and comments for each blog
        blogs.forEach(blog => {
            loadLikes(blog.id);
            loadComments(blog.id);
        });
        
        attachEventListeners();
    } catch (error) {
        console.error('Error loading blogs:', error);
    }
}

// Load likes for a blog
async function loadLikes(blogId) {
    try {
        const response = await fetch(`/api/blogs/${blogId}/likes`);
        const data = await response.json();
        const likeBtn = document.querySelector(`.like-btn[data-id="${blogId}"] .like-count`);
        if (likeBtn) {
            likeBtn.textContent = data.likes;
        }
    } catch (error) {
        console.error('Error loading likes:', error);
    }
}

// Load comments for a blog
async function loadComments(blogId) {
    try {
        const response = await fetch(`/api/blogs/${blogId}/comments`);
        const comments = await response.json();
        const commentsList = document.getElementById(`comments-list-${blogId}`);
        
        if (commentsList) {
            commentsList.innerHTML = comments.map(comment => `
                <div class="comment">
                    <div class="comment-author">${comment.name}</div>
                    <div class="comment-date">${comment.date}</div>
                    <div class="comment-text">${comment.text}</div>
                </div>
            `).join('');
        }
    } catch (error) {
        console.error('Error loading comments:', error);
    }
}

// Attach event listeners
function attachEventListeners() {
    // Like buttons
    document.querySelectorAll('.like-btn').forEach(btn => {
        btn.addEventListener('click', async (e) => {
            const blogId = e.currentTarget.dataset.id;
            try {
                const response = await fetch(`/api/blogs/${blogId}/like`, {
                    method: 'POST'
                });
                const data = await response.json();
                e.currentTarget.querySelector('.like-count').textContent = data.likes;
                e.currentTarget.classList.add('liked');
            } catch (error) {
                console.error('Error liking blog:', error);
            }
        });
    });
    
    // Comment toggles
    document.querySelectorAll('.comment-toggle').forEach(btn => {
        btn.addEventListener('click', (e) => {
            const blogId = e.currentTarget.dataset.id;
            const commentsSection = document.getElementById(`comments-${blogId}`);
            if (commentsSection.style.display === 'none') {
                commentsSection.style.display = 'block';
            } else {
                commentsSection.style.display = 'none';
            }
        });
    });
    
    // Comment forms
    document.querySelectorAll('.comment-form').forEach(form => {
        form.addEventListener('submit', async (e) => {
            e.preventDefault();
            const blogId = form.dataset.id;
            const name = form.querySelector('.comment-name').value;
            const text = form.querySelector('.comment-text').value;
            
            try {
                const response = await fetch(`/api/blogs/${blogId}/comments`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ name, text })
                });
                
                if (response.ok) {
                    form.reset();
                    loadComments(blogId);
                }
            } catch (error) {
                console.error('Error posting comment:', error);
            }
        });
    });
}

// Subscribe form
document.getElementById('subscribe-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const email = document.getElementById('email').value;
    const messageDiv = document.getElementById('subscribe-message');
    
    try {
        const response = await fetch('/api/subscribe', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            messageDiv.className = 'success';
            messageDiv.textContent = data.message;
            e.target.reset();
        } else {
            messageDiv.className = 'error';
            messageDiv.textContent = data.error;
        }
    } catch (error) {
        messageDiv.className = 'error';
        messageDiv.textContent = 'Subscription failed. Please try again.';
    }
});

// Load blogs on page load
loadBlogs();