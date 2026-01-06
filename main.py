import datetime
from bson import ObjectId
from flask import request, Flask, render_template, redirect, session
import os
import pymongo
my_client = pymongo.MongoClient("mongodb://localhost:27017")
my_database = my_client["GYM"]
Admin_collection = my_database["admin"]
Customer_collection = my_database["customer"]
Trainer_collection = my_database["trainer"]
Membership_collection = my_database['membership']
Enrollment_collection = my_database['enrollment']
Payment_collection = my_database['payment']
Course_collection = my_database['course']
Schedule_collection = my_database['schedule']
Booking_collection = my_database['booking']
Food_diet_collection = my_database['food_diet']
Exercise_diet_collection = my_database['exercise_diet']
app = Flask(__name__)
APP_ROOT = os.path.dirname(os.path.abspath(__file__))
PROFILES_PATH = APP_ROOT + "/static/profiles"
app.secret_key = "gym"
admin_name = "admin"
admin_password = "admin"


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/admin")
def admin():
    return render_template("admin_login.html")


query = {}
count = Admin_collection.count_documents(query)
if count == 0:
    query = {"username": "admin", "password": "admin"}
    Admin_collection.insert_one(query)


@app.route("/admin_login_action", methods=['post'])
def admin_login_action():
    name = request.form.get("name")
    password = request.form.get("password")
    if name == admin_name and password == admin_password:
        session['role'] = 'admin'
        return redirect("/admin_home")
    else:
        return render_template("main_message.html", message="Invalid Admin Details")


@app.route("/admin_home")
def admin_home():
    return render_template("admin_home.html")


@app.route("/trainer")
def trainer():
    return render_template("trainer_login.html")


@app.route("/trainer_registration")
def trainer_registration():
    query = {}
    trainers = Trainer_collection.find(query)
    trainers = list(trainers)
    return render_template("trainer_registration.html", trainers=trainers)


@app.route("/trainer_registration_action", methods=['post'])
def trainer_registration_action():
    name = request.form.get("name")
    email = request.form.get("email")
    phone = request.form.get("phone")
    password = request.form.get("password")
    gender = request.form.get("gender")
    experience = request.form.get("experience")
    address = request.form.get("address")
    query = {"email": email}
    count = Trainer_collection.count_documents(query)
    if count > 0:
        return render_template("admin_message.html", message="Email Already Exists")
    query = {"phone": phone}
    count = Trainer_collection.count_documents(query)
    if count > 0:
        return render_template("admin_message.html", message="Phone Number Already Exists")
    profile_picture = request.files.get("profile_picture")
    path = PROFILES_PATH + "/" + profile_picture.filename
    profile_picture.save(path)
    query = {"name": name, "email": email, "phone": phone,
             "password": password, "gender": gender, "address": address, "experience": experience,"profile_picture": profile_picture.filename}
    Trainer_collection.insert_one(query)
    return render_template("admin_message.html", message=" Trainer  Registered successfully")


@app.route("/trainer_login_action",methods=['post'])
def trainer_login_action():
    email = request.form.get("email")
    password = request.form.get("password")
    query = {"email": email, "password": password}
    count = Trainer_collection.count_documents(query)
    if count > 0:
        trainer = Trainer_collection.find_one(query)
        session['trainer_id'] = str(trainer['_id'])
        session['role'] = 'trainer'
        return redirect("/trainer_home")
    else:
        return render_template("main_message.html", message="Invalid  Trainer Details")


@app.route("/trainer_home")
def trainer_home():
    return render_template("trainer_home.html")


@app.route("/customer")
def customer():
    return render_template("customer_login.html")


@app.route("/customer_registration")
def customer_registration():
    return render_template("customer_registration.html")


@app.route("/customer_registration_action", methods=['post'])
def customer_registration_action():
    first_name = request.form.get("first_name")
    last_name = request.form.get("last_name")
    email = request.form.get("email")
    phone = request.form.get("phone")
    password = request.form.get("password")
    gender = request.form.get("gender")
    height = request.form.get("height")
    weight = request.form.get("weight")
    address = request.form.get("address")
    query = {"email": email}
    count = Customer_collection.count_documents(query)
    if count > 0:
        return render_template("main_message.html", message="Email Already Exists")
    query = {"phone": phone}
    count = Customer_collection.count_documents(query)
    if count > 0:
        return render_template("main_message.html", message="Phone Number Already Exists")
    profile_picture = request.files.get("profile_picture")
    path = PROFILES_PATH + "/" + profile_picture.filename
    profile_picture.save(path)

    query = {"first_name":first_name,"last_name": last_name, "email": email, "phone": phone, "password": password, "gender": gender, "height": height,"weight":weight,"address":address,"profile_picture":profile_picture.filename}
    Customer_collection.insert_one(query)
    return render_template("main_message.html", message=" Customer  Registered successfully")


@app.route("/customer_login_action",methods=['post'])
def customer_login_action():
    email = request.form.get("email")
    password = request.form.get("password")
    query = {"email": email, "password": password}
    count = Customer_collection.count_documents(query)
    if count > 0:
        count = Customer_collection.count_documents(query)
        if count > 0:
            customer = Customer_collection.find_one(query)
            session['customer_id'] = str(customer['_id'])
            session['role'] = 'customer'
            if 'enrollment_id' in customer:
                enrollment_query = {'_id': customer['enrollment_id']}
                enrollment = Enrollment_collection.find_one(enrollment_query)
                if enrollment:
                    today = datetime.datetime.now()
                    if today >= enrollment['start_date'] and today <= enrollment['end_date']:
                        return redirect("/customer_home")
                    else:
                        return redirect("/view_membership")
                else:
                    return redirect("/view_membership")
            else:
                return redirect("/view_membership")
        else:
            return render_template("main_message.html", message="invalid login details")


@app.route("/customer_home")
def customer_home():
    return render_template("customer_home.html")


@app.route("/add_membership")
def add_membership():
    query = {}
    memberships = Membership_collection.find(query)
    memberships = list(memberships)
    return render_template("add_membership.html", memberships=memberships)


@app.route("/add_membership_action",methods=['post'])
def add_membership_action():
    membership_title=request.form.get("membership_title")
    amount=request.form.get("amount")
    duration=request.form.get("duration")
    description = request.form.get("description")
    query = {"membership_title": membership_title}
    count = Membership_collection.count_documents(query)
    if count > 0:
        return render_template("admin_message.html", message="membership already exists")
    query = {"membership_title": membership_title,"amount":amount, "duration": duration, "description": description }
    Membership_collection.insert_one(query)
    return render_template("admin_message.html",message="Membership Added Successfully")


@app.route("/view_membership")
def view_membership():
    query = {}
    memberships = Membership_collection.find(query)
    memberships = list(memberships)
    return render_template("view_membership.html", memberships=memberships)


@app.route("/enroll_membership")
def enroll_membership():
    membership_id = request.args.get("membership_id")
    query = {"_id": ObjectId(membership_id)}
    membership = Membership_collection.find_one(query)
    return render_template("enroll_membership.html", membership=membership)


@app.route("/enroll_membership_action", methods=['post'])
def enroll_membership_action():
    start_date = datetime.datetime.now()
    membership_id = request.form.get("membership_id")
    query = {"_id": ObjectId(membership_id)}
    membership = Membership_collection.find_one(query)
    end_date = start_date + datetime.timedelta(days=int(membership['duration']))
    customer_id = session['customer_id']
    query1 =  {"start_date": start_date, "end_date": end_date, "membership_id": ObjectId(membership_id)}
    result=Enrollment_collection.insert_one(query1)
    enrollment_id = result.inserted_id
    enrollment = Enrollment_collection.find_one({"_id": ObjectId(enrollment_id)})
    customer_id = session['customer_id']
    query1 = {"_id": ObjectId(customer_id)}
    query2 = {"$set": {"enrollment_id": ObjectId(enrollment_id)}}
    Customer_collection.update_one(query1, query2)
    amount=request.form.get("amount")
    card_number=request.form.get("card_number")
    card_type=request.form.get("card_type")
    name_on_card=request.form.get("name_on_card")
    cvv=request.form.get("cvv")
    query={"customer_id": ObjectId(session['customer_id']),"enrollment_id":ObjectId(enrollment_id),"amount":amount,"card_number":card_number,"card_type":card_type,"name_on_card":name_on_card,"cvv":cvv,"status":"Amount Paid"}
    Payment_collection.insert_one(query)
    return redirect("/customer_home")


@app.route("/add_course")
def add_course():
    query={}
    courses=Course_collection.find(query)
    courses=list(courses)
    return render_template("add_course.html",courses=courses)


@app.route("/add_course_action",methods=['post'])
def add_course_action():
    course_title=request.form.get("course_title")
    description=request.form.get("description")
    profile_picture = request.files.get("profile_picture")
    path = PROFILES_PATH + "/" + profile_picture.filename
    profile_picture.save(path)
    query={"course_title":course_title,"description":description,"profile_picture":profile_picture.filename}
    Course_collection.insert_one(query)
    return render_template("admin_message.html",message="Course Added Successfully")


@app.route("/add_schedule")
def add_schedule():
    course_id=request.args.get("course_id")
    query={}
    trainers=Trainer_collection.find(query)
    trainers=list(trainers)
    return render_template("add_schedule.html",course_id=course_id,trainers=trainers)


@app.route("/add_schedule_action",methods=['post'])
def add_schedule_action():
    trainer_id=request.form.get("trainer_id")
    course_id = request.form.get("course_id")
    start_date=request.form.get("start_date")
    end_date=request.form.get("end_date")
    start_time=request.form.get("start_time")
    end_time=request.form.get("end_time")
    price = request.form.get("price")
    no_of_customers_allowed = request.form.get("no_of_customers_allowed")
    query={}
    courses = Course_collection.find(query)
    course_ids = []
    for course2 in courses:
        course_ids.append(course2['_id'])
    start_date = datetime.datetime.strptime(start_date, "%Y-%m-%d")
    end_date = datetime.datetime.strptime(end_date, "%Y-%m-%d")
    start_time = datetime.datetime.strptime(start_time, "%H:%M")
    end_time = datetime.datetime.strptime(end_time, "%H:%M")
    query = {"$or": [{"start_date": {"$gte": start_date, "$lte": end_date}, "end_date": {"$gte": end_date},
                      "course_id": {"$in": course_ids}},
                     {"start_date": {"$lte": start_date}, "end_date": {"$gte": start_date, "$lte": end_date},
                      "course_id": {"$in": course_ids}},
                     {"start_date": {"$lte": start_date}, "end_date": {"$gte": end_date},
                      "course_id": {"$in": course_ids}},
                     {"start_date": {"$gte": start_date, "$lte": end_date},
                      "end_date": {"$gte": start_date, "$lte": end_date}, "course_id": {"$in": course_ids}}]}
    count = Schedule_collection.count_documents(query)
    if count > 0:
        schedules = Schedule_collection.find(query)
        schedule_ids = []
        for schedule in schedules:
            schedule_ids.append(schedule['_id'])
        query = {"$or": [{"start_time": {"$gte": start_time, "$lte": end_time}, "end_time": {"$gte": end_time},
                          "_id": {"$in": schedule_ids}},
                         {"start_time": {"$lte": start_time}, "end_time": {"$gte": start_time, "$lte": end_time},
                          "_id": {"$in": schedule_ids}},
                         {"start_time": {"$lte": start_time}, "end_time": {"$gte": end_time},
                          "_id": {"$in": schedule_ids}},
                         {"start_time": {"$gte": start_time, "$lte": end_time},
                          "end_time": {"$gte": start_time, "$lte": end_time}, "_id": {"$in": schedule_ids}}]}
        count = Schedule_collection.count_documents(query)
        if count > 0:
            return render_template("admin_message.html", message="schedule  already exists on this time")
    query = {"price": price, "start_date": start_date, "end_date": end_date, "start_time": start_time,"no_of_customers_allowed":no_of_customers_allowed,"status":"Schedule Prepared",
             "end_time": end_time, "course_id": ObjectId(course_id), "trainer_id": ObjectId(trainer_id)}
    Schedule_collection.insert_one(query)
    return render_template("admin_message.html",message="schedule Added successfully")


@app.route("/view_schedule")
def view_schedule():
    course_id=request.args.get("course_id")
    query={"course_id":ObjectId(course_id)}
    schedules=Schedule_collection.find(query)
    schedules=list(schedules)
    return render_template("view_schedule.html",course_id=course_id,schedules=schedules,get_trainer_by_trainer_id=get_trainer_by_trainer_id,get_number_of_bookings_by_schedule_id=get_number_of_bookings_by_schedule_id,int=int)


@app.route("/view_course")
def view_course():
    query = {}
    courses=Course_collection.find(query)
    courses=list(courses)
    return render_template("view_course.html",courses=courses)


@app.route("/book_schedule")
def book_schedule():
    schedule_id=request.args.get("schedule_id")
    customer_id=session['customer_id']
    query={"customer_id":ObjectId(customer_id)}
    bookings=Booking_collection.find(query)
    schedule_ids=[]
    for booking in bookings:
        schedule_ids.append(booking['schedule_id'])
    query={"_id":ObjectId(schedule_id)}
    schedule=Schedule_collection.find_one(query)
    schedule2 = Schedule_collection.find_one({"_id":ObjectId(schedule_id)})
    start_date=schedule['start_date']
    end_date = schedule['end_date']
    start_time = schedule['start_time']
    end_time = schedule['end_time']
    query={"_id":schedule['course_id']}
    course2=Course_collection.find_one(query)
    course2=list()
    query = {"$or": [{"start_date": {"$gte": start_date, "$lte": end_date}, "end_date": {"$gte": end_date},"_id": {"$in": schedule_ids}},
                     {"start_date": {"$lte": start_date}, "end_date": {"$gte": start_date, "$lte": end_date},"_id": {"$in": schedule_ids}},
                     {"start_date": {"$lte": start_date}, "end_date": {"$gte": end_date},"_id": {"$in": schedule_ids}},
                     {"start_date": {"$gte": start_date, "$lte": end_date},"end_date": {"$gte": start_date, "$lte": end_date}, "_id": {"$in": schedule_ids}}]}
    count = Schedule_collection.count_documents(query)
    if count > 0:
        schedules = Schedule_collection.find(query)
        schedule_ids = []
        for schedule in schedules:
            schedule_ids.append(schedule['_id'])
        query = {"$or": [{"start_time": {"$gte": start_time, "$lte": end_time}, "end_time": {"$gte": end_time},"_id": {"$in": schedule_ids}},
                         {"start_time": {"$lte": start_time}, "end_time": {"$gte": start_time, "$lte": end_time},"_id": {"$in": schedule_ids}},
                         {"start_time": {"$lte": start_time}, "end_time": {"$gte": end_time},"_id": {"$in": schedule_ids}},
                         {"start_time": {"$gte": start_time, "$lte": end_time},"end_time": {"$gte": start_time, "$lte": end_time}, "_id": {"$in": schedule_ids}}]}
        count = Schedule_collection.count_documents(query)
        if count > 0:
            return render_template("customer_message.html", message="Course  Already Booked On This Time")
    return render_template("book_schedule.html",schedule=schedule2,course2=course2,schedule_id=schedule_id)


@app.route("/book_schedule_action",methods=['post'])
def book_schedule_action():
    schedule_id=request.form.get("schedule_id")
    booking_id=request.form.get("booking_id")
    amount = request.form.get("amount")
    payment_date=datetime.datetime.now()
    card_number=request.form.get("card_number")
    card_type=request.form.get("card_type")
    name_on_card=request.form.get("name_on_card")
    cvv=request.form.get("cvv")
    query = {"schedule_id": ObjectId(schedule_id), "amount": amount, "date": payment_date,"status":"Booked","customer_id": ObjectId(session['customer_id'])}
    booking = Booking_collection.insert_one(query)
    booking_id = booking.inserted_id
    query2 = {"booking_id": ObjectId(booking_id),"amount": amount, "payment_date": payment_date,"card_number": card_number,"card_type": card_type,"name_on_card": name_on_card,"status":"payment success", "cvv":cvv,"customer_id": ObjectId(session['customer_id'])}
    Payment_collection.insert_one(query2)
    return render_template("customer_message.html",message="Schedule is Booked Successfully")


@app.route("/add_food_diet")
def add_food_diet():
    booking_id=request.args.get("booking_id")
    return render_template("add_food_diet.html",booking_id=booking_id)


@app.route("/add_food_diet_action",methods=['post'])
def add_food_diet_action():
    booking_id=request.form.get("booking_id")
    date=datetime.datetime.now()
    food_title=request.form.get("food_title")
    description=request.form.get("description")
    query={"booking_id":ObjectId(booking_id),"date":date,"food_title":food_title,"description":description}
    Food_diet_collection.insert_one(query)
    return render_template("trainer_message.html",message="Food Diet Added Successfully")


@app.route("/view_food_diet")
def view_food_diet():
    booking_id = request.args.get("booking_id")
    query = {"booking_id":ObjectId(booking_id)}
    food_diets=Food_diet_collection.find(query)
    food_diets=list(food_diets)
    return render_template("/view_food_diet.html",booking_id=booking_id,food_diets=food_diets)


@app.route("/add_exercise_diet")
def add_exercise_diet():
    booking_id = request.args.get("booking_id")
    return render_template("add_exercise_diet.html",booking_id=booking_id)


@app.route("/add_exercise_diet_action",methods=['post'])
def add_exercise_diet_action():
    booking_id=request.form.get("booking_id")
    date=datetime.datetime.now()
    exercise_title=request.form.get("exercise_title")
    description=request.form.get("description")
    query={"booking_id":ObjectId(booking_id),"date":date,"exercise_title":exercise_title,"description":description}
    Exercise_diet_collection.insert_one(query)
    return render_template("trainer_message.html",message="Exercise Diet Added Successfully")


@app.route("/view_exercise_diet")
def view_exercise_diet():
    booking_id = request.args.get("booking_id")
    query = {"booking_id":ObjectId(booking_id)}
    exercise_diets=Exercise_diet_collection.find(query)
    exercise_diets=list(exercise_diets)
    return render_template("/view_exercise_diet.html",booking_id=booking_id,exercise_diets=exercise_diets)


@app.route("/view_payment")
def view_payment():
    booking_id = request.args.get("booking_id")
    query = {"booking_id":ObjectId(booking_id)}
    payments=Payment_collection.find(query)
    payments=list(payments)
    return render_template("/view_payment.html",booking_id=booking_id,payments=payments)


@app.route("/view_bookings")
def view_bookings():
    if session['role']=='customer':
        query = {"customer_id": ObjectId(session['customer_id'])}
    elif session['role']=='trainer':
        query = {"trainer_id": ObjectId(session['trainer_id'])}
        schedules = Schedule_collection.find(query)
        schedule_ids = []
        for schedule in schedules:
            schedule_ids.append({"schedule_id":ObjectId(schedule['_id'])})
        query = {"$or":schedule_ids}
    else:
        query={}
    bookings = Booking_collection.find(query)
    bookings = list(bookings)
    return render_template("/view_bookings.html", bookings=bookings, get_schedule_by_schedule_id= get_schedule_by_schedule_id, get_customer_by_customer_id=get_customer_by_customer_id,get_course_by_schedule_id=get_course_by_schedule_id,get_trainer_by_schedule_id=get_trainer_by_schedule_id,get_enrollment_by_customer_id=get_enrollment_by_customer_id,get_membership_by_enrollment_id=get_membership_by_enrollment_id)


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


def get_course_by_schedule_id(schedule_id):
    query = {"_id": ObjectId(schedule_id)}
    course = Course_collection.find_one(query)
    return course


def get_trainer_by_schedule_id(schedule_id):
    query = {"_id": ObjectId(schedule_id)}
    trainer = Trainer_collection.find_one(query)
    return trainer


def get_enrollment_by_customer_id(customer_id):
    query = {"_id": ObjectId(customer_id)}
    enrollment = Enrollment_collection.find_one(query)
    return enrollment


def get_membership_by_enrollment_id(enrollment_id):
    query = {"_id": ObjectId(enrollment_id)}
    membership = Membership_collection.find_one(query)
    return membership


def get_trainer_by_trainer_id(trainer_id):
    query = {"_id": ObjectId(trainer_id)}
    trainer = Trainer_collection.find_one(query)
    return trainer


def get_schedule_by_schedule_id(schedule_id):
    query = {"_id": ObjectId(schedule_id)}
    schedule = Schedule_collection.find_one(query)
    return schedule


def get_customer_by_customer_id(customer_id):
    query = {"_id": ObjectId(customer_id)}
    customer = Customer_collection.find_one(query)
    return customer


def get_course_by_course_id(course_id):
    query = {"_id": ObjectId(course_id)}
    course = Course_collection.find_one(query)
    return course


def get_number_of_bookings_by_schedule_id(schedule_id):
    query={"schedule_id":ObjectId(schedule_id),"status":"Booked"}
    count=Booking_collection.count_documents(query)
    return count


app.run(debug=True)