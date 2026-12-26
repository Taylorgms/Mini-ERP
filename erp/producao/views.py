from django.contrib import messages
from django.db.models import Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from .models import Item, Estoque, ItemEstoque, Anuncio
from .forms import NovoItemForm, EstoqueForm, ItemEstoqueForm, AnuncioForm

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
        form = NovoItemForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('list_estoque_itens')

    else:
        form = NovoItemForm()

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
        form = AnuncioForm(request.POST, request.FILES)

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


def list_anuncios(request):
    content = {
        'title': 'ERP - Anúncios',
        'anuncios': Anuncio.objects.select_related('item').order_by('titulo'),
    }
    return render(request, 'anuncios.html', content)


# ---------- Editar e excluir ----------

def tela_de_volta(request, padrao):
    """Quem veio da tela Itens por Estoque (?de=estoque) volta para ela."""
    return 'list_estoque_itens' if request.GET.get('de') == 'estoque' else padrao


def editar(request, pk, model, form_class, titulo, voltar):
    """Tela de edição usada por itens, estoques, quantidades e anúncios."""
    voltar = tela_de_volta(request, voltar)
    objeto = get_object_or_404(model, pk=pk)
    form = form_class(request.POST or None, request.FILES or None, instance=objeto)

    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Alterações salvas.')
        return redirect(voltar)

    content = {
        'title': f'ERP - {titulo}',
        'form': form,
        'url_cancelar': voltar,
    }
    return render(request, 'cadastro.html', content)


def excluir(request, pk, model, titulo, voltar, aviso=''):
    """Pede confirmação e só exclui quando o formulário é enviado (POST)."""
    voltar = tela_de_volta(request, voltar)
    objeto = get_object_or_404(model, pk=pk)

    if request.method == 'POST':
        objeto.delete()
        messages.success(request, 'Excluído com sucesso.')
        return redirect(voltar)

    content = {
        'title': f'ERP - {titulo}',
        'objeto': objeto,
        'aviso': aviso,
        'url_cancelar': voltar,
    }
    return render(request, 'confirmar_exclusao.html', content)
