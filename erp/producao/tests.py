import shutil
import tempfile
from io import BytesIO, StringIO
from pathlib import Path

from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse

from PIL import Image

from .models import Anuncio, Estoque, Item, ItemEstoque, Unidade


class EditarExcluirTests(TestCase):

    def setUp(self):
        self.un = Unidade.objects.get(codigo='un')
        self.item = Item.objects.create(codigo='A1', descricao='Teclado', unidade=self.un)
        self.estoque = Estoque.objects.create(codigo='E1', descricao='Almoxarifado')
        self.vinculo = ItemEstoque.objects.create(item=self.item, estoque=self.estoque, quantidade=5)
        self.anuncio = Anuncio.objects.create(item=self.item, titulo='Teclado', preco=10, ativo=False)

    def objetos(self):
        return {
            'item': self.item,
            'estoque': self.estoque,
            'item_estoque': self.vinculo,
            'anuncio': self.anuncio,
        }

    def test_telas_abrem(self):
        for nome in ('home', 'list_itens', 'list_estoques', 'list_estoque_itens', 'list_anuncios'):
            self.assertEqual(self.client.get(reverse(nome)).status_code, 200, nome)
        for nome, objeto in self.objetos().items():
            for acao in ('edit', 'delete'):
                url = reverse(f'{acao}_{nome}', args=[objeto.pk])
                self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_editar_item(self):
        self.client.post(reverse('edit_item', args=[self.item.pk]), {
            'codigo': 'A1', 'descricao': 'Teclado novo', 'unidade': self.un.pk,
        })
        self.item.refresh_from_db()
        self.assertEqual(self.item.descricao, 'Teclado novo')

    def test_editar_quantidade(self):
        self.client.post(reverse('edit_item_estoque', args=[self.vinculo.pk]), {'quantidade': '8'})
        self.vinculo.refresh_from_db()
        self.assertEqual(self.vinculo.quantidade, 8)

    def test_reativar_anuncio_mantendo_o_item(self):
        self.client.post(reverse('edit_anuncio', args=[self.anuncio.pk]), {
            'item': self.item.pk, 'titulo': 'Teclado', 'preco': '12', 'ativo': 'on',
        })
        self.anuncio.refresh_from_db()
        self.assertTrue(self.anuncio.ativo)

    def test_abrir_a_confirmacao_nao_exclui(self):
        self.client.get(reverse('delete_item', args=[self.item.pk]))
        self.assertTrue(Item.objects.filter(pk=self.item.pk).exists())

    def test_excluir_vinculo_mantem_o_item(self):
        self.client.post(reverse('delete_item_estoque', args=[self.vinculo.pk]))
        self.assertFalse(ItemEstoque.objects.exists())
        self.assertTrue(Item.objects.filter(pk=self.item.pk).exists())

    def test_excluir_item_leva_junto_anuncio_e_quantidades(self):
        self.client.post(reverse('delete_item', args=[self.item.pk]))
        self.assertFalse(Anuncio.objects.exists())
        self.assertFalse(ItemEstoque.objects.exists())
        self.assertTrue(Estoque.objects.exists())

    def test_objeto_que_nao_existe(self):
        self.assertEqual(self.client.get(reverse('edit_item', args=[9999])).status_code, 404)


def foto(nome='foto.png'):
    dados = BytesIO()
    Image.new('RGB', (20, 20), 'red').save(dados, 'PNG')
    return SimpleUploadedFile(nome, dados.getvalue(), content_type='image/png')


class MercadoTests(TestCase):

    def setUp(self):
        self.pasta = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.pasta, ignore_errors=True)
        config = override_settings(MEDIA_ROOT=self.pasta)
        config.enable()
        self.addCleanup(config.disable)

        self.un = Unidade.objects.get(codigo='un')
        self.estoque = Estoque.objects.create(codigo='E1', descricao='Padaria')

    def fotos(self):
        return [p.name for p in Path(self.pasta).rglob('*') if p.is_file()]

    def criar_anuncio(self, arquivo):
        item = Item.objects.create(codigo='P1', descricao='Pão', unidade=self.un)
        ItemEstoque.objects.create(item=item, estoque=self.estoque, quantidade=1)
        resposta = self.client.post(reverse('create_anuncio'), {
            'item': item.pk, 'titulo': '', 'preco': '5', 'ativo': 'on', 'foto': arquivo,
        })
        return item, resposta

    def test_novo_item_ja_entra_no_estoque(self):
        self.client.post(reverse('create_item'), {
            'codigo': 'P1', 'descricao': 'Pão', 'unidade': self.un.pk,
            'estoque': self.estoque.pk, 'quantidade': '12',
        })
        self.assertEqual(ItemEstoque.objects.get(item__codigo='P1').quantidade, 12)

    def test_novo_item_sem_estoque(self):
        self.client.post(reverse('create_item'), {'codigo': 'P1', 'descricao': 'Pão', 'unidade': self.un.pk})
        self.assertTrue(Item.objects.filter(codigo='P1', estoques__isnull=True).exists())

    def test_quantidade_exige_estoque(self):
        self.client.post(reverse('create_item'), {
            'codigo': 'P1', 'descricao': 'Pão', 'unidade': self.un.pk, 'quantidade': '12',
        })
        self.assertFalse(Item.objects.exists())

    def test_foto_aparece_no_catalogo_e_some_ao_excluir(self):
        item, _ = self.criar_anuncio(foto())
        self.assertContains(self.client.get(reverse('home')), item.anuncio.foto.url)
        self.client.post(reverse('delete_item', args=[item.pk]))
        self.assertEqual(self.fotos(), [])

    def test_trocar_foto_apaga_a_antiga(self):
        item, _ = self.criar_anuncio(foto())
        self.client.post(reverse('edit_anuncio', args=[item.anuncio.pk]), {
            'item': item.pk, 'titulo': 'Pão', 'preco': '5', 'ativo': 'on', 'foto': foto('nova.png'),
        })
        self.assertEqual(self.fotos(), ['nova.png'])

    def test_editar_sem_enviar_foto_mantem_a_atual(self):
        item, _ = self.criar_anuncio(foto())
        self.client.post(reverse('edit_anuncio', args=[item.anuncio.pk]), {
            'item': item.pk, 'titulo': 'Pão', 'preco': '6', 'ativo': 'on',
        })
        self.assertEqual(self.fotos(), ['foto.png'])

    def test_recusa_arquivo_que_nao_e_imagem(self):
        self.criar_anuncio(SimpleUploadedFile('virus.png', b'nao sou imagem'))
        self.assertFalse(Anuncio.objects.exists())

    def test_popular_mercado_deixa_tres_itens_sem_cadastro(self):
        call_command('popular_mercado', stdout=StringIO())
        itens = self.client.get(reverse('list_estoque_itens')).context['itens']
        self.assertEqual([i.codigo for i in itens], ['HOR-005', 'HOR-006', 'HOR-007'])

    def test_popular_mercado_nao_duplica(self):
        call_command('popular_mercado', stdout=StringIO())
        total = Item.objects.count()
        call_command('popular_mercado', stdout=StringIO())
        self.assertEqual(Item.objects.count(), total)
        self.assertEqual(Anuncio.objects.exclude(foto='').count(), total)


class ItemSemEstoqueTests(TestCase):
    def setUp(self):
        unidade = Unidade.objects.first()
        self.item = Item.objects.create(codigo='SEM-1', descricao='Solto', unidade=unidade)
        self.tela = reverse('list_estoque_itens')

    def test_quadro_sem_cadastro_tem_editar_e_excluir(self):
        pagina = self.client.get(self.tela)
        for rota in ('edit_item', 'delete_item'):
            self.assertContains(pagina, reverse(rota, args=[self.item.pk]) + '?de=estoque')

    def test_editar_volta_para_itens_por_estoque(self):
        resposta = self.client.post(
            reverse('edit_item', args=[self.item.pk]) + '?de=estoque',
            {'codigo': 'SEM-1', 'descricao': 'Mudou', 'unidade': self.item.unidade_id},
        )
        self.assertRedirects(resposta, self.tela)
        self.item.refresh_from_db()
        self.assertEqual(self.item.descricao, 'Mudou')

    def test_excluir_volta_para_itens_por_estoque(self):
        resposta = self.client.post(reverse('delete_item', args=[self.item.pk]) + '?de=estoque')
        self.assertRedirects(resposta, self.tela)
        self.assertFalse(Item.objects.filter(pk=self.item.pk).exists())


class StoreTests(TestCase):
    def setUp(self):
        self.un = Unidade.objects.get(codigo='un')
        self.frutas = Estoque.objects.create(codigo='FRU', descricao='Frutas')
        self.bebidas = Estoque.objects.create(codigo='BEB', descricao='Bebidas')
        self.maca = self.anunciar('F1', 'Maçã', '9.00', self.frutas, 10)
        self.uva = self.anunciar('F2', 'Uva', '5.00', self.frutas, 0)
        self.suco = self.anunciar('B1', 'Suco', '7.00', self.bebidas, 3)
        self.solto = self.anunciar('X1', 'Brinde', '1.00')

    def anunciar(self, codigo, titulo, preco, estoque=None, quantidade=0):
        item = Item.objects.create(codigo=codigo, descricao=titulo, unidade=self.un)
        if estoque:
            ItemEstoque.objects.create(item=item, estoque=estoque, quantidade=quantidade)
        return Anuncio.objects.create(item=item, titulo=titulo, preco=preco)

    def ver(self, rota='home', **filtros):
        return self.client.get(reverse(rota), filtros).context

    def titulos(self, rota='home', **filtros):
        return [a.titulo for a in self.ver(rota, **filtros)['anuncios']]

    def test_loja_separa_por_categoria(self):
        contexto = self.ver()
        self.assertTrue(contexto['por_secao'])
        self.assertEqual([s['nome'] for s in contexto['secoes']], ['Bebidas', 'Frutas', 'Outros'])

    def test_filtra_por_categoria_com_esgotado_no_fim(self):
        self.assertEqual(self.titulos(categoria='FRU'), ['Maçã', 'Uva'])
        self.assertEqual(self.titulos(categoria='outros'), ['Brinde'])
        self.assertEqual(self.titulos(categoria='nao-existe'), [])

    def test_busca_ignora_acento_e_maiuscula(self):
        self.assertEqual(self.titulos(q='MACA'), ['Maçã'])
        self.assertEqual(self.titulos(q='b1'), ['Suco'])

    def test_ordena_por_preco(self):
        self.assertEqual(self.titulos(ordem='menor'), ['Brinde', 'Uva', 'Suco', 'Maçã'])
        self.assertEqual(self.titulos(ordem='maior')[0], 'Maçã')

    def test_inativo_some_da_loja_e_continua_na_lista_de_anuncios(self):
        Anuncio.objects.filter(pk=self.suco.pk).update(ativo=False)
        self.assertNotIn('Suco', self.titulos())
        self.assertEqual(self.titulos('list_anuncios', situacao='inativos'), ['Suco'])
        self.assertNotIn('Suco', self.titulos('list_anuncios', situacao='ativos'))
        self.assertEqual(len(self.titulos('list_anuncios')), 4)


class CriarTests(TestCase):
    def setUp(self):
        self.un = Unidade.objects.get(codigo='un')
        self.estoque = Estoque.objects.create(codigo='E1', descricao='Padaria')

    def dados(self, **extra):
        return {'codigo': 'P1', 'descricao': 'Pão', 'unidade': self.un.pk, **extra}

    def test_botao_novo_aparece_em_todas_as_telas(self):
        for nome in ('home', 'list_itens', 'list_estoques', 'list_estoque_itens', 'list_anuncios', 'create_item'):
            pagina = self.client.get(reverse(nome))
            for rota in ('create_item', 'create_item_estoque', 'create_estoque', 'create_anuncio'):
                self.assertContains(pagina, f'class="dropdown-item" href="{reverse(rota)}"')

    def test_todos_os_campos_aparecem_nos_quadros(self):
        for rota in ('create_item', 'create_item_estoque', 'create_estoque', 'create_anuncio'):
            form = self.client.get(reverse(rota)).context['form']
            nos_quadros = [campo.name for _, campos in form.blocos() for campo in campos]
            self.assertCountEqual(nos_quadros, form.fields)

    def test_salvar_volta_para_a_lista_e_avisa(self):
        resposta = self.client.post(reverse('create_item'), self.dados(), follow=True)
        self.assertRedirects(resposta, reverse('list_itens'))
        self.assertContains(resposta, 'cadastrado.')

    def test_novo_item_dentro_do_estoque(self):
        url = reverse('create_item') + f'?de=estoque&estoque={self.estoque.pk}'
        self.assertContains(self.client.get(url), f'<option value="{self.estoque.pk}" selected>')
        resposta = self.client.post(url, self.dados(estoque=self.estoque.pk))
        self.assertRedirects(resposta, reverse('list_estoque_itens'))

    def test_salvar_e_criar_outro_mantem_o_estoque(self):
        url = reverse('create_item') + f'?de=estoque&estoque={self.estoque.pk}'
        resposta = self.client.post(url, self.dados(estoque=self.estoque.pk, criar_outro='1'))
        self.assertRedirects(resposta, url)
        self.assertTrue(Item.objects.filter(codigo='P1').exists())

    def test_vincular_ja_vem_com_o_item(self):
        item = Item.objects.create(codigo='S1', descricao='Solto', unidade=self.un)
        url = reverse('create_item_estoque') + f'?item={item.pk}'
        self.assertContains(self.client.get(reverse('list_estoque_itens')), url)
        self.assertContains(self.client.get(url), f'<option value="{item.pk}" selected>')

    def test_erro_no_formulario_nao_cria(self):
        resposta = self.client.post(reverse('create_item'), self.dados(codigo='', criar_outro='1'))
        self.assertEqual(resposta.status_code, 200)
        self.assertFalse(Item.objects.exists())
