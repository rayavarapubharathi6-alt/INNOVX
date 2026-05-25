from flask import Flask, render_template, request, redirect, session, url_for, flash
import sqlite3
import os
import math
import random

app = Flask(__name__)
app.secret_key = "antigravity_nexus_secure_key_2026"
DB_PATH = os.path.join(os.path.dirname(__file__), "database.db")

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

# Home page / Landing Page
@app.route('/')
def home():
    user = None
    if 'user_id' in session:
        conn = get_db_connection()
        user = conn.execute("SELECT * FROM users WHERE id = ?", (session['user_id'],)).fetchone()
        conn.close()
    return render_template('index.html', current_user=user)

# Register Route
@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
        
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()
        role = request.form.get('role', 'Student Innovator')
        university = request.form.get('university', 'Nexus Institute of Technology').strip()
        skills = request.form.get('skills', '').strip()
        bio = request.form.get('bio', '').strip()
        interests = request.form.get('interests', '').strip()

        if not name or not email or not password:
            flash("Name, email, and password are required.", "error")
            return redirect(url_for('register'))

        conn = get_db_connection()
        try:
            conn.execute(
                "INSERT INTO users (name, email, password, role, university, skills, bio, interests, reputation) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (name, email, password, role, university, skills, bio, interests, 10)
            )
            conn.commit()
            
            # Fetch newly created user to log them in
            new_user = conn.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
            session['user_id'] = new_user['id']
            session['user_name'] = name
            
            flash("Welcome to AntiGravity Nexus! Your account has been registered.", "success")
            return redirect(url_for('dashboard'))
        except sqlite3.IntegrityError:
            flash("Email already registered. Try logging in.", "error")
            return redirect(url_for('register'))
        finally:
            conn.close()

    return render_template('register.html')

# Login Route
@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()

        conn = get_db_connection()
        user = conn.execute("SELECT * FROM users WHERE email = ? AND password = ?", (email, password)).fetchone()
        conn.close()

        if user:
            session['user_id'] = user['id']
            session['user_name'] = user['name']
            flash("Successfully logged in.", "success")
            return redirect(url_for('dashboard'))
        else:
            flash("Invalid email or password.", "error")
            return redirect(url_for('login'))

    return render_template('login.html')

# Logout Route
@app.route('/logout')
def logout():
    session.clear()
    flash("Successfully logged out.", "success")
    return redirect(url_for('home'))

# Dashboard (Ecosystem Command Deck)
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    user = conn.execute("SELECT * FROM users WHERE id = ?", (session['user_id'],)).fetchone()
    
    # Leaderboard: Top students sorted by reputation descending
    leaderboard = conn.execute("SELECT name, role, reputation FROM users ORDER BY reputation DESC LIMIT 5").fetchall()
    
    # Hackathons
    hackathons = conn.execute("SELECT * FROM hackathons").fetchall()
    
    # Simple dynamic stats
    stats = {
        'total_users': conn.execute("SELECT COUNT(*) FROM users").fetchone()[0],
        'total_ideas': conn.execute("SELECT COUNT(*) FROM ideas").fetchone()[0],
        'total_research': conn.execute("SELECT COUNT(*) FROM research").fetchone()[0],
        'total_threads': conn.execute("SELECT COUNT(*) FROM forum_threads").fetchone()[0],
    }
    conn.close()

    return render_template('dashboard.html', current_user=user, leaderboard=leaderboard, hackathons=hackathons, stats=stats)

# Profile Showcase & Smart Bio Analyzer & Team Matching
@app.route('/profile', methods=['GET', 'POST'])
def profile():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    user = conn.execute("SELECT * FROM users WHERE id = ?", (session['user_id'],)).fetchone()

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        role = request.form.get('role', '').strip()
        university = request.form.get('university', '').strip()
        skills = request.form.get('skills', '').strip()
        bio = request.form.get('bio', '').strip()
        interests = request.form.get('interests', '').strip()

        conn.execute(
            "UPDATE users SET name = ?, role = ?, university = ?, skills = ?, bio = ?, interests = ? WHERE id = ?",
            (name, role, university, skills, bio, interests, session['user_id'])
        )
        conn.commit()
        session['user_name'] = name
        conn.close()
        flash("Profile updated successfully.", "success")
        return redirect(url_for('profile'))

    # --- LOCAL SMART AI: Resume/Bio Keyword Analyzer ---
    bio_content = user['bio'] or ""
    skills_content = user['skills'] or ""
    full_text = (bio_content + " " + skills_content).lower()

    # Core aerospace / anti-gravity keywords
    aerospace_keywords = {
        'quantum': 'quantum state manipulation',
        'superconducting': 'high-temperature superconductors',
        'levitation': 'magnetic levitation or passive diamagnetism',
        'propulsion': 'futuristic warp propulsion mechanisms',
        'magnet': 'high-intensity superconducting coils',
        'aerospace': 'aerodynamics or orbital mobility configurations',
        'shielding': 'electrostatic or gravitational field deflection',
        'stability': 'dynamic anti-gravity control loop stabilizer',
        'diamagnetic': 'passive mechanical suspension systems',
        'fusion': 'high-energy plasma fusion containment systems'
    }

    found_keywords = []
    missing_keywords = []
    
    for kw, label in aerospace_keywords.items():
        if kw in full_text:
            found_keywords.append(label)
        else:
            missing_keywords.append(label)

    # Compute Bio Score (base 40 points, +6 per keyword found, max 100)
    base_score = 40 if len(user['name']) > 3 else 10
    keyword_score = len(found_keywords) * 6
    bio_score = min(100, base_score + keyword_score)

    # Generate custom advice
    advice = []
    if bio_score < 60:
        advice.append("Provide a deeper description of your technical interests in levitation and space-time fields.")
    if not skills_content:
        advice.append("List specific engineering skills (e.g., Solidworks, CAD, Python, Electrodynamics).")
    if missing_keywords:
        advice.append(f"Consider integrating space tech competencies such as: {', '.join(missing_keywords[:3])}.")
    if not advice:
        advice.append("Ecosystem Profile Rating: OPTIMAL. Ready for orbital venture placement.")

    # --- LOCAL SMART AI: Team Compatibility Matching ---
    # Find up to 3 complementary teammates (users with complementary roles/skills)
    all_users = conn.execute("SELECT * FROM users WHERE id != ?", (session['user_id'],)).fetchall()
    teammate_suggestions = []

    user_interests = set([i.strip().lower() for i in (user['interests'] or "").split(',') if i.strip()])
    user_skills = set([s.strip().lower() for s in (user['skills'] or "").split(',') if s.strip()])

    for other in all_users:
        other_interests = set([i.strip().lower() for i in (other['interests'] or "").split(',') if i.strip()])
        other_skills = set([s.strip().lower() for s in (other['skills'] or "").split(',') if s.strip()])
        
        # Calculate overlap in interest as a matching metric (Jaccard similarity style)
        shared_interests = user_interests.intersection(other_interests)
        
        # We look for skill complementarity (if I don't have a skill they do)
        complementary_skills = other_skills.difference(user_skills)
        
        # Matching index calculation
        base_match = 50
        interest_bonus = len(shared_interests) * 15
        skill_bonus = len(complementary_skills) * 10
        match_percentage = min(98, base_match + interest_bonus + skill_bonus)

        # Let's suggest them if the match percentage is high or we need matches
        teammate_suggestions.append({
            'name': other['name'],
            'role': other['role'],
            'skills': other['skills'],
            'interests': other['interests'],
            'match_percent': match_percentage,
            'email': other['email']
        })

    # Sort teammates by matching score descending
    teammate_suggestions = sorted(teammate_suggestions, key=lambda x: x['match_percent'], reverse=True)[:3]
    
    conn.close()

    return render_template(
        'profile.html',
        current_user=user,
        bio_score=bio_score,
        found_keywords=found_keywords,
        advice=advice,
        teammates=teammate_suggestions
    )

# Startup Ideas & AI Idea Generator
@app.route('/ideas', methods=['GET', 'POST'])
def ideas():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    ideas_list = conn.execute("SELECT * FROM ideas ORDER BY upvotes DESC").fetchall()
    
    generated_idea = None
    # Retrieve generated idea from session if page is reloaded
    if 'generated_idea' in session:
        generated_idea = session.pop('generated_idea')

    if request.method == 'POST':
        action = request.form.get('action')
        
        # Standard user-submitted idea
        if action == 'submit_idea':
            title = request.form.get('title', '').strip()
            category = request.form.get('category', 'Magnetic Levitation')
            description = request.form.get('description', '').strip()

            if title and description:
                conn.execute(
                    "INSERT INTO ideas (user_id, author_name, title, description, category, upvotes) VALUES (?, ?, ?, ?, ?, ?)",
                    (session['user_id'], session['user_name'], title, description, category, 1)
                )
                conn.commit()
                
                # Give user reputation point for sharing!
                conn.execute("UPDATE users SET reputation = reputation + 2 WHERE id = ?", (session['user_id'],))
                conn.commit()
                flash("Your startup idea has been shared with the Nexus!", "success")
                conn.close()
                return redirect(url_for('ideas'))
            else:
                flash("Title and description are required.", "error")
                
        # --- LOCAL SMART AI: Startup Idea Generator ---
        elif action == 'generate_ai_idea':
            tech_core = request.form.get('tech_core', 'Magnetic Levitation')
            target_market = request.form.get('target_market', 'Urban Transit')
            additional_notes = request.form.get('additional_notes', '').strip()

            # Seed templates to compile extremely high-end sci-fi business ideas
            names_by_tech = {
                'Magnetic Levitation': ['ApexFlux Transport', 'MagLev Orbitals', 'HyperGlide Transit', 'ZeroForce Networks'],
                'Electrostatic Shielding': ['IonArmor Space', 'StaticShield Systems', 'Aegis Fields', 'NovaDeflect'],
                'Diamagnetic Materials': ['BismuthLogix', 'HoverFloats', 'DiaGuide Sorting', 'CarbonLev Technologies'],
                'Warp Propulsion': ['Alcubierre Engines', 'AetherDrive Systems', 'WarpLogistics', 'ApexWarp Space'],
                'Superconductors': ['CryoPuck Energy', 'ZeroResistence Rail', 'NexusFlux Labs', 'QuantumTether Inc.']
            }

            company_name = random.choice(names_by_tech.get(tech_core, ['AntiGravity Systems'])) + " " + str(random.randint(10, 99))
            
            vision_templates = [
                f"Establishing the infrastructure for zero-resistance {target_market.lower()} utilizing high-efficiency {tech_core.lower()}.",
                f"Pioneering autonomous {target_market.lower()} via next-generation {tech_core.lower()} and structural levitation dynamics.",
                f"Revolutionizing industrial scale {target_market.lower()} utilizing custom {tech_core.lower()} stabilizers."
            ]
            vision = random.choice(vision_templates)
            
            architecture = f"Our technology harnesses custom {tech_core.lower()} alloys cooled to critical temperatures. Utilizing an array of superconducting plates, we generate a persistent levitation corridor. The vehicle floats autonomously with zero friction, guided by custom electromagnetic induction rings. Feedback stability is maintained at 120Hz using server-side control vectors."
            
            market_validation = f"The {target_market.lower()} space currently suffers from high friction wear, fuel overhead, or orbital friction. By integrating {tech_core.lower()}, operators reduce maintenance overhead by 92% and increase delivery speeds by 3.5x. Total Addressable Market (TAM) is estimated at $45B globally by 2032."
            
            milestones = [
                f"1. Finalize composite alloy formulation for high-intensity {tech_core.lower()}.",
                f"2. Build 1:10 scale functional prototype running on a closed-loop track.",
                f"3. Secure aerospace safety certifications and initiate commercial {target_market.lower()} deployment."
            ]

            generated_idea = {
                'name': company_name,
                'tech': tech_core,
                'market': target_market,
                'vision': vision,
                'architecture': architecture,
                'market_fit': market_validation,
                'milestones': milestones,
                'notes': additional_notes
            }
            # Put in session to survive redirect
            session['generated_idea'] = generated_idea
            conn.close()
            flash("AI Startup Pitch Synthesized Successfully!", "success")
            return redirect(url_for('ideas'))

    conn.close()
    return render_template('ideas.html', ideas=ideas_list, ai_idea=generated_idea)

# Idea upvoting
@app.route('/ideas/upvote/<int:idea_id>')
def upvote_idea(idea_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    # Check if idea exists
    idea = conn.execute("SELECT * FROM ideas WHERE id = ?", (idea_id,)).fetchone()
    if idea:
        conn.execute("UPDATE ideas SET upvotes = upvotes + 1 WHERE id = ?", (idea_id,))
        # Give author reputation
        conn.execute("UPDATE users SET reputation = reputation + 1 WHERE id = ?", (idea['user_id'],))
        conn.commit()
        flash("Idea upvoted!", "success")
    conn.close()
    return redirect(url_for('ideas'))

# Research Hub & Recommendation System
@app.route('/research', methods=['GET', 'POST'])
def research():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    user = conn.execute("SELECT * FROM users WHERE id = ?", (session['user_id'],)).fetchone()
    papers = conn.execute("SELECT * FROM research ORDER BY id DESC").fetchall()
    
    # Custom simulation uploads list (stored dynamically in session or mocked)
    sims = [
        {'title': 'Electrostatic Pod Levitator v1.4', 'uploader': 'Alice Sterling', 'mass': '4.5kg', 'intensity': '7.2T', 'status': 'STABLE'},
        {'title': 'Warp Field Manifold Simulation', 'uploader': 'Dr. Helen Vance', 'mass': '15.0kg', 'intensity': '14.0T', 'status': 'STABLE (FLUX PINNING)'},
        {'title': 'Bismuth Diamagnetic Sorting Rig', 'uploader': 'Bob Stark', 'mass': '2.0kg', 'intensity': '3.5T', 'status': 'UNSTABLE'}
    ]

    # --- LOCAL SMART AI: Research Recommendation Engine ---
    user_interests = [i.strip().lower() for i in (user['interests'] or "").split(',') if i.strip()]
    recommended_papers = []

    for paper in papers:
        paper_tags = [t.strip().lower() for t in (paper['tags'] or "").split(',') if t.strip()]
        
        # Jaccard overlapping interest matching
        intersection = set(user_interests).intersection(set(paper_tags))
        union = set(user_interests).union(set(paper_tags))
        
        jaccard_score = len(intersection) / len(union) if union else 0.0
        match_percentage = int(jaccard_score * 100)

        # Boost base match if user role matches paper topic (e.g. quantum theorist matches warp field)
        if user['role'].lower() == 'quantum theorist' and 'warp' in paper['title'].lower():
            match_percentage = min(99, match_percentage + 40)
        elif user['role'].lower() == 'aerospace engineer' and 'mobility' in paper['title'].lower():
            match_percentage = min(99, match_percentage + 40)

        # Base minimum matching percentage for student curiosity!
        match_percentage = max(15, match_percentage)

        recommended_papers.append({
            'id': paper['id'],
            'title': paper['title'],
            'author': paper['author'],
            'abstract': paper['abstract'],
            'tags': paper['tags'],
            'match_percent': match_percentage
        })

    # Sort recommended papers by match percentage
    recommended_papers = sorted(recommended_papers, key=lambda x: x['match_percent'], reverse=True)

    if request.method == 'POST':
        # Add new research paper
        title = request.form.get('title', '').strip()
        author = request.form.get('author', '').strip()
        abstract = request.form.get('abstract', '').strip()
        tags = request.form.get('tags', '').strip()

        if title and author and abstract:
            conn.execute(
                "INSERT INTO research (title, author, abstract, tags, url) VALUES (?, ?, ?, ?, ?)",
                (title, author, abstract, tags, "#")
            )
            conn.commit()
            
            # Reputation bonus for publishing!
            conn.execute("UPDATE users SET reputation = reputation + 5 WHERE id = ?", (session['user_id'],))
            conn.commit()
            
            flash("Research publication uploaded successfully to the repository.", "success")
            conn.close()
            return redirect(url_for('research'))
        else:
            flash("All fields are required to upload a paper.", "error")

    conn.close()
    return render_template('research.html', papers=recommended_papers, current_user=user, simulations=sims)

# Innovation Discussion Forum
@app.route('/forum', methods=['GET', 'POST'])
def forum():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    category = request.args.get('category', 'All')

    if category == 'All':
        threads = conn.execute("SELECT * FROM forum_threads ORDER BY id DESC").fetchall()
    else:
        threads = conn.execute("SELECT * FROM forum_threads WHERE category = ? ORDER BY id DESC", (category,)).fetchall()

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        category_post = request.form.get('category', 'Levitation Tech')
        content = request.form.get('content', '').strip()

        if title and content:
            conn.execute(
                "INSERT INTO forum_threads (user_id, author_name, title, content, category, replies_count, likes) VALUES (?, ?, ?, ?, ?, 0, 1)",
                (session['user_id'], session['user_name'], title, content, category_post)
            )
            conn.commit()
            
            # Give reputation for starting discussions
            conn.execute("UPDATE users SET reputation = reputation + 2 WHERE id = ?", (session['user_id'],))
            conn.commit()
            flash("Thread created successfully.", "success")
            conn.close()
            return redirect(url_for('forum', category=category_post))
        else:
            flash("Title and content are required.", "error")

    conn.close()
    return render_template('forum.html', threads=threads, active_category=category)

# Thread detail and replies
@app.route('/forum/thread/<int:thread_id>', methods=['GET', 'POST'])
def thread_detail(thread_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    thread = conn.execute("SELECT * FROM forum_threads WHERE id = ?", (thread_id,)).fetchone()
    
    if not thread:
        conn.close()
        flash("Thread not found.", "error")
        return redirect(url_for('forum'))

    if request.method == 'POST':
        content = request.form.get('content', '').strip()
        if content:
            conn.execute(
                "INSERT INTO forum_replies (thread_id, user_id, author_name, content) VALUES (?, ?, ?, ?)",
                (thread_id, session['user_id'], session['user_name'], content)
            )
            conn.execute("UPDATE forum_threads SET replies_count = replies_count + 1 WHERE id = ?", (thread_id,))
            conn.execute("UPDATE users SET reputation = reputation + 1 WHERE id = ?", (session['user_id'],))
            conn.commit()
            flash("Comment posted.", "success")
            conn.close()
            return redirect(url_for('thread_detail', thread_id=thread_id))
        else:
            flash("Comment content cannot be blank.", "error")

    replies = conn.execute("SELECT * FROM forum_replies WHERE thread_id = ? ORDER BY id ASC", (thread_id,)).fetchall()
    conn.close()
    return render_template('thread_detail.html', thread=thread, replies=replies)

# Like thread
@app.route('/forum/thread/<int:thread_id>/like')
def like_thread(thread_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    thread = conn.execute("SELECT * FROM forum_threads WHERE id = ?", (thread_id,)).fetchone()
    if thread:
        conn.execute("UPDATE forum_threads SET likes = likes + 1 WHERE id = ?", (thread_id,))
        conn.execute("UPDATE users SET reputation = reputation + 1 WHERE id = ?", (thread['user_id'],))
        conn.commit()
        flash("Thread upvoted!", "success")
    conn.close()
    return redirect(url_for('thread_detail', thread_id=thread_id))

# Collaboration Rooms
@app.route('/collaborate', methods=['GET', 'POST'])
def collaborate():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip()

        if name and description:
            conn.execute(
                "INSERT INTO collab_rooms (name, description, creator_id) VALUES (?, ?, ?)",
                (name, description, session['user_id'])
            )
            conn.commit()
            flash("Ecosystem Collaboration Room established.", "success")
            conn.close()
            return redirect(url_for('collaborate'))
        else:
            flash("Room name and description are required.", "error")

    rooms = conn.execute("SELECT * FROM collab_rooms ORDER BY id DESC").fetchall()
    conn.close()
    return render_template('collaborate.html', rooms=rooms)

# Collaboration Room Workspace (Chat + Kanban)
@app.route('/collaborate/room/<int:room_id>', methods=['GET', 'POST'])
def collab_room_workspace(room_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    room = conn.execute("SELECT * FROM collab_rooms WHERE id = ?", (room_id,)).fetchone()
    
    if not room:
        conn.close()
        flash("Collaboration room not found.", "error")
        return redirect(url_for('collaborate'))

    if request.method == 'POST':
        action = request.form.get('action')
        
        # Post dynamic chat message
        if action == 'post_chat':
            message = request.form.get('message', '').strip()
            if message:
                conn.execute(
                    "INSERT INTO collab_chat (room_id, user_id, author_name, message) VALUES (?, ?, ?, ?)",
                    (room_id, session['user_id'], session['user_name'], message)
                )
                conn.commit()
                
        # Add a new Kanban task
        elif action == 'add_task':
            title = request.form.get('title', '').strip()
            assigned_to = request.form.get('assigned_to', 'Unassigned').strip()
            if title:
                conn.execute(
                    "INSERT INTO collab_tasks (room_id, title, status, assigned_to) VALUES (?, ?, 'todo', ?)",
                    (room_id, title, assigned_to)
                )
                conn.commit()
                flash("Task added to Kanban Board.", "success")
            else:
                flash("Task title is required.", "error")
                
        conn.close()
        return redirect(url_for('collab_room_workspace', room_id=room_id))

    # Pull active data
    chat_logs = conn.execute("SELECT * FROM collab_chat WHERE room_id = ? ORDER BY id ASC", (room_id,)).fetchall()
    tasks = conn.execute("SELECT * FROM collab_tasks WHERE room_id = ?", (room_id,)).fetchall()
    
    todo_tasks = [t for t in tasks if t['status'] == 'todo']
    progress_tasks = [t for t in tasks if t['status'] == 'in_progress']
    done_tasks = [t for t in tasks if t['status'] == 'done']
    
    conn.close()
    return render_template(
        'room_workspace.html',
        room=room,
        chat_logs=chat_logs,
        todo=todo_tasks,
        in_progress=progress_tasks,
        done=done_tasks
    )

# Update Kanban Task Status
@app.route('/collaborate/room/<int:room_id>/task/<int:task_id>/update/<string:new_status>')
def update_task_status(room_id, task_id, new_status):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    if new_status in ['todo', 'in_progress', 'done']:
        conn = get_db_connection()
        conn.execute("UPDATE collab_tasks SET status = ? WHERE id = ? AND room_id = ?", (new_status, task_id, room_id))
        conn.commit()
        conn.close()
        flash("Task advanced.", "success")
        
    return redirect(url_for('collab_room_workspace', room_id=room_id))

# Mentors Matching
@app.route('/mentors', methods=['GET', 'POST'])
def mentors():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    mentors_list = conn.execute("SELECT * FROM mentors").fetchall()
    conn.close()

    if request.method == 'POST':
        mentor_name = request.form.get('mentor_name')
        date = request.form.get('date')
        time = request.form.get('time')
        reason = request.form.get('reason')
        
        flash(f"Quantum alignment match requested with {mentor_name} for {date} at {time}. Check email for secure link.", "success")
        return redirect(url_for('mentors'))

    return render_template('mentors.html', mentors=mentors_list)

# --- 100% PURE PYTHON/SVG: ANTI-GRAVITY SIMULATION LAB ---
@app.route('/simulation')
def simulation():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    # Retrieve parameters with smart defaults
    mass = float(request.args.get('mass', 5.0))
    field_intensity = float(request.args.get('intensity', 8.0))
    shielding = float(request.args.get('shielding', 0.5))
    frequency = float(request.args.get('frequency', 2.0))

    # --- PURE PYTHON PHYSICS SIMULATOR CORE ---
    # Equation details: Levitation position y(t) inside a magnetic stabilizing cavity
    # Force Gravity Fg = mass * 9.81
    # Restoring force acts like a spring with magnetic field strength
    # Damping depends on electromagnetic shielding coefficient.
    
    g = 9.81
    k = field_intensity * 30.0  # Spring constant multiplier
    c = shielding * 5.0       # Damping coefficient multiplier
    m = mass
    omega_sq = (k / m) - ((c / (2 * m)) ** 2) if m > 0 else 0
    omega = math.sqrt(max(0.01, omega_sq))
    damping = c / (2 * m) if m > 0 else 0.1

    # Generate 100 simulation data points (t from 0 to 10 seconds)
    time_points = []
    height_points = []
    
    # Starting conditions
    y_eq = 130 + (field_intensity * 10) - (mass * 8)  # Equilibrium floating altitude in pixels
    y_eq = max(30, min(240, y_eq)) # Clamped in boundaries
    amplitude = 70.0 # Initial displacement drops on activate

    for step in range(100):
        t = (step / 99.0) * 10.0 # Time from 0 to 10
        # Underdamped harmonic oscillator model
        height = y_eq + amplitude * math.exp(-damping * t) * math.cos(omega * t)
        
        # Critical crash threshold check
        if height < 15.0:
            height = 15.0 # Crashed onto magnets!

        time_points.append(t)
        height_points.append(height)

    # Determine structural stability status
    stability_status = "STABLE LEVITATION"
    status_class = "stable"
    
    # Calculate final behavior
    final_amplitude = amplitude * math.exp(-damping * 10.0)
    
    if height_points[-1] <= 15.1:
        stability_status = "CRITICAL CRASH: FIELD COLLAPSE"
        status_class = "crashed"
    elif field_intensity > 12.0 and mass <= 7.0 and shielding > 0.4:
        stability_status = "SUPERCONDUCTING FLUX PINNING (OPTIMAL)"
        status_class = "optimal"
    elif damping < 0.05 or final_amplitude > 25.0:
        stability_status = "UNSTABLE RESONANT OSCILLATION"
        status_class = "unstable"

    # Dynamic Capsule Offset (translation relative to centered levitation)
    # Renders how many pixels up/down the capsule floats
    capsule_y_pixel = int(140 - height_points[-1])
    
    # --- PYTHON GENERATES DYNAMIC INLINE SVG ---
    # Renders a high-end glowing space coordinate plot
    width = 600
    height = 250
    padding = 40
    
    # Build grid lines & axis values
    svg_grid = []
    # Horizontal grid lines
    for val in [50, 100, 150, 200]:
        svg_grid.append(f'<line x1="{padding}" y1="{val}" x2="{width-padding}" y2="{val}" stroke="rgba(255,255,255,0.06)" stroke-dasharray="3,3" />')
        svg_grid.append(f'<text x="{padding-8}" y="{val+4}" fill="rgba(255,255,255,0.3)" font-size="9" text-anchor="end">{250-val}m</text>')
    
    # Time marks
    for sec in range(11):
        x = padding + (sec / 10.0) * (width - 2 * padding)
        svg_grid.append(f'<line x1="{x}" y1="{padding}" x2="{x}" y2="{height-padding}" stroke="rgba(255,255,255,0.05)" />')
        if sec % 2 == 0:
            svg_grid.append(f'<text x="{x}" y="{height-padding+15}" fill="rgba(255,255,255,0.3)" font-size="9" text-anchor="middle">{sec}s</text>')

    # Convert coordinates to SVG path coordinates
    # Time maps to x, Height maps to y (SVG y is inverted, top is 0)
    svg_points = []
    for idx in range(100):
        t = time_points[idx]
        h = height_points[idx]
        
        # Scaling
        x_scaled = padding + (t / 10.0) * (width - 2 * padding)
        y_scaled = height - padding - (h / 250.0) * (height - 2 * padding)
        svg_points.append(f"{x_scaled},{y_scaled}")
        
    path_data = "M " + " L ".join(svg_points)
    
    # Draw glow filters and beautiful lines
    svg_graph = f"""
    <svg viewBox="0 0 {width} {height}" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
        <defs>
            <filter id="neonGlow" x="-20%" y="-20%" width="140%" height="140%">
                <feGaussianBlur stdDeviation="5" result="blur" />
                <feMerge>
                    <feMergeNode in="blur" />
                    <feMergeNode in="SourceGraphic" />
                </feMerge>
            </filter>
            <linearGradient id="curveGradient" x1="0%" y1="0%" x2="100%" y2="0%">
                <stop offset="0%" stop-color="#7f00ff" />
                <stop offset="100%" stop-color="#00f2fe" />
            </linearGradient>
        </defs>
        
        <!-- Grid Structure -->
        {"".join(svg_grid)}
        
        <!-- Axes lines -->
        <line x1="{padding}" y1="{height-padding}" x2="{width-padding}" y2="{height-padding}" stroke="rgba(255,255,255,0.2)" stroke-width="1.5" />
        <line x1="{padding}" y1="{padding}" x2="{padding}" y2="{height-padding}" stroke="rgba(255,255,255,0.2)" stroke-width="1.5" />
        
        <!-- Stability Path -->
        <path d="{path_data}" fill="none" stroke="url(#curveGradient)" stroke-width="2.5" filter="url(#neonGlow)" />
        
        <!-- Static labeling -->
        <text x="{width/2}" y="{padding-10}" fill="#00f2fe" font-size="11" font-weight="bold" text-anchor="middle" letter-spacing="1">CHAMBER EQUILIBRIUM TRAJECTORY</text>
    </svg>
    """

    return render_template(
        'simulation.html',
        mass=mass,
        intensity=field_intensity,
        shielding=shielding,
        frequency=frequency,
        status=stability_status,
        status_class=status_class,
        svg_graph=svg_graph,
        capsule_offset=capsule_y_pixel
    )

# Team Finder Portal
@app.route('/teams', methods=['GET', 'POST'])
def teams():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    current_user = conn.execute("SELECT * FROM users WHERE id = ?", (session['user_id'],)).fetchone()
    
    search_query = ""
    if request.method == 'POST':
        search_query = request.form.get('search', '').strip().lower()
        
    all_users = conn.execute("SELECT * FROM users WHERE id != ?", (session['user_id'],)).fetchall()
    
    matches = []
    user_skills = set([s.strip().lower() for s in (current_user['skills'] or "").split(',') if s.strip()])
    user_interests = set([i.strip().lower() for i in (current_user['interests'] or "").split(',') if i.strip()])

    for other in all_users:
        if search_query:
            if search_query not in (other['skills'] or "").lower() and search_query not in (other['role'] or "").lower() and search_query not in (other['university'] or "").lower():
                continue
                
        other_skills = set([s.strip().lower() for s in (other['skills'] or "").split(',') if s.strip()])
        other_interests = set([i.strip().lower() for i in (other['interests'] or "").split(',') if i.strip()])
        
        skill_inter = user_skills.intersection(other_skills)
        skill_union = user_skills.union(other_skills)
        skill_score = len(skill_inter) / len(skill_union) if skill_union else 0

        int_inter = user_interests.intersection(other_interests)
        int_union = user_interests.union(other_interests)
        int_score = len(int_inter) / len(int_union) if int_union else 0
        
        match_percentage = int((skill_score * 0.4 + int_score * 0.6) * 100)
        complementary = other_skills.difference(user_skills)
        match_percentage = min(99, match_percentage + len(complementary) * 10)
        if match_percentage == 0:
            match_percentage = random.randint(15, 35)
            
        matches.append({
            'user': other,
            'match_percent': match_percentage
        })
        
    matches = sorted(matches, key=lambda x: x['match_percent'], reverse=True)
    conn.close()
    return render_template('teams.html', matches=matches, search_query=search_query)

# Investor Connect Pitch Board
@app.route('/investors', methods=['GET', 'POST'])
def investors():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    investors_list = conn.execute("SELECT * FROM investors").fetchall()
    conn.close()

    if request.method == 'POST':
        pitch_deck = request.form.get('pitch_deck', '')
        
        if not pitch_deck:
            flash("Please provide a pitch deck summary.", "error")
        else:
            flash("Pitch successfully transmitted to the firm. You will be notified via Nexus relay if they are interested.", "success")
        
        return redirect(url_for('investors'))

    return render_template('investors.html', investors=investors_list)

# AI ATLAS Diagnostic Assistant
@app.route('/assistant', methods=['GET', 'POST'])
def assistant():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    response_text = None
    query = ""
    
    if request.method == 'POST':
        query = request.form.get('query', '').strip()
        category = request.form.get('category', 'general')
        
        if not query:
            flash("Please enter a diagnostic query.", "error")
        else:
            if 'levitation' in query.lower() or 'magnet' in query.lower():
                response_text = "DIAGNOSTIC (MAGNETICS): Ensure your Meissner effect boundary is maintained. Fluctuations in ambient temperature >77K can cause localized flux pinning leakage. Recommend checking coolant flow rate."
            elif 'propulsion' in query.lower() or 'warp' in query.lower():
                response_text = "DIAGNOSTIC (PROPULSION): Alcubierre metrics indicate structural stress at the forward vector. Verify your exotic matter distributor is delivering negative energy density symmetrically."
            else:
                response_text = "DIAGNOSTIC (GENERAL SYSTEM): Query processed. The Nexus knowledge base suggests cross-referencing your parameters with recent publications in the Research Hub. No critical anomalies detected."

    return render_template('assistant.html', response=response_text, query=query)

if __name__ == '__main__':
    # Automatically execute database startup validation
    from database import init_db
    init_db()
    
    app.run(debug=True)
