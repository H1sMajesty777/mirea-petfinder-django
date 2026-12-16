from django.utils.html import escape


def page(title, content):
    return (
        '<!doctype html><html lang="ru"><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f"<title>{escape(title)}</title>"
        "<style>body{font:18px system-ui;margin:2rem auto;max-width:48rem;"
        "padding:0 1rem;color:#203643}nav a{margin-right:1rem}</style>"
        f"<nav><a href='/'>Главная</a><a href='/listings/'>Объявления</a>"
        f"<a href='/about/'>О проекте</a></nav><main><h1>{escape(title)}</h1>"
        f"{content}</main></html>"
    )
