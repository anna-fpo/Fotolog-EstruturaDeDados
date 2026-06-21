# photo_bst.py
from binary_tree import BinaryTree, BinaryNode
from photo import Photo
from typing import List, Optional


class PhotoBST:
    def __init__(self):
        self._tree: Optional[BinaryTree] = None

    def empty(self) -> bool:
        return self._tree is None or self._tree.empty()

    def insert(self, photo: Photo) -> BinaryNode:
        """Insere uma foto na árvore respeitando a ordem de (ts, id)."""
        if self.empty():
            self._tree = BinaryTree(photo)
            return self._tree.root()
        else:
            # Utiliza o método iterativo ou recursivo da classe original
            return self._tree.insert_iterative(photo)

    def delete(self, photo: Photo) -> Optional[BinaryNode]:
        """Remove uma foto específica através da busca por objeto."""
        if self.empty():
            return None
        return self._tree.delete(photo)

    def inorder_photos(self) -> List[Photo]:
        """Retorna todas as fotos em ordem estritamente cronológica."""
        if self.empty():
            return []
        # traversal() retorna uma lista contendo a lista in-order no índice 0
        nodes = self._tree.traversal(in_order=True, pre_order=False, post_order=False)[0]
        return [node.data() for node in nodes] if nodes else []

    def range_search(self, ts1: int, ts2: int) -> List[Photo]:
        """Consulta por intervalo que poda sub-árvores fora de [ts1, ts2]."""
        result = []
        if not self.empty():
            self._range_recursive(self._tree.root(), ts1, ts2, result)
        return result

    def _range_recursive(self, node: Optional[BinaryNode], ts1: int, ts2: int, result: List[Photo]):
        if not node:
            return

        current_photo = node.data()

        # Poda à esquerda: Só faz sentido ir para a esquerda se o ts atual
        # for maior ou igual ao limite inicial ts1
        if current_photo.ts >= ts1 and node.has_left_child():
            self._range_recursive(node.left_node(), ts1, ts2, result)

        # Coleta o dado se estiver estritamente dentro da janela temporal
        if ts1 <= current_photo.ts <= ts2:
            result.append(current_photo)

        # Poda à direita: Só faz sentido ir para a direita se o ts atual
        # for menor ou igual ao limite final ts2
        if current_photo.ts <= ts2 and node.has_right_child():
            self._range_recursive(node.right_node(), ts1, ts2, result)

    def nearest_search(self, target_ts: int) -> Optional[Photo]:
        """Busca a foto com o timestamp mais próximo de target_ts."""
        if self.empty():
            return None

        current = self._tree.root()
        closest_photo = current.data()
        min_diff = abs(closest_photo.ts - target_ts)

        while current:
            photo = current.data()
            diff = abs(photo.ts - target_ts)

            # Caso limítrofe: empate exato ou diferença menor
            if diff < min_diff:
                min_diff = diff
                closest_photo = photo
            elif diff == min_diff:
                # Em caso de empate de proximidade temporal, o projeto pode adotar
                # o menor ID ou o menor TS como critério determinístico
                if photo < closest_photo:
                    closest_photo = photo

            # Direcionamento da busca binária
            if target_ts < photo.ts:
                current = current.left_node()
            elif target_ts > photo.ts:
                current = current.right_node()
            else:
                break  # Encontro exato

        return closest_photo