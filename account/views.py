from .models import User, UserProfile
from django.contrib.auth.models import Group
from main.models import Reservation, Room, ContactUs
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
import re
import requests


# -----------------------------
# EMAIL VALIDATOR
# -----------------------------
def is_valid_email(email):
    pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    return re.match(pattern, email) is not None

#------------------------------
# National ID Validator
#------------------------------
# def validate_national_id(national_id_x):
#     sabt_url = 'http://127.0.0.1:8000/api/person?format=json'
#     response = requests.get(sabt_url)
#     data = response.json()   # list of persons in dict type
#     for person in data:        # each person in data is one dictionary
#         if person.get('national_id') == str(national_id_x):
#             return True
#     return False


# -----------------------------
# PASSWORD VALIDATOR
# -----------------------------
def is_strong_password(pw):
    if len(pw) < 8:
        return False
    if not any(c.isdigit() for c in pw):
        return False
    if not any(c.islower() for c in pw):
        return False
    return True


# -----------------------------
# REGISTER VIEW
# -----------------------------
def register_view(request):
    if request.method == 'POST':
        
        name = request.POST.get("first_name")
        last_name = request.POST.get("last_name")
        p_1 = request.POST.get("password_1")
        p_2 = request.POST.get("password_2")
        email = request.POST.get("email")
        username = request.POST.get("username")
        phone = request.POST.get("phone")
        national_id = request.POST.get("national_id")
        birthday = request.POST.get("birthday")

        form = [
    name.strip(),        
    last_name.strip(),   
    p_1.strip(),         
    p_2.strip(),         
    email.strip(),       
    username.strip(),
    phone.strip(),
    national_id.strip(),
    birthday.strip()
]



        # ---- fill out the form ----#

        # ---- check all the form ---- #
        if all(f == "" for f in form):
            return render(request, "register.html", {"error": "Pls Fill Out The Form First!"})
        # ---- check eche part of form ----#
        if form[0] == "" :
            return render(request, "register.html", {"error": "You Did not fill out the Name!"})
        if form[1] == "" :
            return render(request, "register.html", {"error": "You Did not fill out the Last Name!"})
        if form[2] == "" :
            return render(request, "register.html", {"error": "You Did not fill out the Password!"})
        if form[3] == "" :
            return render(request, "register.html", {"error": "You Did not fill out the Password!"})        
        if form[4] == "" :
            return render(request, "register.html", {"error": "You Did not fill out the Email!"})
        if form[5] == "" :
            return render(request, "register.html", {"error": "You Did not fill out the Username!"})
        if form[6] == "" :
            return render(request, "register.html", {"error": "You Did not fill out the Phone!"})
        if form[7] == "" :
            return render(request, "register.html", {"error": "You Did not fill out the National ID!"})
        if form[8] == "" :
            return render(request, "register.html", {"error": "You Did not fill out the Birthday!"})


        # --- PASSWORD MATCH ---
        if p_1 != p_2:
            return render(request, "register.html", {"error": "Two passwords do not match!"})

        # --- EMAIL VALIDATION ---
        if not is_valid_email(email):
            return render(request, "register.html", {"error": "Email is not valid!"})

        # --- PASSWORD VALIDATION ---
        if not is_strong_password(p_1):
            return render(request, "register.html", {
                "error": "Password must contain at least 8 chars, a number and a lowercase!"
            })

        # if not validate_national_id(national_id):
        #     return render(request, "register.html", {
        #                     "error": "Sorry Your National ID is not Valid!"
        #                 })

        # --- CHECK USERNAME ---
        try:
            User.objects.get(email=request.POST.get("email"),
                             phone=request.POST.get("phone"),)
            return render(request, "register.html", {"error": "This email or phone number is already selected!"})

        except User.DoesNotExist:
            # --- CREATE THE USER ---
            new_user = User.objects.create_user(
                first_name=request.POST.get('first_name'),
                last_name=request.POST.get('last_name'),
                email=email,
                username=username,
                password=p_1,
                national_id=national_id,
                phone=phone,
                birthday=birthday
            )

            cus_group = Group.objects.get(name='Customer')
            new_user.groups.add(cus_group)

            return redirect('login')

    else:
        return render(request, "register.html")


# -----------------------------
# LOGIN VIEW
# -----------------------------
def login_view(request):

    if request.method == 'POST':
        the_user = authenticate(email=request.POST['email'], 
                                password=request.POST['password'])
        if the_user is not None:
            login(request, the_user)
            # Will do:
            #   is_authenticented = True
            #   last_login = date.now()
            #   add .user (the_user) to the request  >>>  request.user.email
            return redirect('profile')
        else:
            return render(request, 'login.html', {'error': 'The Email Or Password Not Found'})
    else:
        return render(request, 'login.html')

# -----------------------------
# LOGOUT VIEW
# -----------------------------
def logout_view(request):
    logout(request)
    return render(request, "login.html")


# -----------------------------
# PROFILE VIEW
# -----------------------------
def profile_view(request):

    if request.user.groups.filter(name="Customer").exists():
        try:
            new_profile = UserProfile.objects.get(user=request.user)
            return render(request, "Cprofile.html", {
            "that_user": request.user,
            'new_profile':new_profile
        })
        except UserProfile.DoesNotExist:
            return render(request, 'cprofile.html', {'that_user':request.user})

    elif request.user.groups.filter(name="Manager").exists():

        context = {
            "that_user": request.user,
            "total_rooms": Room.objects.count(),
            "available_rooms": Room.objects.filter(is_booked=False).count(),
            "total_reservations": Reservation.objects.count(),
            "active_reservations": Reservation.objects.filter(is_canceled=False).count(),
            "cancelled_reservations": Reservation.objects.filter(is_canceled=True).count(),
            "total_customers": User.objects.filter(groups__name="Customer").count(),
            "contacts": ContactUs.objects.all().order_by("-created_at"),
        }

        return render(request, "Mprofile.html", context)

    return redirect("home")


def add_user_profile_view(request):
    if request.method == "POST":
        UserProfile.objects.update_or_create(
            user=request.user,
            defaults={
                "image": request.FILES.get("image"),
                "address": request.POST.get("address"),
            }
        )
        return redirect("profile")

    return render(request, "add_user_profile.html")