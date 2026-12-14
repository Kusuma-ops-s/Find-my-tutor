from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify,render_template_string
import mysql.connector as mq
from markupsafe import Markup
import requests
from datetime import datetime
import os
#import mailing

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret_key'


def dbconnection():
    con = mq.connect(host='localhost', database='findmytutor',user='root',password='root')
    return con

@app.route('/')
def home():
    return render_template('index.html', title='home')

@app.route('/loginpage')
def loginpage():
    return render_template('login.html',title='login')


@app.route('/tutorsignup')
def tutorsignup():
    return render_template('tutorsignup.html',title='tutorsignup')

@app.route('/tutorregister', methods=['GET', 'POST'])
def tutorregister():
    if request.method == 'POST':
        usn = request.form['usn']
        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        branch = request.form['branch']
        sem = request.form['sem']
        subject = request.form['subject']
        cie = request.form['cie']
        password = request.form['password']
        fees = request.form['fees']
        con = dbconnection()
        cursor = con.cursor()
        cursor.execute("select * from tutor where email='{}' or phone='{}'".format(email,phone))
        res = cursor.fetchall()
        if res==[]:
            cursor.execute("""
                    INSERT INTO tutor (usn, name, email, phone, branch, sem, subject, cie, password, fees)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (usn, name, email, phone, branch, sem, subject, cie, password, fees))

            con.commit()
            
            con.close()
            message = Markup("<h3> Registration Success</h3>")
            flash(message)
            return redirect(url_for('loginpage'))
        else:
            message = Markup("<h3>Failed! Email or Phone Number already exists</h3>")
            flash(message) 
            return redirect(url_for('tutorsignup'))
        

@app.route('/tuteesignup')
def tuteesignup():
    return render_template('tuteesignup.html',title='tuteesignup')

@app.route('/tuteeregister', methods=['GET', 'POST'])
def tuteeregister():
    if request.method == 'POST':
        usn = request.form['usn']
        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        branch = request.form['branch']
        sem = request.form['sem']
        subject = request.form['subject']
        password = request.form['password']
        con = dbconnection()
        cursor = con.cursor()
        cursor.execute("select * from tutee where email='{}' or phone='{}'".format(email,phone))
        res = cursor.fetchall()
        if res==[]:
            cursor.execute("insert into tutee(usn,name,email,phone,branch,sem,subject,password)values('{}','{}','{}','{}','{}','{}','{}','{}')".format(
                usn,name,email,phone,branch,sem,subject,password))
            con.commit()
            con.close()
            message = Markup("<h3> Registration Success</h3>")
            flash(message)
            return redirect(url_for('loginpage'))
        else:
            message = Markup("<h3>Failed! Email or Phone Number already exists</h3>")
            flash(message) 
            return redirect(url_for('tuteesignup'))



@app.route('/profile')
def profile():
    if 'tutor_id' not in session:
        return redirect(url_for('loginpage'))

    con = dbconnection()
    cursor = con.cursor()
    cursor.execute("SELECT id,usn, name, email, phone, branch, sem,  subject, cie, fees FROM tutor WHERE id = %s", (session['tutor_id'],))
    user = cursor.fetchone()
    
    cursor.execute("SELECT amount, noclasses FROM earnings WHERE tid = %s", (session['tutor_id'],))
    earnings = cursor.fetchone()
    con.close()

    return render_template("tutorprofile.html", user=user,earnings=earnings)

@app.route('/profile2')
def profile2():
    if 'tutee_id' not in session:
        return redirect(url_for('loginpage'))

    con = dbconnection()
    cursor = con.cursor()
    cursor.execute("SELECT id,usn, name, email, phone, branch, sem,  subject FROM tutee WHERE id = %s", (session['tutee_id'],))
    user = cursor.fetchone()
    con.close()

    return render_template("tuteeprofile.html", user=user)



@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        ltype = request.form['role']
        if ltype=='tutor':
            con = dbconnection()
            cursor = con.cursor()
            cursor.execute("SELECT * FROM tutor WHERE email = %s and password = %s", (email,password))
            user = cursor.fetchall()
            con.close()
            if user==[]:
                message = Markup("<h3>Failed! Invalid Email or Password</h3>")
                flash(message)
                return redirect(url_for('loginpage'))
            else:
                session['tutor_id']=user[0][0]
                return redirect(url_for('profile'))
        elif ltype=='tutee':
            con = dbconnection()
            cursor = con.cursor()
            cursor.execute("select * from tutee where email='{}' and password='{}'".format(email,password))
            res = cursor.fetchall()
            if res==[]:
                message = Markup("<h3>Failed! Invalid Email or Password</h3>")
                flash(message)
                return redirect(url_for('loginpage'))
            else:
                session['tutee_id']=res[0][0]
                return redirect(url_for('profile2'))

@app.route('/manage_profile', methods=['GET', 'POST'])
def manage_profile():
    if 'tutor_id' not in session:
        return redirect(url_for('loginpage'))

    user_id = session['tutor_id']
    con = dbconnection()
    cursor = con.cursor()

    if request.method == 'POST':
        new_phone = request.form['phone']
        sem = request.form['sem']
        subject = request.form['subject']
        fees = request.form['fees']
        classes = request.form['classes']
        new_password = request.form['password']
        cursor.execute("UPDATE tutor SET phone=%s, sem=%s, subject=%s, fees=%s, password=%s WHERE id=%s", (
            new_phone,sem,subject,fees, new_password, user_id))
        con.commit()
        
        earnings = int(fees)*int(classes)
        cursor.execute("UPDATE earnings SET amount=%s, noclasses=%s WHERE tid=%s", (
            earnings,classes, user_id))
        con.commit()
        flash("Profile updated successfully!")
        return redirect(url_for('profile'))

    cursor.execute("SELECT * FROM tutor WHERE id=%s", (user_id,))
    user = cursor.fetchall()
    cursor.execute("SELECT * FROM earnings WHERE tid=%s", (user_id,))
    earnings = cursor.fetchall()
    con.close()
    return render_template('manage_profile.html', user=user,earnings=earnings)


@app.route('/manage_profile2', methods=['GET', 'POST'])
def manage_profile2():
    if 'tutee_id' not in session:
        return redirect(url_for('loginpage'))

    user_id = session['tutee_id']
    con = dbconnection()
    cursor = con.cursor()

    if request.method == 'POST':
        new_phone = request.form['phone']
        sem = request.form['sem']
        subject = request.form['subject']
        
        new_password = request.form['password']
        cursor.execute("UPDATE tutee SET phone=%s, sem=%s, subject=%s, password=%s WHERE id=%s", (
            new_phone,sem,subject, new_password, user_id))
        con.commit()
        flash("Profile updated successfully!")
        return redirect(url_for('profile2'))

    cursor.execute("SELECT * FROM tutee WHERE id=%s", (user_id,))
    user = cursor.fetchall()
    con.close()
    return render_template('manage_profile2.html', user=user)



@app.route('/viewtutees')
def viewtutees():
    if 'tutor_id' not in session:
        return redirect(url_for('loginpage'))

    con = dbconnection()
    cursor = con.cursor()
    cursor.execute("SELECT * from assigned inner join tutee on assigned.sid=tutee.id where assigned.tid = %s and assigned.status=%s", (session['tutor_id'],"Accepted"))
    tutees = cursor.fetchall()
    con.close()

    return render_template("viewtutees.html", tutees=tutees)


@app.route('/search_tutees')
def search_tutees():
    query = request.args.get('query', '').lower()
    
    con = dbconnection()
    cursor = con.cursor()

    cursor.execute("""
        SELECT usn, name, email, phone, branch, sem, subject
        FROM tutee inner join assigned on tutee.id=assigned.sid
        WHERE (lower(tutee.usn) LIKE %s OR LOWER(tutee.name) LIKE %s) AND assigned.tid = %s and assigned.status=%s
    """, (f'%{query}%', f'%{query}%', int(session['tutor_id']), "Accepted"))

    tutees  = cursor.fetchall()
    con.close()

    tutee_list = []
    for tut in tutees:
        tutee_list.append({
           
            'usn': tut[1],
            'name': tut[2],
            'email': tut[3],
            'phone': tut[4],
            'branch': tut[5],
            'sem': tut[6],
            'subject': tut[7]  # Make sure to include this field
        })

    return jsonify(tutee_list)


@app.route('/viewrequests')
def viewrequests():
    if 'tutor_id' not in session:
        return redirect(url_for('loginpage'))

    con = dbconnection()
    cursor = con.cursor()
    cursor.execute("SELECT * from assigned inner join tutee on assigned.sid=tutee.id where assigned.tid = %s and assigned.status=%s", (session['tutor_id'],"Pending"))
    tutees = cursor.fetchall()
    con.close()

    return render_template("viewrequests.html", tutees=tutees)


@app.route('/accept')
def accept():
    if 'tutor_id' not in session:
        return redirect(url_for('loginpage'))

    tutor_id = session['tutor_id']
    rowid = request.args.get('id')
    con = dbconnection()
    cursor = con.cursor()

    
    cursor.execute("UPDATE assigned SET status=%s WHERE id=%s", ("Accepted", rowid))
    con.commit()
    flash("Tutee Accepted!")
    return redirect(url_for('viewrequests'))

@app.route('/reject')
def reject():
    if 'tutor_id' not in session:
        return redirect(url_for('loginpage'))

    tutor_id = session['tutor_id']
    rowid = request.args.get('id')
    con = dbconnection()
    cursor = con.cursor()

    
    cursor.execute("UPDATE assigned SET status=%s WHERE id=%s", ("Rejected", rowid))
    con.commit()
    flash("Tutee Rejected!")
    return redirect(url_for('viewrequests'))



@app.route('/viewtutors')
def viewtutors():
    if 'tutee_id' not in session:
        return redirect(url_for('loginpage'))

    con = dbconnection()
    cursor = con.cursor()
    cursor.execute("SELECT * from tutor inner join tutee on tutee.sem=tutor.sem and tutee.branch=tutor.branch and tutee.subject=tutor.subject where tutee.id={}".format(int(session['tutee_id'])))
    tutors = cursor.fetchall()
    con.close()

    return render_template("viewtutors.html", tutors=tutors)


@app.route('/requesttutor')
def requesttutor():
    if 'tutee_id' not in session:
        return redirect(url_for('loginpage'))

    tutee_id = session['tutee_id']
    tutorid = request.args.get('id')
    con = dbconnection()
    cursor = con.cursor()
    
    cursor.execute("SELECT * from assigned where sid={} and tid={}".format(int(tutee_id), int(tutorid)))
    tutors = cursor.fetchall()
    if tutors:
        flash("Request already registered!")
        return redirect(url_for('viewtutors'))
    else:
        cursor.execute("insert into assigned (sid, tid, status) values({},{},'{}')".format(int(tutee_id),int(tutorid),"Pending"))
        con.commit()
        flash("Request Raised!")
        return redirect(url_for('viewtutors'))


@app.route('/search_tutors')
def search_tutors():
    query = request.args.get('query', '').lower()
    
    con = dbconnection()
    cursor = con.cursor()

    sql = """
        SELECT * 
        FROM tutor 
        INNER JOIN tutee 
            ON tutee.sem = tutor.sem 
            AND tutee.branch = tutor.branch 
            AND tutee.subject = tutor.subject 
        WHERE tutee.id = %s 
          AND LOWER(tutor.name) LIKE %s
    """
    cursor.execute(sql, (int(session['tutee_id']), f"%{query}%"))

    tutors = cursor.fetchall()
    #print(tutors)
    con.close()

    tutors_list = []
    for tut in tutors:
        tutors_list.append({
            'id': tut[0],
            'usn': tut[1],
            'name': tut[2],
            'email': tut[3],
            'phone': tut[4],
            'branch': tut[5],
            'sem': tut[6],
            'subject': tut[7],
            'cie': tut[8],
            'fees': tut[10]
        })

    return jsonify(tutors_list)


@app.route('/mytutors')
def mytutors():
    if 'tutee_id' not in session:
        return redirect(url_for('loginpage'))

    con = dbconnection()
    cursor = con.cursor()
    cursor.execute("SELECT * from assigned inner join tutor on assigned.tid=tutor.id where assigned.sid = {}".format(int(session['tutee_id'])))
    tutors = cursor.fetchall()
    con.close()

    return render_template("mytutors.html", tutors=tutors)



@app.route('/deletereq')
def deletereq():
    tid = request.args.get('id')
    print("Tutor ID:", tid)

    con = dbconnection()
    cursor = con.cursor()

    try:
        cursor.execute("DELETE FROM assigned WHERE tid = %s AND sid = %s", (int(tid), int(session['tutee_id'])))
        con.commit()

        if cursor.rowcount == 0:
            flash("⚠️ No matching request found to delete.")
        else:
            flash(Markup("<h3>✅ Request Deleted!</h3>"))

    except Exception as e:
        print("Error:", e)
        flash("❌ Error deleting request.")

    finally:
        con.close()

    return redirect(url_for('mytutors'))

@app.route('/givefeedbackpage')
def givefeedbackpage():
    con = dbconnection()
    cursor = con.cursor()
    cursor.execute("SELECT * from tutor inner join tutee on tutee.sem=tutor.sem and tutee.branch=tutor.branch and tutee.subject=tutor.subject where tutee.id={}".format(int(session['tutee_id'])))
    res = cursor.fetchall()
    return render_template('ugivefeedback.html',res=res,title='feedback')


@app.route('/savefeedback', methods=['GET', 'POST'])
def savefeedback():
    if request.method == 'POST':
        tid = request.form['tid']
        star = request.form['star']
        description = request.form['description']
        con = dbconnection()
        cursor = con.cursor()
        cursor.execute("insert into feedbacks(rating,description,sid,tid)values('{}','{}',{},{})".format(
            int(star),description,int(session['tutee_id']),int(tid)))
        con.commit()
        con.close()
        flash("Success! Feedback sent")
        return redirect(url_for('givefeedbackpage'))


@app.route('/allfeedbacks')
def allfeedbacks():
    con = dbconnection()
    cursor = con.cursor()
    cursor.execute("select * from feedbacks inner join tutor on feedbacks.tid=tutor.id order by feedbacks.id desc")
    res = cursor.fetchall()
    # Convert the rating values to floats
    res_with_float_ratings = [(item[0], float(item[1]), item[2], item[3], item[4], item[5], item[6],item[7],item[8]) for item in res]
    return render_template('allfeedbacks.html',res=res_with_float_ratings)




















@app.route('/addresources')
def addresources():
    return render_template('addresources.html',title='addresources')









@app.route('/postprojectpage')
def postprojectpage():
    return render_template('postproject.html',title='post project')



@app.route('/post_project', methods=['GET', 'POST'])
def post_project():
    if request.method == 'POST':
       
        title = request.form['title']
        description = request.form['description']
        skills = request.form['skills']
        budget = request.form['budget']
        deadline = request.form['deadline']
        today = datetime.now().date()
        con = dbconnection()
        cursor = con.cursor()
        uploaded_file = request.files['attachment']
        if uploaded_file.filename=="":
            new_filename=""
        elif uploaded_file.filename:
            new_filename=uploaded_file.filename
            save_path = f"static/uploads/projectfiles/{uploaded_file.filename}"
            
            # Save the file
            uploaded_file.save(save_path)
        cursor.execute("insert into projects(title,description,skills,budget,deadline,attachment,pdate,uid,status)values('{}','{}','{}','{}','{}','{}','{}',{},'{}')".format(
            title,description,skills,budget,deadline,new_filename,today,int(session['user_id']),"Registered"))
        con.commit()
        con.close()
        message = Markup("<h3> Project Posted</h3>")
        flash(message)
        return redirect(url_for('postprojectpage'))








@app.route('/search_projects2')
def search_projects2():
    query = request.args.get('query', '').lower()
    
    con = dbconnection()
    cursor = con.cursor()

    cursor.execute("""
        SELECT id, title, description, skills, budget, deadline, pdate, attachment
        FROM projects
        WHERE (UPPER(title) LIKE %s OR LOWER(skills) LIKE %s and status=%s)
    """, (f'%{query}%', f'%{query}%',"Registered"))

    projects  = cursor.fetchall()
    con.close()

    projects_list = []
    for project in projects:
        projects_list.append({
            'id': project[0],
            'title': project[1],
            'description': project[2],
            'skills': project[3],
            'budget': project[4],
            'deadline': project[5],
            'posted_on': project[6],
            'attachment_filename': project[7]  # Make sure to include this field
        })

    return jsonify(projects_list)

@app.route('/fviewposts')
def fviewposts():
    if 'user_id' not in session:
        return redirect(url_for('loginpage'))

    con = dbconnection()
    cursor = con.cursor()
    cursor.execute("SELECT * from projects where status='{}'".format("Registered"))
    projects = cursor.fetchall()
    con.close()

    return render_template("fviewprojects.html", projects=projects)

@app.route('/get_least_bid')
def get_least_bid():
    pid = request.args.get('pid', type=int)
    conn = dbconnection()
    cursor = conn.cursor()
    cursor.execute("SELECT MIN(bamount) FROM bids WHERE pid = %s", (pid,))
    result = cursor.fetchone()
    least_bid = float(result[0]) if result[0] else 0
    cursor.close()
    conn.close()
    return jsonify({'least_bid': least_bid})

@app.route('/submit_bid', methods=['POST'])
def submit_bid():
    data = request.get_json()
    pid = data.get('pid')
    amount = float(data.get('amount'))
    uid = session.get('user_id')  # Assuming user is logged in

    if not uid:
        return jsonify({'message': 'User not logged in.'}), 401

    # Check current least bid
    conn = dbconnection()
    cursor = conn.cursor()
    cursor.execute("SELECT MIN(bamount) FROM bids WHERE pid = %s", (pid,))
    result = cursor.fetchone()
    least_bid = float(result[0]) if result[0] else float('inf')

    # Get project budget
    cursor.execute("SELECT budget FROM projects WHERE id = %s", (pid,))
    budget_result = cursor.fetchone()
    budget = float(budget_result[0]) if budget_result else 0

    if amount >= least_bid or amount > budget:
        return jsonify({'message': 'Invalid bid. Must be lower than current lowest and within budget.'}), 400

    # Insert bid
    cursor.execute("INSERT INTO bids (bamount, uid, pid) VALUES (%s, %s, %s)", (amount, uid, pid))
    conn.commit()
    cursor.close()
    conn.close()

    return jsonify({'message': '✅ Your bid has been submitted successfully.'})


@app.route('/get_least_bid2')
def get_least_bid2():
    pid = request.args.get('pid')
    conn = dbconnection()
    cur = conn.cursor()

    cur.execute("""
        SELECT b.id, b.uid, b.bamount, u.name, u.gender, u.email, u.phone
        FROM bids b
        JOIN users u ON b.uid = u.id
        WHERE b.pid = %s
        ORDER BY CAST(b.bamount AS UNSIGNED) ASC
        LIMIT 1
    """, (pid,))
    bid = cur.fetchone()

    if bid:
        response = {
            'id':bid[0],
            'uid': bid[1],
            'bamount': bid[2],
            'name': bid[3],
            'gender': bid[4],
            'email': bid[5],
            'phone': bid[6]
        }
    else:
        response = {'error': 'No bids found'}

    return jsonify(response)



@app.route('/assign_task', methods=['POST'])
def assign_task():
    data = request.json
    pid = data['pid']
    fid = data['uid']
    bid = data['bid']
    eid = session['user_id']

    conn = dbconnection()
    cur = conn.cursor()
    cur.execute("INSERT INTO tasks (fid, eid, pid,bid, status) VALUES (%s, %s, %s, %s, %s)",
                (fid, eid, pid, bid, '0%'))

    cur.execute("UPDATE projects SET status='Assigned' WHERE id=%s", (pid,))
    conn.commit()
    return jsonify({'message': 'Task assigned successfully'})




@app.route("/eviewassignedtasks")
def eviewassignedtasks():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    eid = session['user_id']
    conn = dbconnection()
    cursor = conn.cursor()

    query = """
    SELECT 
        projects.id, projects.title, projects.description, projects.deadline, projects.attachment, projects.pdate,
        users.id, users.name, users.gender, users.email, users.phone,
        bids.bamount
    FROM tasks
    JOIN projects ON tasks.pid = projects.id
    JOIN users ON tasks.fid = users.id
    JOIN bids ON tasks.bid = bids.id
    WHERE tasks.eid = %s
    """
    cursor.execute(query, (eid,))
    assigned_tasks = cursor.fetchall()
    print(assigned_tasks)

    cursor.close()
    conn.close()

    return render_template("assignedtasks.html", tasks=assigned_tasks)



@app.route('/get_status/<int:pid>')
def get_status(pid):
    conn = dbconnection()
    cursor = conn.cursor()
    cursor.execute("SELECT status FROM tasks WHERE pid = %s", (pid,))
    result = cursor.fetchone()
    conn.close()
    
    if result:
        return jsonify({"status": result[0]})
    else:
        return jsonify({"status": "0%"})

@app.route('/get_payment_details/<int:pid>/<int:uid>/<float:bamount>')
def get_payment_details(pid, uid, bamount):
    print("hello")
    eid = session['user_id']
    conn = dbconnection()
    cursor = conn.cursor()
    cursor.execute("SELECT SUM(amount) FROM payments WHERE pid=%s AND fid=%s AND eid=%s", (pid, uid, eid))
    total_paid = cursor.fetchone()[0] or 0

  
   
    bid_amount = bamount

    return jsonify({'total_paid': total_paid, 'bid_amount': bid_amount})

@app.route('/get_payment_details2/<int:pid>/<int:uid>/<float:bamount>')
def get_payment_details2(pid, uid, bamount):
    print("hello")
    fid = session['user_id']
    conn = dbconnection()
    cursor = conn.cursor()
    cursor.execute("SELECT SUM(amount) FROM payments WHERE pid=%s AND fid=%s AND eid=%s", (pid, fid, uid))
    total_paid = cursor.fetchone()[0] or 0

  
   
    bid_amount = bamount

    return jsonify({'total_paid': total_paid, 'bid_amount': bid_amount})

@app.route('/make_payment', methods=['POST'])
def make_payment():
    data = request.json
    pid = data['pid']
    fid = data['uid']
    amount = data['amount']
    eid = session['user_id']

    conn = dbconnection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO payments (amount, fid, eid, pid) VALUES (%s, %s, %s, %s)",
        (amount, fid, eid, pid)
    )
    conn.commit()
    return jsonify({'status': 'success'})


@app.route("/fviewassignedtasks")
def fviewassignedtasks():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    fid = session['user_id']
    conn = dbconnection()
    cursor = conn.cursor()

    query = """
    SELECT 
        projects.id, projects.title, projects.description, projects.deadline, projects.attachment, projects.pdate,
        users.id, users.name, users.gender, users.email, users.phone,
        bids.bamount
    FROM tasks
    JOIN projects ON tasks.pid = projects.id
    JOIN users ON tasks.eid = users.id
    JOIN bids ON tasks.bid = bids.id
    WHERE tasks.fid = %s
    """
    cursor.execute(query, (fid,))
    assigned_tasks = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("fviewassignedtasks.html", tasks=assigned_tasks)


@app.route('/update_status/<int:pid>/<int:new_status>', methods=['POST'])
def update_status(pid, new_status):
    try:
        conn = dbconnection()
        cursor = conn.cursor()
        cursor.execute("UPDATE tasks SET status = %s WHERE pid = %s", (f"{new_status}%", pid))
        conn.commit()
        return jsonify({'success': True})
    except Exception as e:
        print("Error:", e)
        return jsonify({'success': False}), 500



@app.route('/aboutus')
def aboutus():
    return render_template("aboutus.html")


@app.route('/contactus')
def contactus():
    return render_template("contactus.html")

@app.route('/post_resource', methods=['GET', 'POST'])
def post_resource():
    if request.method == 'POST':
       
        title = request.form['title']
        skills = request.form['skills']
        con = dbconnection()
        cursor = con.cursor()
        uploaded_file = request.files['attachment']
        if uploaded_file.filename=="":
            new_filename=""
        elif uploaded_file.filename:
            new_filename=uploaded_file.filename
            save_path = f"static/uploads/resources/{uploaded_file.filename}"
            # Save the file
            uploaded_file.save(save_path)
        cursor.execute("insert into resources(title,skills,attachment)values('{}','{}','{}')".format(
            title,skills,new_filename))
        con.commit()
        con.close()
        message = Markup("<h3> Resource Posted</h3>")
        flash(message)
        return redirect(url_for('addresources'))

@app.route('/error')
def error():
    return render_template('error.html')

@app.route('/aviewresources')
def aviewresources():
    con = dbconnection()
    cursor = con.cursor()
    cursor.execute("SELECT * FROM resources")
    resources = cursor.fetchall()
    con.close()

    return render_template("aviewresources.html", resources=resources)


@app.route('/search_resource')
def search_resource():
    query = request.args.get('query', '').lower()
    
    con = dbconnection()
    cursor = con.cursor()

    cursor.execute("""
        SELECT id, title, skills, attachment
        FROM resources
        WHERE (UPPER(title) LIKE %s OR LOWER(skills) LIKE %s)
    """, (f'%{query}%', f'%{query}%'))

    resources  = cursor.fetchall()
    con.close()

    resources_list = []
    for project in resources:
        resources_list.append({
            'id': project[0],
            'title': project[1],
            'skills': project[3],
            'attachment_filename': project[4]
        })

    return jsonify(resources_list)

@app.route('/delete_resource')
def delete_resource():
    id = request.args.get('id')
    print(id)
    con = dbconnection()
    cursor = con.cursor()
    cursor.execute("delete from resources where id={}".format(int(id)))
    con.commit()
    con.close()
    message = Markup("<h3> Resource Deleted</h3>")
    flash(message)
    return redirect(url_for('aviewresources'))

@app.route('/fviewresources')
def fviewresources():
    con = dbconnection()
    cursor = con.cursor()
    cursor.execute("SELECT * FROM resources")
    resources = cursor.fetchall()
    con.close()

    return render_template("fviewresources.html", resources=resources)


if __name__ == '__main__':
    app.run(debug=True,host='0.0.0.0',port=5000)
