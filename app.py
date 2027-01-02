# Import built-in datetime to log when users submit forms
from datetime import datetime

# Import Flask tools for rendering pages, reading requests, managing sessions, and returning JSON
from flask import Flask, jsonify, redirect, render_template, request, session, url_for

# Create the Flask web application instance
app = Flask(__name__)

# Secret key required by Flask to securely sign user session cookies
app.secret_key = "smvec-ece-portal-secret"

# Dictionary mapping each portal role to its display title and dashboard URL
ROLES = {
    "student": {
        "title": "B.Tech ECE • Student Portal",
        "dashboard": "/dashboard/student",
    },
    "faculty": {
        "title": "Assistant Professor • Dept. of ECE",
        "dashboard": "/dashboard/faculty",
    },
    "placement": {
        "title": "ECE Placement Coordinator",
        "dashboard": "/dashboard/placement",
    },
    "hod": {
        "title": "Head of Department • ECE",
        "dashboard": "/dashboard/hod",
    },
    "admin": {
        "title": "Portal System Administrator",
        "dashboard": "/dashboard/admin",
    },
}

# Dictionary mapping each module URL slug to its page title and description
MODULES = {
    "profile-resume": ("Profile & Resume", "Batch, Skills, Academic Projects & Verified Portfolio"),
    "cgpa-academics": ("CGPA & Academics", "Semester-wise SGPA Trend, Arrear History & Verification"),
    "online-assessments": ("Online Assessments", "Core ECE Technical Tests, VLSI/Embedded & Aptitude"),
    "placement-drives": ("Placement Drives", "Company Eligibility, Registration, Offers & LPA Analytics"),
    "gate-ece-prep": ("GATE ECE Prep", "GATE Syllabus Tracker, PYQs & Full-Length Mock Tests"),
    "ece-lms-hub": ("ECE LMS Hub", "Lecture Notes, Circuit Simulation Files & Lab Quizzes"),
}


# Route 1: Home / Login Page
@app.route("/", methods=["GET"])
def login_page():
    # Render LOGIN.html and pass the currently logged-in user (or None if logged out)
    return render_template("LOGIN.html", user=session.get("user"))

@app.route("/api/placement", methods=["GET","POST"])
def placement():
    # Render LOGIN.html and pass the currently logged-in user (or None if logged out)
    return render_template("Temp/PLACEMENT_TEST.html", user=session.get("user"))


#---
#---
#Placement and test routes
#---
#---
@app.route('/api/bulletins', methods=['POST'])
def create_bulletin():
    data = request.get_json(silent=True) or {}
    print("\n" + "=" * 60)
    print("[PAGE 1 - EXECUTIVE DASHBOARD] NEW BULLETIN SUBMITTED")
    print("=" * 60)
    print(f"Bulletin Category : {data.get('tag')}")
    print(f"Announcement Text : {data.get('text')}")
    print("=" * 60 + "\n")

    return jsonify({"success": True, "message": "Bulletin received by Flask API"}), 200


#----------placement and test routes ends----------

@app.route("/api/recover", methods=["GET","POST"])
def mail_recovery():
    data = request.get_json(silent=True) or {}
    resetMail = data.get("recoverId","").strip().lower()
    print(resetMail)
    return render_template("Temp/RECOVER.html")


@app.route("/loggedIn", methods=["GET","POST"])
def LoggedIn():
    return render_template("Temp/LOGGEDIN.html")


@app.route("/api/profile", methods=["GET","POST"])
def student_profile():
    # Render LOGIN.html and pass the currently logged-in user (or None if logged out)
    return render_template("Temp/STAFF_1.html")


# Route 2: Login API Endpoint (receives JSON data from the login form)
@app.route("/api/login", methods=["POST"])
def login_api():
    # Parse incoming JSON payload from the browser
    data = request.get_json(silent=True) or {}

    # Extract and clean role, userId, and password fields
    role = data.get("role", "student").strip().lower()
    user_id = data.get("userId", "").strip()
    password = data.get("password", "").strip()

    # Print the submitted login details clearly in the Python terminal
    print("\n--- NEW LOGIN SUBMISSION ---")
    print("Time     :", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    print("Role     :", role.upper())
    print("User ID  :", user_id)
    print("Password :", password)
    print("----------------------------\n")

    # Validate that the selected role exists
    if role not in ROLES:
        return jsonify({"success": False, "message": "Invalid portal role selected."}), 400

    # Validate that the user ID is not empty
    if not user_id:
        return jsonify({"success": False, "message": "Please enter your Register Number or Official ID."}), 400

    # Validate minimum password length
    if len(password) < 4:
        return jsonify({"success": False, "message": "Password must be at least 4 characters."}), 400

    # Save authenticated user details inside the Flask session
    session["user"] = {
        "userId": user_id.upper(),
        "role": role,
        "roleTitle": ROLES[role]["title"],
    }

    # Send a success response back to JavaScript with the target dashboard URL
    return jsonify({
        "success": True,
        "user": session["user"],
        "redirectUrl": ROLES[role]["dashboard"],
    })

# Route 4: Logout API Endpoint
@app.route("/api/logout", methods=["POST"])
def logout_api():
    # Remove user data from the session
    # logged_out_user = session.pop("user", None)
    # print("USER LOGGED OUT:", logged_out_user["userId"] if logged_out_user else "Guest")

    # # Tell JavaScript to navigate back to the home login URL
    # return jsonify({"success": True, "redirectUrl": url_for("login_page")})
    return render_template("LOGIN.html")


# Route 5: Role-Specific Dashboard URL (e.g., /dashboard/student)
@app.route("/dashboard/<role>", methods=["GET"])
def dashboard_page(role):
    # Redirect back to login page if no user is logged in
    if "user" not in session:
        return redirect(url_for("login_page"))

    # Render LOGIN.html with active session user so the dashboard card stays visible on refresh
    return render_template("LOGIN.html", user=session["user"])


# Route 6: Individual Portal Module Pages (e.g., /module/profile-resume)
@app.route("/module/<module_name>", methods=["GET"])
def module_page(module_name):
    # Protect module pages from unauthenticated visitors
    user = session.get("user")
    if not user:
        return redirect(url_for("login_page"))

    # Look up module title and description
    title, description = MODULES.get(module_name, ("ECE Module", "Department of ECE"))
    print(f"NAVIGATION: {user['userId']} opened {title} (/module/{module_name})")

    # Return a clean, styled module page with a working Back button
    return f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
      <meta charset="UTF-8" />
      <meta name="viewport" content="width=device-width, initial-scale=1.0" />
      <title>{title} | SMVEC ECE</title>
      <script src="https://cdn.tailwindcss.com"></script>
    </head>
    <body class="min-h-screen bg-[#FEF7DC] flex items-center justify-center p-6 font-sans text-slate-800">
      <div class="max-w-lg w-full rounded-3xl bg-[#FFFDF5] border-2 border-[#F8BE14] shadow-xl p-8">
        <div class="flex items-center justify-between border-b border-amber-200 pb-4 mb-5">
          <div>
            <span class="text-xs font-bold uppercase tracking-wider text-amber-600">{user['roleTitle']}</span>
            <h1 class="text-2xl font-extrabold text-[#09193A] mt-0.5">{title}</h1>
          </div>
          <span class="px-3 py-1 rounded-full bg-[#09193A] text-[#F8BE14] text-xs font-bold">{user['userId']}</span>
        </div>
        <p class="text-sm text-slate-600 leading-relaxed mb-6">{description}</p>
        <a href="/dashboard/{user['role']}" class="inline-block px-5 py-2.5 rounded-xl bg-[#09193A] text-white text-sm font-bold hover:bg-[#162E7A] transition">
          ← Back to Portal Modules
        </a>
      </div>
    </body>
    </html>
    """


# Start the Flask development server
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)


'''

# Route 3: Forgot Password Recovery API Endpoint

@app.route("/api/recover", methods=["POST"])
def recover_api():
    # Parse incoming JSON payload
    data = request.get_json(silent=True) or {}
    role = data.get("role", "student").strip().lower()
    recovery_id = data.get("recoveryId", "").strip()

    # Print the password recovery request in the Python terminal
    print("\n--- PASSWORD RECOVERY REQUEST ---")
    print("Time        :", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    print("Role        :", role.upper())
    print("Recovery ID :", recovery_id)
    print("---------------------------------\n")

    # Check if the recovery input is empty
    if not recovery_id:
        return jsonify({"success": False, "message": "Please enter your Register Number or Email."}), 400

    # Return confirmation message to JavaScript
    return jsonify({
        "success": True,
        "message": f'Password reset link sent to the registered SMVEC address for "{recovery_id}".',
    })


'''