from django.test import TestCase
from django.urls import reverse

from .models import Room, Food
from account.models import User


# ------------ TDD (Test Driven Development)

class TestModel(TestCase):

    def test_room(self):

        room = Room.objects.create(
            type='VIP',
            number=101,
            area_by_meter=50,
            picture='images/test.jpg',
            price=1000,
            description='Nice Room',
            slug='vip-room'
        )

        the_room = Room.objects.get(pk=room.id)

        self.assertEqual(the_room.type, 'VIP')
        self.assertEqual(the_room.number, 101)
        self.assertEqual(the_room.area_by_meter, 50)
        self.assertEqual(the_room.price, 1000)
        self.assertEqual(the_room.slug, 'vip-room')

    def test_food(self):

        food = Food.objects.create(
            type='Pizza',
            image='images/pizza.jpg',
            price=20,
            description='Italian Pizza'
        )

        the_food = Food.objects.get(pk=food.id)

        self.assertEqual(the_food.type, 'Pizza')
        self.assertEqual(the_food.price, 20)


class TestView(TestCase):

    def setUp(self):

        self.room = Room.objects.create(
            type='VIP',
            number=101,
            area_by_meter=50,
            picture='images/test.jpg',
            price=1000,
            description='Nice Room',
            slug='vip-room'
        )

    def test_home_get(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)

    def test_about_get(self):
        response = self.client.get(reverse('about'))
        self.assertEqual(response.status_code, 200)

    def test_contact_get(self):
        response = self.client.get(reverse('contact'))
        self.assertEqual(response.status_code, 200)

    def test_rooms_get(self):
        response = self.client.get(reverse('rooms'))
        self.assertEqual(response.status_code, 200)

    def test_room_detail_get(self):
        response = self.client.get(
            reverse('room_detail', args=[self.room.slug])
        )
        self.assertEqual(response.status_code, 200)

    def test_food_get(self):
        response = self.client.get(reverse('food'))
        self.assertEqual(response.status_code, 200)

    def test_cinema_get(self):
        response = self.client.get(reverse('cinema'))
        self.assertEqual(response.status_code, 200)

    def test_pool_get(self):
        response = self.client.get(reverse('pool'))
        self.assertEqual(response.status_code, 200)

    def test_gym_get(self):
        response = self.client.get(reverse('gym'))
        self.assertEqual(response.status_code, 200)

    def test_game_room_get(self):
        response = self.client.get(reverse('game_room'))
        self.assertEqual(response.status_code, 200)


class TestUrl(TestCase):

    def test_url_home(self):
        response = self.client.get(reverse('home'))
        self.assertNotEqual(response.status_code, 404)

    def test_url_about(self):
        response = self.client.get(reverse('about'))
        self.assertNotEqual(response.status_code, 404)

    def test_url_contact(self):
        response = self.client.get(reverse('contact'))
        self.assertNotEqual(response.status_code, 404)

    def test_url_rooms(self):
        response = self.client.get(reverse('rooms'))
        self.assertNotEqual(response.status_code, 404)

    def test_url_food(self):
        response = self.client.get(reverse('food'))
        self.assertNotEqual(response.status_code, 404)

    def test_url_cinema(self):
        response = self.client.get(reverse('cinema'))
        self.assertNotEqual(response.status_code, 404)

    def test_url_pool(self):
        response = self.client.get(reverse('pool'))
        self.assertNotEqual(response.status_code, 404)

    def test_url_gym(self):
        response = self.client.get(reverse('gym'))
        self.assertNotEqual(response.status_code, 404)

    def test_url_game_room(self):
        response = self.client.get(reverse('game_room'))
        self.assertNotEqual(response.status_code, 404)
