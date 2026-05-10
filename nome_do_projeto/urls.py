"""
Definições de URL para o projeto nome_do_projeto.
(Este é o arquivo nome_do_projeto/urls.py)
"""
from django.contrib import admin
from django.urls import path, include  # <-- 1. Você precisa adicionar o 'include' aqui

urlpatterns = [
    path('admin/', admin.site.urls),

    # 2. Adicione esta linha para conectar ao seu app 'interpreter'
    # Ela diz: "Qualquer URL que comece com 'interpreter/'...
    # ...deve ser gerenciada pelo arquivo 'urls.py' do app 'interpreter'."
    path('interpreter/', include('interpreter.urls')),

    # 3. O tutorial também sugeriu esta linha. Ela faz com que a página
    # inicial do site (o 'caminho vazio') também leve ao seu app.
    path('', include('interpreter.urls')),
]