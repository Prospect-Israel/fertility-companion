import uuid
from datetime import datetime
from flask import Flask, render_template, request, jsonify, redirect, url_for, session, flash
from datetime import datetime, timedelta
import json
import os
from fertility_tracker import FertilityTracker

app = Flask(__name__)
app.secret_key = 'fertility_secret_key_2024'
app.config['SESSION_TYPE'] = 'filesystem'

# Initialize tracker
def get_tracker():
    if 'user_id' in session:
        return FertilityTracker(session['user_id'])
    return None

# Community data structure
COMMUNITY_DATA = {
    'discussions': [],
    'comments': {},
    'reactions': {}
}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        
        # Simple user creation
        user_id = f"user_{int(datetime.now().timestamp())}"
        session['user_id'] = user_id
        session['username'] = username
        
        # Create user data file
        user_data = {
            'user_id': user_id,
            'username': username,
            'email': email,
            'created_at': datetime.now().isoformat(),
            'profile': {}
        }
        
        with open(f'data/{user_id}.json', 'w') as f:
            json.dump(user_data, f, indent=2)
        
        flash('Account created successfully!', 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        # Simple login for demo
        session['user_id'] = f"demo_user"
        session['username'] = username
        flash('Logged in successfully!', 'success')
        return redirect(url_for('dashboard'))
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    tracker = get_tracker()
    if not tracker:
        return redirect(url_for('login'))
    
    dashboard_data = tracker.get_dashboard_data()
    return render_template('dashboard.html', **dashboard_data)

@app.route('/cycle-tracker')
def cycle_tracker():
    tracker = get_tracker()
    if not tracker:
        return redirect(url_for('login'))
    
    cycles = tracker.profile['cycles']
    
    # Calculate average cycle length
    average_cycle_length = None
    if len(cycles) > 1:
        cycle_lengths = []
        for i in range(1, len(cycles)):
            if 'cycle_length' in cycles[i]:
                cycle_lengths.append(cycles[i]['cycle_length'])
        
        if cycle_lengths:
            average_cycle_length = sum(cycle_lengths) / len(cycle_lengths)
    
    # Get current date for form max date
    current_date = datetime.now().strftime('%Y-%m-%d')
    
    return render_template('cycle_tracker.html', 
                         cycles=cycles, 
                         average_cycle_length=average_cycle_length,
                         current_date=current_date)

@app.route('/record-period', methods=['POST'])
def record_period():
    tracker = get_tracker()
    if not tracker:
        return jsonify({'error': 'Not logged in'})
    
    data = request.get_json()
    tracker.record_period(
        data['start_date'],
        data['end_date'],
        data.get('symptoms', []),
        data.get('flow_level', 'medium')
    )
    
    return jsonify({'success': True, 'message': 'Period recorded!'})

@app.route('/record-symptoms', methods=['POST'])
def record_symptoms():
    tracker = get_tracker()
    if not tracker:
        return jsonify({'error': 'Not logged in'})
    
    data = request.get_json()
    tracker.record_symptoms(data)
    return jsonify({'success': True, 'message': 'Symptoms recorded!'})

@app.route('/fertility-calculator')
def fertility_calculator():
    tracker = get_tracker()
    fertile_data = None
    if tracker:
        fertile_data = tracker.calculate_fertile_window()
    
    # Get current date for form max date
    current_date = datetime.now().strftime('%Y-%m-%d')
    
    return render_template('fertility_calculator.html', 
                         fertile_data=fertile_data,
                         current_date=current_date)

@app.route('/education')
def education():
    return render_template('education.html')

@app.route('/community')
def community():
    # Get discussions sorted by latest
    discussions = COMMUNITY_DATA.get('discussions', [])
    # Sort by created_at (newest first)
    discussions.sort(key=lambda x: x.get('created_at', ''), reverse=True)
    
    # Get some sample discussions if empty (for demo)
    if not discussions:
        discussions = [
            {
                'id': '1',
                'title': 'Tracking Irregular Cycles',
                'content': 'Has anyone successfully tracked very irregular cycles? Looking for tips...',
                'author': 'Sarah M.',
                'created_at': '2024-01-15T10:30:00',
                'views': 245,
                'comments_count': 24,
                'likes': 15,
                'category': 'Tracking'
            },
            {
                'id': '2',
                'title': 'Best Fertility Apps',
                'content': 'What fertility tracking apps do you recommend? Looking for something accurate...',
                'author': 'Jessica L.',
                'created_at': '2024-01-14T14:20:00',
                'views': 342,
                'comments_count': 42,
                'likes': 31,
                'category': 'Technology'
            },
            {
                'id': '3',
                'title': 'PCOS and Fertility',
                'content': 'Managing PCOS while trying to conceive. Any success stories or advice?',
                'author': 'Maria K.',
                'created_at': '2024-01-12T09:15:00',
                'views': 512,
                'comments_count': 56,
                'likes': 42,
                'category': 'Health Conditions'
            }
        ]
    
    return render_template('community.html', discussions=discussions)

@app.route('/profile')
def profile():
    tracker = get_tracker()
    if not tracker:
        return redirect(url_for('login'))
    return render_template('profile.html', profile=tracker.profile)

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully!', 'info')
    return redirect(url_for('index'))

# Community routes
@app.route('/create-discussion', methods=['POST'])
def create_discussion():
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'})
    
    data = request.get_json()
    discussion_id = str(uuid.uuid4())
    
    discussion = {
        'id': discussion_id,
        'title': data['title'],
        'content': data['content'],
        'category': data.get('category', 'General'),
        'author': session.get('username', 'Anonymous'),
        'author_id': session['user_id'],
        'created_at': datetime.now().isoformat(),
        'views': 0,
        'comments_count': 0,
        'likes': 0,
        'reactions': {}
    }
    
    COMMUNITY_DATA['discussions'].insert(0, discussion)  # Add to beginning for newest first
    COMMUNITY_DATA['comments'][discussion_id] = []
    
    return jsonify({'success': True, 'discussion_id': discussion_id})

@app.route('/discussion/<discussion_id>')
def discussion_detail(discussion_id):
    # Find discussion
    discussion = next((d for d in COMMUNITY_DATA['discussions'] if d['id'] == discussion_id), None)
    
    if not discussion:
        flash('Discussion not found', 'error')
        return redirect(url_for('community'))
    
    # Increment views
    discussion['views'] += 1
    
    # Get comments for this discussion
    comments = COMMUNITY_DATA['comments'].get(discussion_id, [])
    
    return render_template('discussion_detail.html', 
                         discussion=discussion, 
                         comments=comments)

@app.route('/add-comment', methods=['POST'])
def add_comment():
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'})
    
    data = request.get_json()
    discussion_id = data['discussion_id']
    
    comment = {
        'id': str(uuid.uuid4()),
        'discussion_id': discussion_id,
        'content': data['content'],
        'author': session.get('username', 'Anonymous'),
        'author_id': session['user_id'],
        'created_at': datetime.now().isoformat(),
        'likes': 0,
        'replies': []
    }
    
    # Add comment to discussion
    if discussion_id in COMMUNITY_DATA['comments']:
        COMMUNITY_DATA['comments'][discussion_id].append(comment)
    
    # Update discussion comment count
    for discussion in COMMUNITY_DATA['discussions']:
        if discussion['id'] == discussion_id:
            discussion['comments_count'] = len(COMMUNITY_DATA['comments'][discussion_id])
            break
    
    return jsonify({'success': True, 'comment': comment})

@app.route('/add-reaction', methods=['POST'])
def add_reaction():
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'})
    
    data = request.get_json()
    discussion_id = data['discussion_id']
    reaction_type = data.get('reaction', 'like')
    
    # Initialize reactions tracking
    if 'reactions' not in COMMUNITY_DATA:
        COMMUNITY_DATA['reactions'] = {}
    
    reaction_key = f"{discussion_id}_{session['user_id']}"
    
    # Update discussion reactions
    for discussion in COMMUNITY_DATA['discussions']:
        if discussion['id'] == discussion_id:
            if 'reactions' not in discussion:
                discussion['reactions'] = {}
            
            # Remove previous reaction if exists
            if reaction_key in discussion['reactions']:
                old_reaction = discussion['reactions'][reaction_key]
                if old_reaction in discussion:
                    discussion[old_reaction] = max(0, discussion.get(old_reaction, 0) - 1)
            
            # Add new reaction
            discussion['reactions'][reaction_key] = reaction_type
            if reaction_type in discussion:
                discussion[reaction_type] = discussion.get(reaction_type, 0) + 1
            else:
                discussion[reaction_type] = 1
            
            # Special case for 'like' which is also tracked separately
            if reaction_type == 'like':
                discussion['likes'] = discussion.get('likes', 0) + 1
            
            break
    
    return jsonify({'success': True})

if __name__ == '__main__':
    os.makedirs('data', exist_ok=True)
    app.run(debug=True)