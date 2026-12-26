from django.contrib import admin
from .models import Item, Estoque, Unidade, ItemEstoque


@admin.register(Unidade)
class UnidadeAdmin(admin.ModelAdmin):
    list_display = ("codigo", "descricao")
    search_fields = ("codigo", "descricao")


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ("codigo", "descricao", "unidade")
    search_fields = ("codigo", "descricao")
    list_filter = ("unidade",)
    list_select_related = ("unidade",)


@admin.register(Estoque)
class EstoqueAdmin(admin.ModelAdmin):
    list_display = ("codigo", "descricao")
    search_fields = ("codigo", "descricao")


@admin.register(ItemEstoque)
class ItemEstoqueAdmin(admin.ModelAdmin):
    list_display = (
        "item",
        "estoque",
        "quantidade",
        "unidade_medida"
    )

    list_filter = ("estoque", "item__unidade")
    search_fields = ("item__codigo", "item__descricao")
    autocomplete_fields = ("item", "estoque")

    list_select_related = (
        "item",
        "estoque",
        "item__unidade"
    )

    @admin.display(
        description="Unidade",
        ordering="item__unidade__codigo"
    )
    def unidade_medida(self, obj):
        return obj.item.unidade.codigo
        