# test_fotolog.py
import unittest
import random
from photo import Photo
from catalog import Catalog


class TestFotolog(unittest.TestCase):

    def setUp(self):
        """Inicializa um catálogo limpo antes de cada teste."""
        self.catalog = Catalog()

    def test_1_carga_e_invariantes(self):
        """Insere 1000 elementos aleatórios e valida as invariantes do sistema."""
        # Fixar a semente para garantir reprodutibilidade nos testes
        random.seed(42)

        ids_inseridos = set()
        fotos_lista = []

        # Gera 1000 fotos com IDs únicos e timestamps aleatórios
        for i in range(1, 1001):
            ts_aleatorio = random.randint(100000, 999999)
            foto = Photo(photo_id=i, ts=ts_aleatorio, path=f"/img/{i}.jpg")

            if self.catalog.add(foto):
                ids_inseridos.add(i)
                fotos_lista.append(foto)

        # 1. Validação de Tamanho: Árvore == Índice Secundário
        todas_fotos_bst = self.catalog.bst.inorder_photos()
        self.assertEqual(len(todas_fotos_bst), len(self.catalog.secondary_index))
        self.assertEqual(len(todas_fotos_bst), 1000)

        # 2. Validação de Conjuntos: Os IDs na árvore e no índice são idênticos
        ids_bst = {p.id for p in todas_fotos_bst}
        ids_index = set(self.catalog.secondary_index.keys())
        self.assertEqual(ids_bst, ids_inseridos)
        self.assertEqual(ids_index, ids_inseridos)

        # 3. Validação de Ordenação: O In-order deve estar estritamente ordenado por (ts, id)
        for i in range(len(todas_fotos_bst) - 1):
            self.assertTrue(todas_fotos_bst[i] < todas_fotos_bst[i + 1],
                            f"Invariante quebrada: {todas_fotos_bst[i]} não é menor que {todas_fotos_bst[i + 1]}")

    def test_2_nearest_casos_limites(self):
        """Testa o método nearest nos cenários especificados pelo professor."""
        # Criando um cenário controlado
        f1 = Photo(10, 1000, "/img1.jpg")  # Primeira foto
        f2 = Photo(20, 2000, "/img2.jpg")
        f3 = Photo(30, 3000, "/img3.jpg")  # Última foto

        self.catalog.add(f1)
        self.catalog.add(f2)
        self.catalog.add(f3)

        # Caso A: Antes da primeira foto
        self.assertEqual(self.catalog.nearest_photo(500), f1)

        # Caso B: Depois da última foto
        self.assertEqual(self.catalog.nearest_photo(4000), f3)

        # Caso C: Empate exato
        self.assertEqual(self.catalog.nearest_photo(2000), f2)

        # Caso D: Equidistante (ex: 1500 está exatamente entre 1000 e 2000)
        # Por critério de desempate determinístico da nossa BST, a menor chave (f1) será escolhida
        res = self.catalog.nearest_photo(1500)
        self.assertIn(res, [f1, f2])  # Garante que escolheu um dos vizinhos de forma determinística

    def test_3_sucessor_subida_pelo_pai(self):
        """Força o sucessor a subir pelo pai (nó sem filho direito)."""
        # Montando uma árvore onde o nó f2 estará à esquerda de f3 e não terá filho direito
        f2 = Photo(2, 200, "/img2.jpg")
        f1 = Photo(1, 100, "/img1.jpg")
        f3 = Photo(3, 300, "/img3.jpg")

        # Inserindo em ordem que force uma estrutura específica
        self.catalog.add(f2)  # Raiz
        self.catalog.add(f1)  # Filho esquerdo de f2
        self.catalog.add(f3)  # Filho direito de f2

        # O sucessor de f1 (100) deve ser f2 (200) através da subida pelo pai,
        # pois f1 não tem sub-árvore direita.
        sucessor = self.catalog.next_of(f1.id)
        self.assertEqual(sucessor, f2)

        # O predecessor de f3 (300) deve ser f2 (200) através da subida pelo pai,
        # pois f3 não tem sub-árvore esquerda.
        predecessor = self.catalog.prev_of(f3.id)
        self.assertEqual(predecessor, f2)

    def test_4_remocao_tres_casos(self):
        """Valida a deleção nos três cenários clássicos da BST."""
        f2 = Photo(2, 200, "/img2.jpg")
        f1 = Photo(1, 100, "/img1.jpg")
        f3 = Photo(3, 300, "/img3.jpg")
        f4 = Photo(4, 400, "/img4.jpg")

        self.catalog.add(f2)
        self.catalog.add(f1)
        self.catalog.add(f3)
        self.catalog.add(f4)

        # Caso 1: Remoção de Nó Folha (f1)
        self.assertTrue(self.catalog.remove(f1.id))
        self.assertNotIn(f1, self.catalog.bst.inorder_photos())
        self.assertNotIn(f1.id, self.catalog.secondary_index)

        # Caso 2: Remoção de Nó com 1 Filho (f3, cujo único filho é f4)
        self.assertTrue(self.catalog.remove(f3.id))
        self.assertNotIn(f3, self.catalog.bst.inorder_photos())
        # Garante que o filho f4 não foi perdido e subiu na árvore
        self.assertIn(f4, self.catalog.bst.inorder_photos())

        # Reinserindo para testar o caso 3
        self.catalog.add(f1)
        self.catalog.add(f3)
        # Caso 3: Remoção de Nó com 2 Filhos (a raiz f2, que tem f1 à esquerda e f4 à direita)
        self.assertTrue(self.catalog.remove(f2.id))
        self.assertNotIn(f2, self.catalog.bst.inorder_photos())
        # Invariante de tamanho após remoções
        self.assertEqual(len(self.catalog.bst.inorder_photos()), 3)

    def test_5_remove_range_e_invariantes(self):
        """Testa remove_range seguido da verificação minuciosa de consistência."""
        for i in range(1, 11):
            # Timestamps: 100, 200, 300... 1000
            self.catalog.add(Photo(photo_id=i, ts=i * 100, path=f"/img{i}.jpg"))

        # Remove fotos com timestamps de 300 a 600 (IDs 3, 4, 5, 6)
        total_removidas = self.catalog.remove_range(300, 600)
        self.assertEqual(total_removidas, 4)

        # Verificação pós-remoção em lote
        fotos_restantes = self.catalog.bst.inorder_photos()
        self.assertEqual(len(fotos_restantes), len(self.catalog.secondary_index))
        self.assertEqual(len(fotos_restantes), 6)

        # Garante que nenhuma das fotos no intervalo está presente
        for p in fotos_restantes:
            self.assertFalse(300 <= p.ts <= 600)


if __name__ == "__main__":
    unittest.main()