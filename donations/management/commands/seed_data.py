"""Seed the database with demo data for SaveBite."""
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
import random

from accounts.models import User
from donations.models import FoodCategory, Donation, NGO


CATEGORIES = [
    ('Cooked Food', 'Freshly cooked meals and dishes'),
    ('Raw Vegetables', 'Fresh vegetables from farms and gardens'),
    ('Packaged Food', 'Sealed and packaged non-perishables'),
    ('Dairy Products', 'Milk, cheese, yoghurt etc.'),
    ('Bakery Items', 'Bread, cakes, pastries'),
    ('Fruits', 'Fresh seasonal fruits'),
    ('Beverages', 'Juices, bottled water, drinks'),
]

DONORS = [
    ('hotel_paradise', 'hotel@paradise.com', 'Hotel Paradise', 'Bhubaneswar, Odisha'),
    ('green_canteen', 'green@canteen.com', 'Green Canteen', 'Cuttack, Odisha'),
    ('ananya_home', 'ananya@home.com', 'Ananya Home Kitchen', 'Puri, Odisha'),
    ('raj_restaurant', 'raj@restaurant.com', 'Raj Restaurant', 'Kolkata, WB'),
]

RECIPIENTS = [
    ('ngo_helper', 'ngo@helper.com', 'NGO Helper'),
    ('shelter_hope', 'shelter@hope.com', 'Shelter of Hope'),
]

DONATIONS_DATA = [
    ('Veg Biryani', 'Cooked Food', 25, 2, 8),
    ('White Rice', 'Cooked Food', 30, 3, 12),
    ('Dal Tadka', 'Cooked Food', 15, 1, 6),
    ('Fresh Tomatoes', 'Raw Vegetables', 20, 1, 48),
    ('Bread Loaves', 'Bakery Items', 10, 2, 24),
    ('Milk Packets', 'Dairy Products', 12, 1, 10),
    ('Bananas', 'Fruits', 8, 3, 36),
    ('Fruit Juice Bottles', 'Beverages', 18, 4, 72),
    ('Paneer Tikka', 'Cooked Food', 6, 2, 5),
    ('Mixed Salad', 'Raw Vegetables', 14, 1, 18),
    ('Biscuit Packets', 'Packaged Food', 30, 5, 96),
    ('Idli & Sambar', 'Cooked Food', 40, 3, 7),
]


class Command(BaseCommand):
    help = 'Seed database with demo data'

    def handle(self, *args, **options):
        self.stdout.write('🌱 Seeding SaveBite demo data...')

        # Categories
        for name, desc in CATEGORIES:
            cat, created = FoodCategory.objects.get_or_create(name=name, defaults={'description': desc})
            if created:
                self.stdout.write(f'  ✔ Category: {name}')

        # Donors
        donor_users = []
        for uname, email, address, _ in DONORS:
            user, created = User.objects.get_or_create(
                username=uname,
                defaults={'email': email, 'role': 'donor', 'address': address, 'is_verified': True}
            )
            if created:
                user.set_password('demo1234')
                user.save()
                self.stdout.write(f'  ✔ Donor: {uname}')
            donor_users.append(user)

        # Recipients
        for uname, email, addr in RECIPIENTS:
            user, created = User.objects.get_or_create(
                username=uname,
                defaults={'email': email, 'role': 'recipient', 'address': addr, 'is_verified': True}
            )
            if created:
                user.set_password('demo1234')
                user.save()
                self.stdout.write(f'  ✔ Recipient: {uname}')

        # NGO
        ngo_user, _ = User.objects.get_or_create(
            username='ngo_helper',
        )
        NGO.objects.get_or_create(
            user=ngo_user,
            defaults={
                'organization_name': 'NGO Helper Foundation',
                'registration_no': 'NGO-OD-2023-001',
                'service_area': 'Bhubaneswar',
                'capacity': 100,
                'is_active': True,
            }
        )

        # Donations
        statuses = ['pending', 'pending', 'pending', 'matched', 'collected']
        for food_name, cat_name, qty, hours_prepared, hours_expiry in DONATIONS_DATA:
            if not Donation.objects.filter(food_name=food_name).exists():
                cat = FoodCategory.objects.get(name=cat_name)
                donor = random.choice(donor_users)
                now = timezone.now()
                status = random.choice(statuses)
                Donation.objects.create(
                    donor=donor,
                    category=cat,
                    food_name=food_name,
                    quantity=qty,
                    prepared_at=now - timedelta(hours=hours_prepared),
                    expiry_time=now + timedelta(hours=hours_expiry),
                    pickup_address=donor.address or 'Bhubaneswar, Odisha',
                    status=status,
                )
                self.stdout.write(f'  ✔ Donation: {food_name} ({qty} kg) [{status}]')

        self.stdout.write(self.style.SUCCESS('\n✅ Demo data seeded successfully!'))
        self.stdout.write('   Donor login:    username=hotel_paradise  password=demo1234')
        self.stdout.write('   Recipient login: username=ngo_helper      password=demo1234')
