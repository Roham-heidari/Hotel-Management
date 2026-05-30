from django.shortcuts import render, redirect
from .models import Room, Reservation, Food

def home_view(request):
    return render(request, 'home.html')

def about_view(request):
    return render(request, 'about.html')

def contact_view(request):
    return render(request, 'contact.html')

# def room_list(request):
    # if request.method == 'PSOT':
    #     the_key = request.POST['keyword']
    #     all_found_rooms = Room.objects.filter(type=the_key)
    #     return render(request, 'room_list.html', {"all_found_rooms":all_found_rooms})
    # else:
    #     rooms = Room.objects.all()
    #     return render(request, 'room_list.html', {"rooms":rooms})

def room_list(request):
    rooms = Room.objects.all()
    return render(request, 'room_list.html', {"rooms":rooms})

def room_detail(request, slug):
    try:
        room = Room.objects.get(slug=slug)
    except Room.DoesNotExist:
        return render(request, 'room_detail.html', {"error":"Room Not Found"})
    return render(request, 'room_detail.html', {'room':room})

def validate_arrival(arrival):
    try:
        Reservation.objects.get(arrival=arrival)
        return False
    except Reservation.DoesNotExist:
        return True

def cancle_res(request):
    if request.method == "POST":
        Res = Reservation.objects.get(request.user).delete()
        Res.is_canceled = True
    else:
        return render(request, 'dashboard.html')

def reserve_room(request, slug):
    if not request.user.is_authenticated:
        return redirect('register')

    try:
        room = Room.objects.get(slug=slug)
    except Room.DoesNotExist:
        return render(request, 'room_detail.html', {"error":"Room Not Found"})

    error = None
    success = None

    if request.method == 'POST':
        if validate_arrival(request.POST['arrival']):
            Reservation.objects.create(
                        user=request.user,
                        room=room,
                        arrival=request.POST.get('arrival'),
                        departure=request.POST.get('departure'),
                        room_count=request.POST.get('room_count', 1),
                        first_name=request.POST.get('first_name'),
                        last_name=request.POST.get('last_name'),
                        birth_date=request.POST.get('birth_date'),
                        email=request.POST.get('email'),
                        phone=request.POST.get('phone'),
                        national_id=request.POST.get('national_id'),
                        salutation=request.POST.get('salutation'),
                        )
            success = "Reservation successfully created!" 
            room.is_booked = True
            room.save()
        else:
            return render(request, 'reservation.html', {'error':'This Room Was Reserved at This Date!', 'success':success, 'room':room})

    return render(request, 'reservation.html', {'error': error, 'success': success, 'room':room})

def dashboard_view(request):
    if request.user.is_authenticated:
        reservation = Reservation.objects.filter(user=request.user)
        return render(request, 'dashboard.html', {'reservation':reservation})
    else:
        return redirect('account/login')       
    
def food_view(request):
    food = Food.objects.all()
    return render(request, 'food_menu.html', {'food':food})

def cinema_view(request):
    return render(request, 'cinema.html')

def pool_view(request):
    return render(request, 'pool.html')

def gym_view(request):
    return render(request, 'gym.html')

def game_view(request):
    return render(request, 'game_zone.html')