from datetime import datetime
from flask import Flask, jsonify, redirect, render_template, request, session, url_for

app = Flask(__name__)
app.secret_key = "smvec-ece-career-portal-secret-key"

# Role metadata matching the frontend architecture
ROLE_CONFIGS = {
    "student": {
        "roleTitle": "B.Tech ECE • Student Portal",
        "dashboard_url": "/dashboard/student",
    },
    "faculty": {
        "roleTitle": "Assistant Professor • Dept. of ECE",
        "dashboard_url": "/dashboard/faculty",
    },
    "placement": {
        "roleTitle": "ECE Placement Coordinator",
        "dashboard_url": "/dashboard/placement",
    },
    "hod": {
        "roleTitle": "Head of Department • ECE",
        "dashboard_url": "/dashboard/hod",
    },
    "admin": {
        "roleTitle": "Portal System Administrator",
        "dashboard_url": "/dashboard/admin",
    },
}

MODULE_DETAILS = {
    "profile-resume": ("Profile & Resume", "Batch, Skills, Academic Projects & Verified Portfolio"),
    "cgpa-academics": ("CGPA & Academics", "Semester-wise SGPA Trend, Arrear History & Verification"),
    "online-assessments": ("Online Assessments", "Core ECE Technical Tests, VLSI/Embedded & Aptitude"),
    "placement-drives": ("Placement Drives", "Company Eligibility, Registration, Offers & LPA Analytics"),
    "gate-ece-prep": ("GATE ECE Prep", "GATE Syllabus Tracker, PYQs & Full-Length Mock Tests"),
    "ece-lms-hub": ("ECE LMS Hub", "Lecture Notes, Circuit Simulation Files & Lab Quizzes"),
}


@app.route("/", methods=["GET"])
def home():
    """Renders the main SMVEC ECE Login Portal."""
    return render_template("index.html", user=session.get("user"))


@app.route("/api/login", methods=["POST"])
def api_login():
    """Handles login submission, prints payload to terminal, and creates session."""
    data = request.get_json(silent=True) or request.form.to_dict()

    role = (data.get("role") or "student").strip().lower()
    user_id = (data.get("userId") or "").strip()
    password = (data.get("password") or "").strip()

    # Print submitted login data to console
    print("\n" + "=" * 55)
    print(f"[SMVEC ECE PORTAL] LOGIN ATTEMPT @ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  Role     : {role.upper()}")
    print(f"  User ID  : {user_id}")
    print(f"  Password : {password}")
    print("=" * 55 + "\n")

    if role not in ROLE_CONFIGS:
        return jsonify({"success": False, "message": "Invalid portal role selected."}), 400

    if not user_id:
        return jsonify({"success": False, "message": "Please enter your Register Number or Official ID."}), 400

    if len(password) < 4:
        return jsonify({"success": False, "message": "Password must be at least 4 characters long."}), 400

    role_info = ROLE_CONFIGS[role]
    session["user"] = {
        "userId": user_id.upper(),
        "role": role,
        "roleTitle": role_info["roleTitle"],
    }

    return jsonify({
        "success": True,
        "message": "Authentication successful.",
        "user": session["user"],
        "redirectUrl": role_info["dashboard_url"],
    }), 200


@app.route("/api/recover", methods=["POST"])
def api_recover():
    """Handles Forgot Password recovery submission and prints payload to terminal."""
    data = request.get_json(silent=True) or request.form.to_dict()
    recovery_id = (data.get("recoveryId") or "").strip()
    role = (data.get("role") or "student").strip().lower()

    print("\n" + "=" * 55)
    print(f"[SMVEC ECE PORTAL] PASSWORD RECOVERY REQUEST @ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  Role        : {role.upper()}")
    print(f"  Recovery ID : {recovery_id}")
    print("=" * 55 + "\n")

    if not recovery_id:
        return jsonify({"success": False, "message": "Please enter your Register Number or Official SMVEC Email."}), 400

    return jsonify({
        "success": True,
        "message": f'Password reset link sent to the registered SMVEC address for "{recovery_id}".',
    }), 200


@app.route("/api/session", methods=["GET"])
def api_session():
    """Returns current session state so page refreshes stay authenticated."""
    user = session.get("user")
    if not user:
        return jsonify({"authenticated": False}), 200
    return jsonify({"authenticated": True, "user": user}), 200


@app.route("/api/logout", methods=["POST"])
def api_logout():
    """Clears the active user session."""
    user = session.pop("user", None)
    print(f"[SMVEC ECE PORTAL] USER SIGNED OUT: {user['userId'] if user else 'Unknown'}")
    return jsonify({"success": True, "redirectUrl": url_for("home")}), 200


@app.route("/dashboard/<role>", methods=["GET"])
def role_dashboard(role):
    """Role-specific navigation endpoint."""
    user = session.get("user")
    if not user:
        return redirect(url_for("home"))
    return render_template("index.html", user=user)


@app.route("/module/<module_slug>", methods=["GET"])
def module_view(module_slug):
    """Provides working navigation for each ECE portal module card."""
    user = session.get("user")
    if not user:
        return redirect(url_for("home"))

    title, description = MODULE_DETAILS.get(
        module_slug, ("ECE Portal Module", "Department of Electronics and Communication Engineering")
    )
    print(f"[SMVEC ECE PORTAL] NAVIGATION -> {user['userId']} opened '{title}' (/module/{module_slug})")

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
        <div class="p-4 rounded-2xl bg-amber-50 border border-amber-200 text-xs text-[#09193A] font-medium mb-6">
          Module route <code class="font-bold">/module/{module_slug}</code> is active and synced with the Flask session.
        </div>
        <a href="/dashboard/{user['role']}" class="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-[#09193A] text-white text-sm font-bold hover:bg-[#162E7A] transition">
          ← Back to Portal Modules
        </a>
      </div>
    </body>
    </html>
    """


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)