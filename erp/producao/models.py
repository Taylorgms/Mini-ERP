from django.db import models


class Unidade(models.Model):
    codigo = models.CharField(max_length=10, unique=True)
    descricao = models.CharField(max_length=50)

    def __str__(self):
        return self.codigo


class Item(models.Model):
    codigo = models.CharField(max_length=50, unique=True)
    descricao = models.CharField(max_length=255)

    unidade = models.ForeignKey(
        Unidade,
        on_delete=models.PROTECT,
        related_name="itens"
    )

    estoques = models.ManyToManyField(
        "Estoque",
        through="ItemEstoque",
        related_name="itens"
    )

    def __str__(self):
        return f"{self.codigo} - {self.descricao}"


class Estoque(models.Model):
    codigo = models.CharField(max_length=50, unique=True)
    descricao = models.CharField(max_length=255)

    def __str__(self):
        return f"{self.codigo} - {self.descricao}"


class ItemEstoque(models.Model):
    item = models.ForeignKey(
        Item,
        on_delete=models.CASCADE,
        related_name="vinculos_estoque"
    )

    estoque = models.ForeignKey(
        Estoque,
        on_delete=models.CASCADE,
        related_name="vinculos_item"
    )

    quantidade = models.DecimalField(
        max_digits=15,
        decimal_places=4,
        default=0
    )

class Anuncio(models.Model):
    item = models.OneToOneField(
        Item,
        on_delete=models.CASCADE,
        related_name="anuncio"
    )
    titulo = models.CharField(max_length=255)
    preco = models.DecimalField(max_digits=10, decimal_places=2)
    descricao = models.TextField(blank=True)
    ativo = models.BooleanField(default=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.titulo
