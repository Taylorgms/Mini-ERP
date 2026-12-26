from django.core.exceptions import ValidationError
from django.db import models
from django.db.models.signals import post_delete
from django.dispatch import receiver


def validar_tamanho_foto(foto):
    if foto.size > 5 * 1024 * 1024:
        raise ValidationError('A foto pode ter no máximo 5 MB.')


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

    def __str__(self):
        return f"{self.item} em {self.estoque}"


class Anuncio(models.Model):
    item = models.OneToOneField(
        Item,
        on_delete=models.CASCADE,
        related_name="anuncio"
    )
    titulo = models.CharField(max_length=255)
    preco = models.DecimalField(max_digits=10, decimal_places=2)
    descricao = models.TextField(blank=True)
    foto = models.ImageField(
        upload_to='anuncios/',
        blank=True,
        validators=[validar_tamanho_foto]
    )
    ativo = models.BooleanField(default=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.titulo

    def save(self, *args, **kwargs):
        # Ao trocar ou remover a foto, apaga o arquivo antigo
        antigo = Anuncio.objects.filter(pk=self.pk).first() if self.pk else None
        super().save(*args, **kwargs)
        if antigo and antigo.foto and antigo.foto.name != self.foto.name:
            antigo.foto.delete(save=False)


@receiver(post_delete, sender=Anuncio)
def apagar_foto(sender, instance, **kwargs):
    if instance.foto:
        instance.foto.delete(save=False)
