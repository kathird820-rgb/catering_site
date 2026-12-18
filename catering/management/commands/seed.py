from django.core.management.base import BaseCommand
from catering.models import MenuItem, Package

ITEMS = [
    ("starter", "Paneer tikka", "Charred cottage cheese, mint chutney", True, "🧀"),
    ("starter", "Veg spring rolls", "Crisp rolls with sweet chilli dip", True, "🥟"),
    ("starter", "Chicken 65", "Spiced, curry-leaf fried chicken", False, "🍗"),
    ("starter", "Fish fingers", "Crumbed fish, tartare", False, "🐟"),
    ("main", "Paneer butter masala", "Creamy tomato gravy", True, "🍛"),
    ("main", "Veg kurma", "Coconut-based mixed vegetables", True, "🥘"),
    ("main", "Chicken chettinad", "Pepper-forward Tamil classic", False, "🍗"),
    ("main", "Mutton biryani", "Dum-cooked, with raita", False, "🍚"),
    ("main", "Dal tadka", "Yellow lentils, ghee tempering", True, "🍲"),
    ("rice", "Veg pulao", "Basmati with whole spices", True, "🍚"),
    ("rice", "Butter naan", "Tandoor-baked", True, "🫓"),
    ("rice", "Malabar parotta", "Flaky layered bread", True, "🥞"),
    ("dessert", "Gulab jamun", "Warm, rose-syrup soaked", True, "🍮"),
    ("dessert", "Kesari", "Semolina, saffron and cashew", True, "🍯"),
    ("dessert", "Ice cream", "Vanilla and mango", True, "🍨"),
    ("drink", "Masala soda", "Lime, black salt, spice", True, "🥤"),
    ("drink", "Filter coffee", "Decoction with frothy milk", True, "☕"),
    ("drink", "Rose milk", "Chilled, basil seeds", True, "🥛"),
]
PACKAGES = [
    ("Classic Veg Buffet", "Everyday celebrations", 350, 30,
     ["Veg spring rolls", "Veg kurma", "Dal tadka", "Veg pulao", "Butter naan", "Gulab jamun", "Masala soda"]),
    ("Festive Feast", "Veg and non-veg, full spread", 650, 50,
     ["Paneer tikka", "Chicken 65", "Paneer butter masala", "Chicken chettinad", "Veg pulao",
      "Malabar parotta", "Kesari", "Ice cream", "Filter coffee"]),
    ("Grand Wedding Table", "Our largest spread", 1100, 100, [i[1] for i in ITEMS]),
]


class Command(BaseCommand):
    help = "Load sample menu and packages"

    def handle(self, *args, **opts):
        for cat, name, desc, veg, emoji in ITEMS:
            MenuItem.objects.update_or_create(
                name=name, defaults=dict(category=cat, description=desc, is_veg=veg, emoji=emoji))
        for name, tag, price, mn, names in PACKAGES:
            p, _ = Package.objects.get_or_create(
                name=name, defaults=dict(tagline=tag, price_per_head=price, min_guests=mn))
            p.items.set(MenuItem.objects.filter(name__in=names))
        self.stdout.write(self.style.SUCCESS("Sample data loaded."))