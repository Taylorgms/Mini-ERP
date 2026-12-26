from django.db import migrations


def cadastrar_unidades(apps, schema_editor):
    Unidade = apps.get_model("producao", "Unidade")

    unidades = [
        ("un", "Unidade"),
        ("m", "Metro"),
        ("m²", "Metro quadrado"),
        ("g", "Grama"),
        ("kg", "Quilograma"),
        ("l", "Litro"),
    ]

    for codigo, descricao in unidades:
        Unidade.objects.get_or_create(
            codigo=codigo,
            defaults={"descricao": descricao}
        )


class Migration(migrations.Migration):

    dependencies = [
        ("producao", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(
            cadastrar_unidades,
            migrations.RunPython.noop
        ),
    ]