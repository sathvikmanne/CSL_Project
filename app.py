from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.secret_key = "abc123"

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# ---------------- USER MODEL ---------------- #
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)

# ---------------- TASK MODEL ---------------- #
class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    task_name = db.Column(db.String(200))
    status = db.Column(db.String(50))
    assignee = db.Column(db.String(100))
    due_date = db.Column(db.String(50))
    priority = db.Column(db.String(50))
    task_type = db.Column(db.String(50))
    description = db.Column(db.String(300))
    user_name = db.Column(db.String(100))  # only the user’s name


# ---------------- INDEX PAGE (LOGIN) ---------------- #
@app.route('/')
def index():
    return render_template("index.html")


# ---------------- LOGIN LOGIC ---------------- #
@app.route('/login', methods=['POST'])
def login():
    name = request.form['Name']
    password = request.form['Password']

    user = User.query.filter_by(name=name, password=password).first()

    if user:
        session['name'] = name
        return redirect(url_for('home'))
    else:
        return "Invalid Credentials"


# ---------------- REGISTER PAGE + LOGIC ---------------- #
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['Name']
        password = request.form['Password']
        confirm = request.form['Confirm_Password']

        if password != confirm:
            return "Passwords do not match"

        if User.query.filter_by(name=name).first():
            return "User already exists"

        user = User(name=name, password=password)
        db.session.add(user)
        db.session.commit()

        return redirect(url_for('index'))

    # GET request → show register page
    return render_template("register.html")


# ---------------- HOME PAGE ---------------- #
@app.route('/home')
def home():
    if 'name' not in session:
        return redirect(url_for('index'))
    return render_template("home_page.html")


# ---------------- TO-DO LIST PAGE ---------------- #
@app.route('/todo')
def todo():
    if 'name' not in session:
        return redirect(url_for('index'))

    user_name = session['name']
    tasks = Task.query.filter_by(user_name=user_name).all()
    return render_template("To-Do-List.html", tasks=tasks)


# ---------------- ADD TASK ---------------- #
@app.route("/add_task", methods=["POST"])
def add_task():
    if 'name' not in session:
        return redirect(url_for('index'))

    new_task = Task(
        task_name=request.form["task_name"],
        status=request.form["status"],
        assignee=request.form["assignee"],
        due_date=request.form["due_date"],
        priority=request.form["priority"],
        task_type=request.form["task_type"],
        description=request.form["description"],
        user_name=session["name"]
    )

    db.session.add(new_task)
    db.session.commit()
    return redirect(url_for("todo"))
# ---------------- DELETE TASK ---------------- #
@app.route("/delete_task/<int:task_id>", methods=["POST"])
def delete_task(task_id):
    if 'name' not in session:
        return redirect(url_for('index'))
    
    task = Task.query.get(task_id)
    if task and task.user_name == session['name']:
        db.session.delete(task)
        db.session.commit()
    
    return redirect(url_for("todo"))

# ---------------- UPDATE TASK ---------------- #
@app.route("/update_task/<int:task_id>", methods=["POST", "GET"])
def update_task(task_id):
    if 'name' not in session:
        return redirect(url_for('index'))
    
    task = Task.query.get(task_id)
    
    if not task or task.user_name != session['name']:
        return redirect(url_for("todo"))
    
    if request.method == "POST":
        # Update task data from form inputs
        task.task_name = request.form.get("task_name", task.task_name)
        task.status = request.form.get("status", task.status)
        task.assignee = request.form.get("assignee", task.assignee)
        task.due_date = request.form.get("due_date", task.due_date)
        task.priority = request.form.get("priority", task.priority)
        task.task_type = request.form.get("task_type", task.task_type)
        task.description = request.form.get("description", task.description)

        db.session.commit()
        return redirect(url_for("todo"))
    
    # For GET request, show a simple edit page (optional)
    return render_template("update_task.html", task=task)



# ---------------- LOGOUT ---------------- #
@app.route('/logout')
def logout():
    session.pop('name', None)
    return redirect(url_for('index'))


# ---------------- RUN ---------------- #
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
