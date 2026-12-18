import csv
from datetime import date

from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Avg, Count, Sum
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import BookingForm, ReviewForm
from .models import Booking, MenuItem, Package, Review


def home(request):
    packages = Package.objects.prefetch_related("items")
    data = [{"id": p.id, "name": p.name, "price": p.price_per_head, "min": p.min_guests} for p in packages]
    items = MenuItem.objects.filter(available=True)
    sections = [
        ("Vegetarian", items.filter(is_veg=True).exclude(category__in=["dessert", "drink"])),
        ("Non-vegetarian", items.filter(is_veg=False)),
        ("Desserts", items.filter(category="dessert")),
        ("Drinks", items.filter(category="drink")),
    ]
    approved = Review.objects.filter(approved=True)
    agg = approved.aggregate(avg=Avg("rating"), n=Count("id"))
    return render(request, "catering/home.html", {
        "packages": packages, "package_data": data, "sections": sections,
        "reviews": approved[:6], "review_count": agg["n"],
        "review_avg": round(agg["avg"], 1) if agg["avg"] else None,
        "event_choices": Booking.EVENTS,
    })


def menu(request):
    items = MenuItem.objects.filter(available=True)
    return render(request, "catering/menu.html", {"items": items, "categories": MenuItem.CATEGORIES})


def book(request):
    if request.method == "POST":
        form = BookingForm(request.POST)
        if form.is_valid():
            booking = form.save()
            return redirect("booked", pk=booking.pk)
    else:
        initial = {k: request.GET[k] for k in ("package", "guests") if k in request.GET}
        form = BookingForm(initial=initial)
    return render(request, "catering/book.html", {"form": form})


def booked(request, pk):
    return render(request, "catering/booked.html", {"booking": get_object_or_404(Booking, pk=pk)})


EXTRAS = [
    {"id": "drink", "label": "Welcome drinks", "type": "guest", "price": 40},
    {"id": "counter", "label": "Live dosa counter", "type": "guest", "price": 60},
    {"id": "dessert", "label": "Extra dessert", "type": "guest", "price": 50},
    {"id": "crockery", "label": "Steel plates and glasses", "type": "guest", "price": 15},
    {"id": "staff", "label": "Serving staff (1 per 25 guests)", "type": "staff", "price": 800},
    {"id": "decor", "label": "Stage and table decoration", "type": "flat", "price": 5000},
    {"id": "transport", "label": "Transport and setup", "type": "flat", "price": 2000},
]


def calculator(request):
    return render(request, "catering/calculator.html",
                  {"packages": Package.objects.all(), "extras": EXTRAS})


def planner(request):
    return render(request, "catering/planner.html")


@require_POST
def review(request):
    form = ReviewForm(request.POST)
    if form.is_valid():
        form.save()
        messages.success(request, "Thank you! Your review will appear once we approve it.")
    else:
        messages.error(request, "Please add your name, a star rating and a comment.")
    return redirect("/#reviews")
    

def _month_start(d, offset=0):
    m = d.month - 1 + offset
    return date(d.year + m // 12, m % 12 + 1, 1)


@staff_member_required
def dashboard(request):
    today = date.today()
    qs = Booking.objects.all()
    this_month = qs.filter(event_date__gte=_month_start(today), event_date__lt=_month_start(today, 1))
    confirmed = this_month.filter(status="confirmed")
    waiting = this_month.filter(status="new")
    stats = {
        "month_total": this_month.exclude(status="cancelled").count(),
        "month_confirmed": confirmed.count(),
        "month_new": waiting.count(),
        "month_revenue": confirmed.aggregate(s=Sum("estimate"))["s"] or 0,
        "pipeline": waiting.aggregate(s=Sum("estimate"))["s"] or 0,
    }

    chart = []
    for off in range(-2, 4):
        a, b = _month_start(today, off), _month_start(today, off + 1)
        total = qs.filter(status="confirmed", event_date__gte=a, event_date__lt=b) \
                  .aggregate(s=Sum("estimate"))["s"] or 0
        chart.append({"label": a.strftime("%b %Y"), "value": total, "current": off == 0})
    top = max([c["value"] for c in chart] + [1])
    for c in chart:
        c["pct"] = round(c["value"] * 100 / top)

    status = {"new": 0, "confirmed": 0, "cancelled": 0}
    for row in qs.values("status").annotate(n=Count("id")):
        status[row["status"]] = row["n"]

    upcoming = (qs.filter(event_date__gte=today).exclude(status="cancelled")
                .select_related("package").order_by("event_date")[:8])
    return render(request, "catering/dashboard.html", {
        "stats": stats, "chart": chart, "status": status, "upcoming": upcoming,
        "month_label": today.strftime("%B %Y"),
    })


def _safe(value):
    """Stop spreadsheet apps from running text like =CMD() that a customer typed."""
    text = str(value)
    return "'" + text if text[:1] in ("=", "+", "-", "@") else text


@staff_member_required
def export_bookings(request):
    today = date.today()
    qs = Booking.objects.select_related("package").order_by("event_date")
    name = "all"
    if request.GET.get("month") == "current":
        qs = qs.filter(event_date__gte=_month_start(today), event_date__lt=_month_start(today, 1))
        name = today.strftime("%Y-%m")
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = f'attachment; filename="bookings-{name}.csv"'
    response.write("\ufeff")  # lets Excel read the file as UTF-8
    w = csv.writer(response)
    w.writerow(["ID", "Name", "Phone", "Email", "Event", "Event date", "Guests",
                "Package", "Estimate (INR)", "Status", "Message", "Created"])
    for b in qs:
        w.writerow([b.pk, _safe(b.name), _safe(b.phone), _safe(b.email), b.get_event_type_display(),
                    b.event_date.isoformat(), b.guests, b.package.name if b.package else "",
                    b.estimate, b.get_status_display(), _safe(b.message), b.created.strftime("%Y-%m-%d %H:%M")])
    return response