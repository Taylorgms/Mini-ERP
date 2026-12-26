from django.urls import path
from . import views
from .forms import AnuncioForm, EstoqueForm, ItemForm, QuantidadeForm
from .models import Anuncio, Estoque, Item, ItemEstoque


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

    # Anúncios
    path('anuncios/', views.list_anuncios, name='list_anuncios'),

    # Editar e excluir
    path('itens/<int:pk>/editar/', views.editar, {
        'model': Item, 'form_class': ItemForm,
        'titulo': 'Editar item', 'voltar': 'list_itens',
    }, name='edit_item'),
    path('itens/<int:pk>/excluir/', views.excluir, {
        'model': Item, 'titulo': 'Excluir item', 'voltar': 'list_itens',
        'aviso': 'O anúncio e as quantidades deste item nos estoques também serão excluídos.',
    }, name='delete_item'),
    path('estoques/<int:pk>/editar/', views.editar, {
        'model': Estoque, 'form_class': EstoqueForm,
        'titulo': 'Editar estoque', 'voltar': 'list_estoques',
    }, name='edit_estoque'),
    path('estoques/<int:pk>/excluir/', views.excluir, {
        'model': Estoque, 'titulo': 'Excluir estoque', 'voltar': 'list_estoques',
        'aviso': 'As quantidades guardadas neste estoque também serão excluídas. Os itens continuam cadastrados.',
    }, name='delete_estoque'),
    path('estoques/itens/<int:pk>/editar/', views.editar, {
        'model': ItemEstoque, 'form_class': QuantidadeForm,
        'titulo': 'Editar quantidade em estoque', 'voltar': 'list_estoque_itens',
    }, name='edit_item_estoque'),
    path('estoques/itens/<int:pk>/excluir/', views.excluir, {
        'model': ItemEstoque, 'titulo': 'Excluir quantidade em estoque', 'voltar': 'list_estoque_itens',
        'aviso': 'O item continua cadastrado, só sai deste estoque.',
    }, name='delete_item_estoque'),
    path('anuncios/<int:pk>/editar/', views.editar, {
        'model': Anuncio, 'form_class': AnuncioForm,
        'titulo': 'Editar anúncio', 'voltar': 'list_anuncios',
    }, name='edit_anuncio'),
    path('anuncios/<int:pk>/excluir/', views.excluir, {
        'model': Anuncio, 'titulo': 'Excluir anúncio', 'voltar': 'list_anuncios',
    }, name='delete_anuncio'),
]
