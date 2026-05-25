import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "database.db")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Enable foreign keys
    cursor.execute("PRAGMA foreign_keys = ON;")

    # 1. Users Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT DEFAULT 'Student Innovator',
        university TEXT DEFAULT 'Nexus Institute of Technology',
        skills TEXT,
        bio TEXT,
        interests TEXT,
        reputation INTEGER DEFAULT 10
    );
    """)

    # 2. Ideas Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS ideas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        author_name TEXT,
        title TEXT NOT NULL,
        description TEXT NOT NULL,
        category TEXT NOT NULL,
        upvotes INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
    );
    """)

    # 3. Research Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS research (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        author TEXT NOT NULL,
        abstract TEXT NOT NULL,
        tags TEXT,
        url TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 4. Forum Threads
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS forum_threads (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        author_name TEXT NOT NULL,
        title TEXT NOT NULL,
        content TEXT NOT NULL,
        category TEXT NOT NULL,
        replies_count INTEGER DEFAULT 0,
        likes INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
    );
    """)

    # 5. Forum Replies
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS forum_replies (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        thread_id INTEGER,
        user_id INTEGER,
        author_name TEXT NOT NULL,
        content TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (thread_id) REFERENCES forum_threads(id) ON DELETE CASCADE,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
    );
    """)

    # 6. Mentors
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS mentors (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        expertise TEXT NOT NULL,
        bio TEXT NOT NULL,
        email TEXT NOT NULL,
        avatar TEXT NOT NULL
    );
    """)

    # 7. Hackathons
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS hackathons (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        description TEXT NOT NULL,
        date TEXT NOT NULL,
        prize_pool TEXT NOT NULL,
        status TEXT NOT NULL
    );
    """)

    # 8. Collaboration Rooms
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS collab_rooms (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        description TEXT NOT NULL,
        creator_id INTEGER,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (creator_id) REFERENCES users(id) ON DELETE SET NULL
    );
    """)

    # 9. Collaboration Chat Logs
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS collab_chat (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        room_id INTEGER,
        user_id INTEGER,
        author_name TEXT NOT NULL,
        message TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (room_id) REFERENCES collab_rooms(id) ON DELETE CASCADE,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
    );
    """)

    # 10. Collaboration Tasks (Kanban)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS collab_tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        room_id INTEGER,
        title TEXT NOT NULL,
        status TEXT DEFAULT 'todo', -- 'todo', 'in_progress', 'done'
        assigned_to TEXT DEFAULT 'Unassigned',
        FOREIGN KEY (room_id) REFERENCES collab_rooms(id) ON DELETE CASCADE
    );
    """)

    # 11. Investors
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS investors (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        firm TEXT NOT NULL,
        focus TEXT NOT NULL,
        stage TEXT NOT NULL,
        min_funding TEXT NOT NULL,
        email TEXT NOT NULL,
        avatar TEXT NOT NULL
    );
    """)

    conn.commit()

    # --- SEED DATA ---
    
    # Check if users are seeded or schemas modified
    cursor.execute("SELECT COUNT(*) FROM users")
    if cursor.fetchone()[0] == 0:
        print("Seeding database with premium records...")

        # Users (Updated with University)
        users_data = [
            ("Dr. Helen Vance", "helen@nexus.edu", "password123", "Faculty Mentor", "Nexus Institute of Technology", "Quantum Electrodynamics, Warp Theory, Superconductors", "Former NASA researcher focusing on space-time metrics and dynamic propulsion shielding.", "Propulsion, Warp Drive, Magnetism", 150),
            ("Alice Sterling", "alice@nexus.edu", "password123", "Quantum Theorist", "MIT Quantum Labs", "Mathematics, Electromagnetism, Quantum Fields", "Undergraduate researcher plotting superconductor levitation vectors.", "Levitation, Quantum Mechanics, Aerospace", 42),
            ("Bob Stark", "bob@nexus.edu", "password123", "Aerospace Engineer", "Stanford Aerospace", "Solidworks, CAD, Propulsion, Gas Dynamics", "Builder of drone levitation rigs and high-velocity magnetic suspension chambers.", "Aerospace, Propulsion, Levitation", 28),
            ("Clara Oswald", "clara@nexus.edu", "password123", "AI Systems Coder", "Caltech Propulsion", "Python, TensorFlow, Deep Learning, Controls", "Creating AI controllers to stabilize anti-gravity feedback loops.", "Space Mobility, AI Controls, Magnetism", 35)
        ]
        cursor.executemany("INSERT INTO users (name, email, password, role, university, skills, bio, interests, reputation) VALUES (?,?,?,?,?,?,?,?,?)", users_data)

        # Ideas
        ideas_data = [
            (2, "Alice Sterling", "Quantum Levitation Transport Rail", "A high-speed transit concept utilizing high-temperature superconductors cooled by closed-loop nitrogen systems to levitate multi-ton passenger pods over urban grids with zero friction.", "Magnetic Levitation", 24),
            (3, "Bob Stark", "Diamagnetic Orbital Shielding", "Dynamic shielding system designed to generate high-intensity magnetic repelling forces to prevent hypervelocity space debris from impacting small lunar spacecraft.", "Space Mobility", 15),
            (4, "Clara Oswald", "AI-Managed Anti-Gravity Stabilizers", "A machine learning controller that reads fluctuations in electrostatic shielding chambers and makes sub-millisecond throttle adjustments to keep experimental crafts stabilized in unstable orbits.", "Aerospace Innovation", 31)
        ]
        cursor.executemany("INSERT INTO ideas (user_id, author_name, title, description, category, upvotes) VALUES (?,?,?,?,?,?)", ideas_data)

        # Research (NASA Inspired Seeds)
        research_data = [
            ("On the Stability of Bismuth-Based Electrostatic Levitation Arrays", "A. Sterling, H. Vance", "This paper introduces a multi-axis array layout using pure Bismuth elements. We analyze structural stability limits under varying gravity loads and demonstrate a passive damping coefficient of 0.85.", "Levitation, Magnetism", "#"),
            ("Warp-Field Metrics in Curved Spacetime Invariant Gravity", "Dr. H. Vance", "A theoretical exploration of Alcubierre metrics under low energy densities. We detail the quantum mechanical boundary constraints needed to prevent coordinate breakdown during sub-light warping.", "Warp Drive, Propulsion", "#"),
            ("Autonomous Space Cargo Mobility using Diamagnetic Suspension Systems", "B. Stark, C. Oswald", "We present a functional model for sorting lunar cargo in vacuum chambers. Leveraging passive diamagnetic guidance, the carrier operates at speeds up to 12m/s with zero lubricant.", "Space Mobility, Aerospace", "#"),
            ("NASA Glenn: Electrostatic Levitation of Metallic Alloys in Microgravity", "NASA Glenn Research Center", "A diagnostic summary on holding molten reactive alloys containerless inside deep vacuum chambers using high-frequency feedback loops. Analyzes cooling boundary rates under electrostatic shields.", "Levitation, Superconductors", "#"),
            ("NASA Marshall: Superconducting Diamagnetic Shielding for Lunar Spacecraft", "NASA Marshall Space Flight Center", "An evaluation of lightweight superconducting blankets designed to repel lunar dust and micro-meteoroids during launch and orbital transit via intense dynamic electromagnetic barriers.", "Propulsion, Aerospace", "#")
        ]
        cursor.executemany("INSERT INTO research (title, author, abstract, tags, url) VALUES (?,?,?,?,?)", research_data)

        # Forum Threads
        forum_threads = [
            (2, "Alice Sterling", "Why does liquid nitrogen cooling break levitation symmetry?", "I'm running a YBCO superconductor ring test, and I keep getting a slight drift along the Y-axis. Has anyone experienced field pinning leakage when nitrogen vaporizes?", "Levitation Tech", 2, 8),
            (3, "Bob Stark", "Safety protocols for high-intensity magnetic inductors", "Working with 3 Tesla electromagnets in our lab today. Just a reminder to clear all iron-bearing tools. We had a wrench accelerate to 80 km/h into the housing!", "Aerospace Designs", 1, 14),
            (1, "Dr. Helen Vance", "Quantum Propulsors: Fact vs Fiction", "Let's discuss the actual math behind vacuum fluctuations. Can we realistically harness virtual particle momentum, or are we just measuring experimental noise?", "Warp Propulsion", 0, 22)
        ]
        cursor.executemany("INSERT INTO forum_threads (user_id, author_name, title, content, category, replies_count, likes) VALUES (?,?,?,?,?,?,?)", forum_threads)

        # Forum Replies
        forum_replies = [
            (1, 4, "Clara Oswald", "Yes! The vapor barrier causes micro-temperature fluctuations, leading to minor flux slipping. Try sealing your puck in an aerogel shell to isolate thermal currents."),
            (1, 1, "Dr. Helen Vance", "Excellent suggestion, Clara. A vacuum-sealed casing also limits the condensation frosting which offsets the center of mass."),
            (2, 2, "Alice Sterling", "Whoa, Bob! Glad you are safe. That could have cracked the vacuum seal. Let's install automated proximity alerts.")
        ]
        cursor.executemany("INSERT INTO forum_replies (thread_id, user_id, author_name, content) VALUES (?,?,?,?)", forum_replies)

        # Mentors
        mentors_data = [
            ("Dr. Helen Vance", "Quantum Electrodynamics & Warp Metrics", "30+ years in propulsion physics. Leads the AntiGravity Space lab at Nexus.", "helen@nexus.edu", "mentor_helen.png"),
            ("Prof. Marcus Vance", "Superconducting Crystals & Cryogenics", "Specializes in high-temperature superconductor synthesis and crystal orientation.", "marcus@nexus.edu", "mentor_marcus.png"),
            ("Sara Jenkins", "Aerospace Systems & Robotics Controls", "Ex-ESA senior systems architect focusing on autonomous orbit alignment and landing gear levitation.", "sara@nexus.edu", "mentor_sara.png")
        ]
        cursor.executemany("INSERT INTO mentors (name, expertise, bio, email, avatar) VALUES (?,?,?,?,?)", mentors_data)

        # Hackathons
        hackathons_data = [
            ("Anti-Gravity Grand Prix", "Design and model a stable magnetic levitation vehicle capable of traversing a dynamic 3D coil circuit. Prizes for energy efficiency and stabilization.", "2026-07-15", "$25,000 + Venture Backing", "Active"),
            ("Space-Bound Startup Sprint", "Pitch and prototype a business framework targeting orbital cargo logistics, asteroid harvesting, or gravitational shielding systems.", "2026-08-01", "$50,000 Seed Funding", "Upcoming"),
            ("Magnetic Levitation Hackathon", "A 48-hour intense code/hardware sprint to optimize levitation coils under high payload volatility.", "2026-05-10", "$10,000 Cash Prize", "Completed")
        ]
        cursor.executemany("INSERT INTO hackathons (title, description, date, prize_pool, status) VALUES (?,?,?,?,?)", hackathons_data)

        # Collab Rooms
        rooms_data = [
            ("Project Levitron", "Building a small-scale magnetic levitation craft for the Anti-Gravity Grand Prix.", 2),
            ("Warp-Drive Invariance Studies", "Simulating spacetime curvature metrics and thermal dynamics under vacuum conditions.", 1)
        ]
        cursor.executemany("INSERT INTO collab_rooms (name, description, creator_id) VALUES (?,?,?)", rooms_data)

        # Collab Chat Logs
        chat_data = [
            (1, 2, "Alice Sterling", "Welcome to Project Levitron! Let's divide tasks for the Grand Prix setup."),
            (1, 3, "Bob Stark", "I can build the electromagnet harness. We need a solid CAD design first."),
            (1, 4, "Clara Oswald", "I will get started on the AI stabilizer math. Python will solve our control loops!")
        ]
        cursor.executemany("INSERT INTO collab_chat (room_id, user_id, author_name, message) VALUES (?,?,?,?)", chat_data)

        # Collab Tasks (Kanban)
        tasks_data = [
            (1, "Create CAD model of levitation carriage", "in_progress", "Bob Stark"),
            (1, "Derive stability feedback equations", "todo", "Clara Oswald"),
            (1, "Purchase superconducting puck and liquid nitrogen flask", "done", "Alice Sterling"),
            (2, "Calculate vacuum energy density integrals", "todo", "Dr. Helen Vance")
        ]
        cursor.executemany("INSERT INTO collab_tasks (room_id, title, status, assigned_to) VALUES (?,?,?,?)", tasks_data)

        # Investors Data
        investors_data = [
            ("Elon Musketeer", "Apex Space Ventures", "Space Mobility, Hyperloop & Heavy Payload Propulsion", "Pre-Seed & Seed", "$100,000 - $500,000", "elon@apexspace.com", "avatar_elon.png"),
            ("Dr. Elizabeth Brand", "Gargantua Capital", "Quantum Levitation, Relativistic Shielding & Deep Tech", "Seed & Series A", "$250,000 - $1,500,000", "brand@gargantuacap.com", "avatar_brand.png"),
            ("Nova Capital", "Alcubierre Angel Fund", "Futuristic Aerospace Innovation & Superconductors", "Pre-Seed & Angel", "$50,000 - $200,000", "nova@alcubierre.io", "avatar_nova.png")
        ]
        cursor.executemany("INSERT INTO investors (name, firm, focus, stage, min_funding, email, avatar) VALUES (?,?,?,?,?,?,?)", investors_data)

        conn.commit()
        print("Database populated successfully.")

    conn.close()

if __name__ == "__main__":
    init_db()
