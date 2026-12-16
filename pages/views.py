from django.http import HttpResponse

from .layout import page


def home(request):
    return HttpResponse(page(
        "Поиск потерянных животных",
        "<p>Доска объявлений о потерянных и найденных питомцах.</p>"
        "<a href='/listings/'>Открыть объявления</a>",
    ))


def about(request):
    return HttpResponse(page(
        "О проекте",
        "<p>Жители района публикуют объявления и обмениваются откликами.</p>",
    ))
