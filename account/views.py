from django.contrib.auth.models import User
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
import re


# -----------------------------
# EMAIL VALIDATOR
# -----------------------------
def is_valid_email(email):
    pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    return re.match(pattern, email) is not None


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

        form = [
    name.strip(),        
    last_name.strip(),   
    p_1.strip(),         
    p_2.strip(),         
    email.strip(),       
    username.strip()     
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


        # --- PASSWORD MATCH ---
        if p_1 != p_2:
            return render(request, "register.html", {"error": "Two passwords do not match!"})

        # --- EMAIL VALIDATION ---
        if not is_valid_email(email):
            return render(request, "register.html", {"error": "Two passwords do not match!"})

        # --- PASSWORD VALIDATION ---
        if not is_strong_password(p_1):
            return render(request, "register.html", {
                "error": "Password must contain at least 8 chars, a number and a lowercase!"
            })

        # --- CHECK USERNAME ---
        try:
            User.objects.get(username=username)
            return render(request, "register.html", {"error": "This username is already selected!"})

        except User.DoesNotExist:
            # --- CREATE THE USER ---
            new_user = User.objects.create_user(
                first_name=request.POST.get('first_name'),
                last_name=request.POST.get('last_name'),
                email=email,
                username=username,
                password=p_1
            )

            return redirect('login')

    else:
        return render(request, "register.html")


# -----------------------------
# LOGIN VIEW
# -----------------------------
def login_view(request):

    if request.method == 'POST':
        the_user = authenticate(username=request.POST['username'], 
                                password=request.POST['password'])
        if the_user is not None:
            login(request, the_user)
            # Will do:
            #   is_authenticented = True
            #   last_login = date.now()
            #   add .user (the_user) to the request  >>>  request.user.email
            return redirect('profile')
        else:
            return render(request, 'login.html', {'error': 'The Username Or Password Not Found'})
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
    that_user = request.user
    return render(request, "profile.html", {"that_user": that_user})

