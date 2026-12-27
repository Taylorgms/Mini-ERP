from decimal import Decimal
from pathlib import Path

from django.core.files import File
from django.core.management.base import BaseCommand
from django.db import transaction

from producao.models import Anuncio, Estoque, Item, ItemEstoque, Unidade

IMAGENS = Path(__file__).resolve().parents[2] / 'exemplos'

# código do estoque: (nome, [(descrição, unidade, quantidade, preço)])
# Quantidade None: o item fica sem estoque, no quadro "Sem Cadastro"
MERCADO = {
    'HOR': ('Hortifruti', [
        ('Banana prata', 'kg', '45', '6.99'),
        ('Maçã gala', 'kg', '38', '9.99'),
        ('Tomate', 'kg', '30', '8.49'),
        ('Cenoura', 'kg', '25', '5.49'),
        ('Laranja pera', 'kg', None, '4.99'),
        ('Abacaxi', 'un', None, '8.99'),
        ('Morango 250 g', 'un', None, '12.90'),
    ]),
    'PAD': ('Padaria', [
        ('Pão francês', 'kg', '20', '16.90'),
        ('Croissant', 'un', '18', '7.50'),
        ('Bolo de chocolate', 'un', '6', '29.90'),
    ]),
    'ACO': ('Açougue', [
        ('Alcatra bovina', 'kg', '22', '46.90'),
        ('Coxa de frango', 'kg', '35', '12.90'),
        ('Bacon', 'kg', '9', '39.90'),
    ]),
    'FRI': ('Frios e laticínios', [
        ('Leite integral 1 L', 'un', '96', '5.49'),
        ('Queijo mussarela', 'kg', '14', '44.90'),
        ('Manteiga 200 g', 'un', '28', '12.90'),
        ('Ovos (dúzia)', 'un', '40', '11.90'),
    ]),
    'MER': ('Mercearia', [
        ('Arroz branco 5 kg', 'un', '50', '27.90'),
        ('Espaguete 500 g', 'un', '64', '4.99'),
        ('Café torrado 500 g', 'un', '42', '24.90'),
        ('Mel 300 g', 'un', '0', '19.90'),
    ]),
    'BEB': ('Bebidas', [
        ('Água mineral 500 ml', 'un', '120', '2.50'),
        ('Suco de maçã 1 L', 'un', '36', '9.90'),
        ('Refrigerante 350 ml', 'un', '150', '4.50'),
    ]),
    'LIM': ('Limpeza', [
        ('Detergente 500 ml', 'un', '80', '2.99'),
        ('Esponja multiuso', 'un', '70', '3.49'),
        ('Vassoura', 'un', '12', '16.90'),
    ]),
    'HIG': ('Higiene', [
        ('Sabonete 85 g', 'un', '90', '2.79'),
        ('Papel higiênico 12 rolos', 'un', '33', '19.90'),
        ('Escova de dentes', 'un', '45', '8.90'),
    ]),
}


class Command(BaseCommand):
    help = 'Cadastra estoques, itens e anúncios de supermercado como exemplo. Pode rodar de novo sem duplicar.'

    @transaction.atomic
    def handle(self, *args, **options):
        novos = 0

        for codigo, (nome, produtos) in MERCADO.items():
            estoque, _ = Estoque.objects.get_or_create(codigo=codigo, defaults={'descricao': nome})

            for numero, (descricao, unidade, quantidade, preco) in enumerate(produtos, start=1):
                item, criado = Item.objects.get_or_create(
                    codigo=f'{codigo}-{numero:03}',
                    defaults={
                        'descricao': descricao,
                        'unidade': Unidade.objects.get(codigo=unidade),
                    },
                )
                if not criado:
                    continue  # já existe: não mexe no que foi alterado

                novos += 1
                if quantidade is not None:
                    ItemEstoque.objects.create(item=item, estoque=estoque, quantidade=Decimal(quantidade))
                anuncio = Anuncio(item=item, titulo=descricao, preco=Decimal(preco))
                imagem = IMAGENS / f'{item.codigo}.jpg'
                if imagem.exists():
                    with imagem.open('rb') as arquivo:
                        anuncio.foto.save(imagem.name, File(arquivo), save=False)
                        anuncio.save()
                else:
                    anuncio.save()

        self.stdout.write(self.style.SUCCESS(f'{novos} produtos de exemplo cadastrados.'))
