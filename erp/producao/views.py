import unicodedata

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from .models import Item, Estoque, ItemEstoque, Anuncio
from .forms import NovoItemForm, EstoqueForm, ItemEstoqueForm, AnuncioForm

ORDENS = {
    'nome': ('Nome (A a Z)', lambda a: sem_acento(a.titulo), False),
    'menor': ('Menor preço', lambda a: a.preco, False),
    'maior': ('Maior preço', lambda a: a.preco, True),
    'recentes': ('Mais recentes', lambda a: a.criado_em, True),
}


def sem_acento(texto):
    """'Maçã' vira 'maca', para a busca achar com ou sem acento."""
    decomposto = unicodedata.normalize('NFD', texto.casefold())
    return ''.join(letra for letra in decomposto if not unicodedata.combining(letra))


def filtrar_anuncios(request, anuncios):
    """Aplica a busca e a categoria da URL. A categoria é o tipo de estoque do item."""
    busca = request.GET.get('q', '').strip()
    categoria = request.GET.get('categoria', '')

    anuncios = list(
        anuncios
        .select_related('item__unidade')
        .prefetch_related('item__vinculos_estoque__estoque')
    )

    for anuncio in anuncios:
        vinculos = anuncio.item.vinculos_estoque.all()
        anuncio.total_estoque = sum(v.quantidade for v in vinculos)
        anuncio.categorias = sorted({v.estoque for v in vinculos}, key=lambda e: e.descricao)

    if busca:
        procurado = sem_acento(busca)
        anuncios = [
            a for a in anuncios
            if procurado in sem_acento(f'{a.titulo} {a.item.codigo} {a.item.descricao}')
        ]

    # Quem está disponível aparece antes de quem acabou
    anuncios.sort(key=lambda a: (a.total_estoque <= 0, sem_acento(a.titulo)))

    secoes = {}
    for anuncio in anuncios:
        for estoque in anuncio.categorias:
            secoes.setdefault(estoque.codigo, {
                'codigo': estoque.codigo, 'nome': estoque.descricao, 'anuncios': [],
            })['anuncios'].append(anuncio)
    secoes = sorted(secoes.values(), key=lambda secao: sem_acento(secao['nome']))

    sem_categoria = [a for a in anuncios if not a.categorias]
    if sem_categoria:
        secoes.append({'codigo': 'outros', 'nome': 'Outros', 'anuncios': sem_categoria})

    total = len(anuncios)
    if categoria:
        atual = next((s for s in secoes if s['codigo'] == categoria), None)
        anuncios = atual['anuncios'] if atual else []

    return {
        'anuncios': anuncios,
        'secoes': secoes,
        'total': total,
        'busca': busca,
        'categoria': categoria,
    }


def home(request):
    content = filtrar_anuncios(request, Anuncio.objects.filter(ativo=True))
    ordem = request.GET.get('ordem', '')

    if ordem in ORDENS:
        _, chave, inverter = ORDENS[ordem]
        content['anuncios'] = sorted(content['anuncios'], key=chave, reverse=inverter)
    else:
        ordem = ''

    content.update({
        'title': 'ERP - Store',
        'ordem': ordem,
        'ordens': [(codigo, dados[0]) for codigo, dados in ORDENS.items()],
        # Sem filtro nenhum, a loja aparece dividida por categoria
        'por_secao': not (content['busca'] or content['categoria'] or ordem),
    })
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


# ---------- Criar ----------

# Nome de cada tela, para o caminho no topo da página
TELAS = {
    'list_itens': 'Itens',
    'list_estoques': 'Tipos de Estoque',
    'list_estoque_itens': 'Itens por Estoque',
    'list_anuncios': 'Anúncios',
}


def tela_de_volta(request, padrao):
    """Quem veio da tela Itens por Estoque (?de=estoque) volta para ela."""
    return 'list_estoque_itens' if request.GET.get('de') == 'estoque' else padrao


def criar(request, form, titulo, voltar, aviso):
    """Tela de cadastro. "Salvar e criar outro" abre o mesmo formulário vazio."""
    voltar = tela_de_volta(request, voltar)

    if request.method == 'POST' and form.is_valid():
        objeto = form.save()
        messages.success(request, aviso.format(objeto))
        if 'criar_outro' in request.POST:
            return redirect(request.get_full_path())
        return redirect(voltar)

    content = {
        'title': f'ERP - {titulo}',
        'titulo': titulo,
        'form': form,
        'criando': True,
        'url_cancelar': voltar,
        'nome_voltar': TELAS[voltar],
    }
    return render(request, 'cadastro.html', content)


def create_item(request):
    # ?estoque= já deixa o estoque escolhido
    form = NovoItemForm(request.POST or None, initial={'estoque': request.GET.get('estoque')})
    return criar(request, form, 'Novo item', 'list_itens', 'Item "{}" cadastrado.')


def create_estoque(request):
    form = EstoqueForm(request.POST or None)
    return criar(request, form, 'Novo tipo de estoque', 'list_estoques', 'Estoque "{}" cadastrado.')


def create_item_estoque(request):
    # ?item= já deixa o item escolhido
    form = ItemEstoqueForm(request.POST or None, initial={'item': request.GET.get('item')})
    if request.method != 'POST':
        form.fields['item'].queryset = (
            Item.objects
            .select_related('unidade')
            .filter(estoques__isnull=True)
            .order_by('codigo')
        )
    return criar(request, form, 'Vincular item ao estoque', 'list_estoque_itens', 'Vínculo criado: {}.')


def create_anuncio(request):
    form = AnuncioForm(request.POST or None, request.FILES or None)
    return criar(request, form, 'Novo anúncio', 'list_anuncios', 'Anúncio "{}" criado.')


def list_anuncios(request):
    situacao = request.GET.get('situacao', '')
    anuncios = Anuncio.objects.all()

    if situacao in ('ativos', 'inativos'):
        anuncios = anuncios.filter(ativo=situacao == 'ativos')
    else:
        situacao = ''

    content = filtrar_anuncios(request, anuncios)
    content.update({'title': 'ERP - Anúncios', 'situacao': situacao})
    return render(request, 'anuncios.html', content)


# ---------- Editar e excluir ----------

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
        'titulo': titulo,
        'form': form,
        'url_cancelar': voltar,
        'nome_voltar': TELAS[voltar],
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
        'titulo': titulo,
        'objeto': objeto,
        'aviso': aviso,
        'url_cancelar': voltar,
        'nome_voltar': TELAS[voltar],
    }
    return render(request, 'confirmar_exclusao.html', content)
