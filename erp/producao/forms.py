from django import forms
from django.db import transaction
from django.db.models import Q
from .models import Item, Estoque, ItemEstoque, Anuncio


class FormComSecoes(forms.ModelForm):
    """Formulário dividido em quadros: secoes = [(título, [campos])]."""

    secoes = []

    def blocos(self):
        return [(titulo, [self[nome] for nome in campos]) for titulo, campos in self.secoes]


class ItemForm(FormComSecoes):
    secoes = [('Dados do item', ['codigo', 'descricao', 'unidade'])]

    class Meta:
        model = Item
        fields = ['codigo', 'descricao', 'unidade']
        labels = {'codigo': 'Código', 'descricao': 'Descrição'}

        widgets = {
            'codigo': forms.TextInput(attrs={
                'class': 'form-control'
            }),
            'descricao': forms.TextInput(attrs={
                'class': 'form-control'
            }),
            'unidade': forms.Select(attrs={
                'class': 'form-select'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['unidade'].empty_label = 'Selecione a unidade...'


class NovoItemForm(ItemForm):
    """Cadastro de item que já pode colocar o produto em um estoque."""

    secoes = ItemForm.secoes + [('Estoque inicial (opcional)', ['estoque', 'quantidade'])]

    estoque = forms.ModelChoiceField(
        queryset=Estoque.objects.order_by('codigo'),
        required=False,
        empty_label='Escolher depois',
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    quantidade = forms.DecimalField(
        label='Quantidade inicial',
        max_digits=15,
        decimal_places=4,
        min_value=0,
        required=False,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '0.0001'}),
    )

    def clean(self):
        dados = super().clean()
        if dados.get('quantidade') and not dados.get('estoque') and 'estoque' not in self.errors:
            self.add_error('estoque', 'Escolha o estoque onde essa quantidade vai ficar.')
        return dados

    @transaction.atomic
    def save(self, commit=True):
        item = super().save(commit=commit)
        if commit and self.cleaned_data.get('estoque'):
            ItemEstoque.objects.create(
                item=item,
                estoque=self.cleaned_data['estoque'],
                quantidade=self.cleaned_data.get('quantidade') or 0,
            )
        return item


class EstoqueForm(FormComSecoes):
    secoes = [('Dados do estoque', ['codigo', 'descricao'])]

    class Meta:
        model = Estoque
        fields = ['codigo', 'descricao']
        labels = {'codigo': 'Código', 'descricao': 'Descrição'}

        widgets = {
            'codigo': forms.TextInput(attrs={
                'class': 'form-control'
            }),
            'descricao': forms.TextInput(attrs={
                'class': 'form-control'
            }),
        }


class ItemEstoqueForm(FormComSecoes):
    secoes = [('Vínculo', ['item', 'estoque', 'quantidade'])]

    class Meta:
        model = ItemEstoque
        fields = ['item', 'estoque', 'quantidade']

        widgets = {
            'item': forms.Select(attrs={
                'class': 'form-select'
            }),
            'estoque': forms.Select(attrs={
                'class': 'form-select'
            }),
            'quantidade': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.0001'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['item'].empty_label = 'Selecione um item...'
        self.fields['estoque'].empty_label = 'Selecione um estoque...'


class QuantidadeForm(FormComSecoes):
    secoes = [('Quantidade em estoque', ['quantidade'])]

    class Meta:
        model = ItemEstoque
        fields = ['quantidade']

        widgets = {
            'quantidade': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.0001'
            }),
        }


class AnuncioForm(FormComSecoes):
    secoes = [
        ('Produto', ['item', 'preco', 'titulo']),
        ('Apresentação', ['foto', 'descricao', 'ativo']),
    ]

    class Meta:
        model = Anuncio
        fields = ['item', 'titulo', 'preco', 'foto', 'descricao', 'ativo']
        labels = {
            'item': 'Item do estoque',
            'titulo': 'Título do anúncio',
            'preco': 'Preço (R$)',
            'foto': 'Foto',
            'descricao': 'Descrição',
            'ativo': 'Anúncio ativo',
        }
        widgets = {
            'item': forms.Select(attrs={'class': 'form-select'}),
            'titulo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Deixe em branco para usar a descrição do item',
            }),
            'preco': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'foto': forms.ClearableFileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
            'descricao': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'ativo': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Só itens que estão em algum estoque e ainda não têm anúncio
        self.fields['item'].queryset = (
            Item.objects
            .filter(estoques__isnull=False, anuncio__isnull=True)
            .distinct()
            .order_by('codigo')
        )

        # Ao editar, o item já escolhido também precisa aparecer na lista
        if self.instance.pk:
            self.fields['item'].queryset = (
                Item.objects
                .filter(
                    Q(estoques__isnull=False, anuncio__isnull=True)
                    | Q(pk=self.instance.item_id)
                )
                .distinct()
                .order_by('codigo')
            )

        self.fields['item'].empty_label = 'Selecione um item...'
        self.fields['titulo'].required = False

    def clean(self):
        dados = super().clean()

        # Se o título ficar vazio, usa a descrição do item
        if not dados.get('titulo') and dados.get('item'):
            dados['titulo'] = dados['item'].descricao

        return dados
