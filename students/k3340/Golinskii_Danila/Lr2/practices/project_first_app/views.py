from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import CarForm, OwnerForm
from .models import Car

Owner = get_user_model()


def owner_list(request):
    owners = Owner.objects.filter(is_staff=False).annotate(car_count=Count("cars", distinct=True))
    query = request.GET.get("q", "").strip()
    if query:
        owners = owners.filter(
            Q(first_name__icontains=query) | Q(last_name__icontains=query) | Q(username__icontains=query)
        )
    status = request.GET.get("status")
    if status == "linked":
        owners = owners.filter(car_count__gt=0)
    if status == "free":
        owners = owners.filter(car_count=0)
    return render(request, "owners.html", {
        "owners": owners.prefetch_related("licenses").order_by("last_name", "first_name", "pk"),
        "heading": "Владельцы",
        "create_url": "owner_create",
        "action": "Добавить владельца",
        "search_hint": "Имя, фамилия или логин",
        "filter_all": "Все владельцы",
        "linked": "С автомобилем",
        "free": "Без автомобиля",
    })


def owner_detail(request, owner_id):
    owner = get_object_or_404(Owner, pk=owner_id, is_staff=False)
    return render(request, "owner.html", {
        "owner": owner,
        "history": owner.ownerships.select_related("car"),
        "show_private": request.user.is_staff or request.user == owner,
    })


def owner_create(request):
    form = OwnerForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        owner = form.save()
        messages.success(request, "Владелец добавлен в реестр.")
        return redirect(owner)
    return render(request, "form.html", {"form": form, "title": "Новый владелец"})


class CarListView(ListView):
    model = Car
    template_name = "cars.html"
    context_object_name = "cars"
    extra_context = {
        "heading": "Автомобили",
        "create_url": "car_create",
        "action": "Добавить автомобиль",
        "search_hint": "Марка, модель или госномер",
        "filter_all": "Все автомобили",
        "linked": "С владельцем",
        "free": "Без владельца",
    }

    def get_queryset(self):
        cars = Car.objects.annotate(owner_count=Count("owners", distinct=True))
        query = self.request.GET.get("q", "").strip()
        if query:
            cars = cars.filter(
                Q(plate__icontains=query) | Q(brand__icontains=query) | Q(model__icontains=query)
            )
        status = self.request.GET.get("status")
        if status == "linked":
            cars = cars.filter(owner_count__gt=0)
        if status == "free":
            cars = cars.filter(owner_count=0)
        return cars.order_by("brand", "model", "plate")


class CarDetailView(DetailView):
    model = Car
    template_name = "car.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["history"] = self.object.ownerships.select_related("owner")
        return context


class CarCreateView(SuccessMessageMixin, CreateView):
    model = Car
    form_class = CarForm
    template_name = "form.html"
    extra_context = {"title": "Новый автомобиль"}
    success_message = "Автомобиль добавлен в реестр."


class CarUpdateView(SuccessMessageMixin, UpdateView):
    model = Car
    form_class = CarForm
    template_name = "form.html"
    extra_context = {"title": "Редактирование автомобиля"}
    success_message = "Изменения сохранены."


class CarDeleteView(DeleteView):
    model = Car
    template_name = "delete.html"
    success_url = reverse_lazy("car_list")
    http_method_names = ["get", "post", "head", "options"]

    def delete(self, request, *args, **kwargs):
        response = super().delete(request, *args, **kwargs)
        messages.success(request, "Автомобиль удалён.")
        return response
