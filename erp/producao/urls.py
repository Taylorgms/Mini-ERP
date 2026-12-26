from django.urls import path
from . import views


urlpatterns = [
    path('', views.home, name='home'),
    path('anuncio/novo/', views.create_anuncio, name='create_anuncio'),
    # Itens
    path('itens/', views.list_itens, name='list_itens'),
    path('itens/cadastrar/', views.create_item, name='create_item'),

    # Estoques
    path('estoques/', views.list_estoques, name='list_estoques'),
    path('estoques/cadastrar/', views.create_estoque, name='create_estoque'),

    # Itens em estoque
    path('estoque-itens/', views.list_estoque_items, name='list_estoque_itens'),
    path(
        'estoques/itens/cadastrar/',
        views.create_item_estoque,
        name='create_item_estoque'
    ),
]
