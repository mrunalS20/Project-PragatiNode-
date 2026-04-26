import sqlite3
from flask import Flask, render_template, request, redirect, url_for, flash, session

app = Flask(__name__)
app.secret_key = 'publicnode_luxe_2026'

# --- DATABASE SETUP ---
def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    # Updated to ensure a 'users' table exists for the forgot password feature
    conn.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    ''')
    conn.execute('''
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            citizen_id TEXT NOT NULL,
            application_type TEXT NOT NULL,
            status TEXT DEFAULT 'Processing...'
        )
    ''')
    conn.commit()
    conn.close()

# Scheme Config
SCHEMES = [
    ('Old Age Pension', 'fa-person-cane', 'primary', 'old_age_pension'),
    ('Farmer Subsidy', 'fa-seedling', 'success', 'farmer_subsidy'),
    ('Health Support', 'fa-hospital-user', 'danger', 'health_support'),
    ('Education Grant', 'fa-user-graduate', 'info', 'education_grant'),
    ('Housing Grant', 'fa-house-chimney', 'warning', 'housing_grant'),
    ('Business Loan', 'fa-briefcase', 'secondary', 'business_loan'),
    ('Skill Training', 'fa-tools', 'light', 'skill_training'),
    ('Clean Water', 'fa-faucet-dotted', 'primary', 'clean_water'),
    ('Solar Subsidy', 'fa-solar-panel', 'warning', 'solar_subsidy'),
    ('Disability Aid', 'fa-wheelchair', 'info', 'disability_aid'),
    ('Women Startup', 'fa-female', 'danger', 'woman_startup'),
    ('Rural Power', 'fa-lightbulb', 'success', 'rural_power')
]

# --- MAIN ROUTES ---

@app.route('/')
def index():
    return render_template('home.html')

# --- CITIZEN SECTION ---

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        session['username'] = request.form.get('username')
        session['role'] = 'citizen'
        return redirect(url_for('citizen_dashboard'))
    return render_template('citizen/login.html')

# --- FORGOT PASSWORD FLOW ---

# --- FORGOT PASSWORD: STEP 1 (Identity) ---
@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        mobile = request.form.get('mobile')
        email = request.form.get('email')

        # Logic: In a real app, you'd check if 'mobile' exists in your DB here
        # For now, we save the target to the session to 'remember' it
        session['recovery_target'] = mobile if mobile else email
        session['recovery_step'] = 'verify' # Security check
        
        flash(f"Secure OTP sent to {session['recovery_target']}", "info")
        return redirect(url_for('verify_otp'))
        
    return render_template('citizen/forgot_password.html')

# --- FORGOT PASSWORD: STEP 2 (Verify OTP) ---
@app.route('/verify-otp', methods=['GET', 'POST'])
def verify_otp():
    # Security: Prevent skipping to this page
    if session.get('recovery_step') != 'verify':
        return redirect(url_for('forgot_password'))
        
    if request.method == 'POST':
        user_otp = request.form.get('otp')
        
        # We use '123456' as our simulated system OTP
        if user_otp == '123456':
            session['recovery_step'] = 'reset' # Move to next security level
            return redirect(url_for('reset_password'))
        else:
            flash("Invalid OTP token. Please check your mobile node.", "danger")
            
    return render_template('citizen/verify_otp.html')

# --- FORGOT PASSWORD: STEP 3 (Reset Password) ---
@app.route('/reset-password', methods=['GET', 'POST'])
def reset_password():
    # Security: Prevent skipping to this page
    if session.get('recovery_step') != 'reset':
        return redirect(url_for('forgot_password'))

    if request.method == 'POST':
        new_pw = request.form.get('password')
        confirm_pw = request.form.get('confirm_password')

        if new_pw == confirm_pw:
            # Clear recovery session data
            session.pop('recovery_target', None)
            session.pop('recovery_step', None)
            
            flash("Terminal Access Keys Updated. Please login.", "success")
            return redirect(url_for('login'))
        else:
            flash("Passwords do not match.", "danger")
            
    return render_template('citizen/reset_password.html')
    
# --- CITIZEN DASHBOARD & APPLY ---

@app.route('/citizen/dashboard')
def citizen_dashboard():
    if 'username' not in session or session.get('role') != 'citizen':
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    user_apps = conn.execute('SELECT * FROM applications WHERE citizen_id = ? ORDER BY id DESC', 
                               (session['username'],)).fetchall()
    conn.close()
    return render_template('citizen/dashboard.html', schemes=SCHEMES, applications=user_apps)

@app.route('/citizen/<path:scheme_slug>')
def view_scheme(scheme_slug):
    if 'username' not in session: 
        return redirect(url_for('login'))
    return render_template(f'citizen/{scheme_slug}.html')

@app.route('/citizen/apply', methods=['GET', 'POST'])
def apply_scheme():
    if 'username' not in session: 
        return redirect(url_for('login'))
    
    pre_selected = request.args.get('scheme', '')
    
    if request.method == 'POST':
        scheme_name = request.form.get('scheme_name')
        citizen_id = session['username']
        
        conn = get_db_connection()
        conn.execute('INSERT INTO applications (citizen_id, application_type) VALUES (?, ?)', 
                     (citizen_id, scheme_name))
        conn.commit()
        conn.close()
        
        flash(f"Application for {scheme_name} successfully filed. ✨", "success")
        return redirect(url_for('citizen_dashboard'))
        
    return render_template('citizen/apply_scheme.html', 
                            pre_selected=pre_selected, 
                            schemes=SCHEMES)

# --- OFFICER SECTION ---

@app.route('/officer/login', methods=['GET', 'POST'])
def officer_login():
    if request.method == 'POST':
        session['username'] = request.form.get('username')
        session['role'] = 'officer'
        return redirect(url_for('officer_dashboard'))
    return render_template('officer/login.html')

@app.route('/officer/dashboard')
def officer_dashboard():
    if 'username' not in session or session.get('role') != 'officer':
        return redirect(url_for('officer_login'))
    
    conn = get_db_connection()
    all_apps = conn.execute('SELECT * FROM applications ORDER BY id DESC').fetchall()
    conn.close()
    return render_template('officer/dashboard.html', applications=all_apps)

@app.route('/officer/verify/<int:app_id>')
def verify_application(app_id):
    if 'username' not in session or session.get('role') != 'officer':
        return redirect(url_for('officer_login'))
        
    conn = get_db_connection()
    application = conn.execute('SELECT * FROM applications WHERE id = ?', (app_id,)).fetchone()
    conn.close()
    
    if not application:
        flash("Application not found.", "danger")
        return redirect(url_for('officer_dashboard'))
        
    return render_template('officer/verify_applications.html', app=application)

@app.route('/officer/update_status/<int:app_id>', methods=['POST'])
def update_status(app_id):
    if 'username' not in session or session.get('role') != 'officer':
        return redirect(url_for('officer_login'))
    
    new_status = request.form.get('status')
    
    conn = get_db_connection()
    conn.execute('UPDATE applications SET status = ? WHERE id = ?', (new_status, app_id))
    conn.commit()
    conn.close()
    
    flash(f"Filing #{app_id + 1000} updated to: {new_status}.", "info")
    return redirect(url_for('officer_dashboard'))

# --- LOGOUT ---

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True)