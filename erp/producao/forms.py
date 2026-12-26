from django import forms
from .models import Item, Estoque, ItemEstoque, Anuncio


class ItemForm(forms.ModelForm):

    class Meta:
        model = Item
        fields = ['codigo', 'descricao', 'unidade']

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


class EstoqueForm(forms.ModelForm):

    class Meta:
        model = Estoque
        fields = ['codigo', 'descricao']

        widgets = {
            'codigo': forms.TextInput(attrs={
                'class': 'form-control'
            }),
            'descricao': forms.TextInput(attrs={
                'class': 'form-control'
            }),
        }


class ItemEstoqueForm(forms.ModelForm):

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

class AnuncioForm(forms.ModelForm):
    class Meta:
        model = Anuncio
        fields = ['item', 'titulo', 'preco', 'descricao', 'ativo']
        labels = {
            'item': 'Item do estoque',
            'titulo': 'Título do anúncio',
            'preco': 'Preço (R$)',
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
        self.fields['item'].empty_label = 'Selecione um item...'
        self.fields['titulo'].required = False

    def clean(self):
        dados = super().clean()

        # Se o título ficar vazio, usa a descrição do item
        if not dados.get('titulo') and dados.get('item'):
            dados['titulo'] = dados['item'].descricao

        return dados