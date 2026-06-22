# catalog.py
import json
import statistics
from typing import List, Optional, Dict
from photo import Photo
from photo_bst import PhotoBST


class Catalog:
    def __init__(self):
        # A árvore guarda os nós estruturados cronologicamente
        self.bst = PhotoBST()
        # O índice secundário mapeia: id_da_foto -> objeto_Photo (Acesso O(1))
        self.secondary_index: Dict[int, Photo] = {}

    def add(self, photo: Photo) -> bool:
        """Insere uma foto. Rejeita id duplicado."""
        if photo.id in self.secondary_index:
            return False  # Requisito: Rejeitar ID duplicado

        # Insere na BST e mapeia no índice secundário
        self.bst.insert(photo)
        self.secondary_index[photo.id] = photo
        return True

    def remove(self, photo_id: int) -> bool:
        """Remove a foto pelo id. Sinaliza erro (False) se não existir."""
        if photo_id not in self.secondary_index:
            return False

        # Recupera a foto para saber a chave (ts, id) na árvore
        photo = self.secondary_index[photo_id]

        # Remove de ambas as estruturas
        self.bst.delete(photo)
        del self.secondary_index[photo_id]
        return True

    def get_by_id(self, photo_id: int) -> Optional[Photo]:
        """Recupera a foto pelo id em tempo O(1)."""
        return self.secondary_index.get(photo_id)

    def range_photos(self, ts1_val, ts2_val) -> List[Photo]:
        """Lista, em ordem cronológica, todas as fotos com ts em [ts1, ts2]."""
        # Tenta converter ts1 para int. Se falhar, trata como string de data ISO.
        try:
            ts1 = int(str(ts1_val).strip())
        except ValueError:
            ts1 = Photo.parse_timestamp(str(ts1_val))

        # Tenta converter ts2 para int. Se falhar, trata como string de data ISO.
        try:
            ts2 = int(str(ts2_val).strip())
        except ValueError:
            ts2 = Photo.parse_timestamp(str(ts2_val))

        return self.bst.range_search(ts1, ts2)

    def nearest_photo(self, ts_val) -> Optional[Photo]:
        """Devolve a foto com timestamp mais próximo de ts."""
        # Tenta converter para int. Se falhar, trata como string de data ISO.
        try:
            ts = int(str(ts_val).strip())
        except ValueError:
            ts = Photo.parse_timestamp(str(ts_val))

        return self.bst.nearest_search(ts)

    def next_of(self, photo_id: int) -> Optional[Photo]:
        """Sucessor cronológico da foto com aquele id (com subida pelo pai corrigida)."""
        photo = self.get_by_id(photo_id)
        if not photo or self.bst.empty():
            return None

        # Localiza o nó real dentro da árvore
        _, node, _ = self.bst._tree.search(photo)
        if not node:
            return None

        # Caso 1: Se o nó tem sub-árvore direita, o sucessor é o mínimo dessa sub-árvore
        if node.has_right_child():
            return self.bst._tree.minimum(node.right_node()).data()

        # Caso 2: Se não tem filho direito, subimos pelo pai até encontrar um nó
        # que seja o filho esquerdo do seu respectivo pai.
        current = node
        parent = node.parent_node()
        while parent and current == parent.right_node():
            current = parent
            parent = parent.parent_node()

        return parent.data() if parent else None

    def prev_of(self, photo_id: int) -> Optional[Photo]:
        """Predecessor cronológico da foto com aquele id (com subida pelo pai corrigida)."""
        photo = self.get_by_id(photo_id)
        if not photo or self.bst.empty():
            return None

        # Localiza o nó real dentro da árvore
        _, node, _ = self.bst._tree.search(photo)
        if not node:
            return None

        # Caso 1: Se o nó tem sub-árvore esquerda, o predecessor é o máximo dessa sub-árvore
        if node.has_left_child():
            return self.bst._tree.maximum(node.left_node()).data()

        # Caso 2: Se não tem filho esquerdo, subimos pelo pai até encontrar um nó
        # que seja o filho direito do seu respectivo pai.
        current = node
        parent = node.parent_node()
        while parent and current == parent.left_node():
            current = parent
            parent = parent.parent_node()

        return parent.data() if parent else None

    def remove_range(self, ts1_val, ts2_val) -> int:
        """Remove em lote todas as fotos no intervalo, mantendo a consistência."""
        # Encontra as fotos usando a busca por intervalo otimizada da árvore
        photos_to_remove = self.range_photos(ts1_val, ts2_val)

        count = 0
        for photo in photos_to_remove:
            self.remove(photo.id)
            count += 1
        return count

    def tag(self, photo_id: int, t: str) -> bool:
        """Adiciona uma tag à foto (Edita metadados em O(1))."""
        photo = self.get_by_id(photo_id)
        if photo:
            if t not in photo.tags:
                photo.tags.append(t)
            return True
        return False

    def rate(self, photo_id: int, r: int) -> bool:
        """Atribui rating à foto (Edita metadados em O(1))."""
        if not (0 <= r <= 5):
            return False
        photo = self.get_by_id(photo_id)
        if photo:
            photo.rating = r
            return True
        return False

    def find_by_tag(self, tag: str) -> List[Photo]:
        """Lista, em ordem cronológica, as fotos com aquela tag."""
        # Como o in-order da árvore já é ordenado por (ts, id),
        # basta filtrar mantendo a sequência gerada.
        all_photos = self.bst.inorder_photos()
        return [p for p in all_photos if tag in p.tags]

    def stats(self) -> dict:
        """Retorna as estatísticas: total, mais antiga, mais recente, rating médio e mediano."""
        all_photos = self.bst.inorder_photos()
        total = len(all_photos)

        if total == 0:
            return {
                "total": 0,
                "mais_antiga": None,
                "mais_recente": None,
                "rating_medio": 0.0,
                "rating_mediano": 0.0
            }

        ratings = [p.rating for p in all_photos]

        return {
            "total": total,
            "mais_antiga": all_photos[0],  # Primeiro elemento do In-order
            "mais_recente": all_photos[-1],  # Último elemento do In-order
            "rating_medio": round(statistics.mean(ratings), 2),
            "rating_mediano": statistics.median(ratings)
        }

    def save(self, filepath: str):
        """Persiste os dados do catálogo em um arquivo JSON."""
        all_photos = self.bst.inorder_photos()
        data = []
        for p in all_photos:
            data.append({
                "id": p.id,
                "ts": p.ts,
                "path": p.path,
                "tags": p.tags,
                "rating": p.rating
            })
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)

    def load(self, filepath: str) -> int:
        """Carrega os dados de um arquivo JSON reinicializando as estruturas."""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return 0

        # Reinicializa o estado atual do catálogo
        self.bst = PhotoBST()
        self.secondary_index = {}

        count = 0
        for item in data:
            try:
                photo = Photo(
                    photo_id=item["id"],
                    ts=item["ts"],
                    path=item["path"],
                    tags=item.get("tags", []),
                    rating=item.get("rating", 0)
                )
                if self.add(photo):
                    count += 1
            except Exception:
                continue  # Pula registros malformados conforme especificação
        return count