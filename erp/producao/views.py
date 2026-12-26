from django.db.models import Q, Sum
from django.shortcuts import render, redirect
from .models import Item, Estoque, ItemEstoque, Anuncio
from .forms import ItemForm, EstoqueForm, ItemEstoqueForm, AnuncioForm

def home(request):
    busca = request.GET.get('q', '').strip()

    anuncios = (
        Anuncio.objects
        .filter(ativo=True)
        .select_related('item__unidade')
        .order_by('-criado_em')
    )

    if busca:
        anuncios = anuncios.filter(
            Q(titulo__icontains=busca) | Q(item__codigo__icontains=busca)
        )

    # Quantidade total de cada item somando todos os estoques
    totais = {
        linha['item_id']: linha['total']
        for linha in ItemEstoque.objects
            .values('item_id')
            .annotate(total=Sum('quantidade'))
    }

    anuncios = list(anuncios)
    for anuncio in anuncios:
        anuncio.total_estoque = totais.get(anuncio.item_id) or 0

    content = {
        'title': 'ERP - Catálogo',
        'anuncios': anuncios,
        'busca': busca,
    }
    return render(request, 'home.html', content)

    


def list_itens(request):
    itens = Item.objects.select_related('unidade').order_by('codigo')

    content = {
        'title': 'ERP - Itens',
        'itens': itens
    }
    return render(request, 'items.html', content)


def list_estoques(request):
    estoques = Estoque.objects.all().order_by('codigo')

    content = {
        'title': 'ERP - Estoques',
        'estoques': estoques
    }
    return render(request, 'estoques.html', content)


def list_estoque_items(request):
    estoques = Estoque.objects.prefetch_related(
        'vinculos_item__item__unidade'
    ).order_by('codigo')

    # Só os itens que ainda não estão vinculados a nenhum estoque
    itens = (
        Item.objects
        .select_related('unidade')
        .filter(estoques__isnull=True)
        .order_by('codigo')
    )

    content = {
        'title': 'ERP - Estoques',
        'estoques': estoques,
        'itens': itens
    }

    return render(request, 'estoque_items.html', content)


def create_item(request):

    if request.method == 'POST':
        form = ItemForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('list_estoque_itens')

    else:
        form = ItemForm()

    content = {
        'title': 'ERP - Cadastrar item',
        'form': form,
        'url_cancelar': 'list_estoque_itens'
    }

    return render(request, 'cadastro.html', content)


def create_estoque(request):

    if request.method == 'POST':
        form = EstoqueForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('list_estoque_itens')

    else:
        form = EstoqueForm()

    content = {
        'title': 'ERP - Cadastrar estoque',
        'form': form,
        'url_cancelar': 'list_estoque_itens'
    }

    return render(request, 'cadastro.html', content)



def create_item_estoque(request):

    if request.method == 'POST':
        form = ItemEstoqueForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('list_estoque_itens')

    else:
        itens = (
            Item.objects
            .select_related('unidade')
            .filter(estoques__isnull=True)
            .order_by('codigo')
        )

        form = ItemEstoqueForm()
        form.fields['item'].queryset = itens


    content = {
        'title': 'ERP - Vincular item ao estoque',
        'form': form,
        'url_cancelar': 'list_estoque_itens'
    }

    return render(request, 'cadastro.html', content)

def create_anuncio(request):

    if request.method == 'POST':
        form = AnuncioForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('home')

    else:
        form = AnuncioForm()

    content = {
        'title': 'ERP - Criar anúncio',
        'form': form,
        'url_cancelar': 'list_estoque_itens',
    }
    return render(request, 'cadastro.html', content)