from datetime import datetime
from typing import List, Union


class Photo:
    def __init__(self, photo_id: int, ts: Union[int, str], path: str, tags: List[str] = None, rating: int = 0):
        self.id = photo_id
        self.path = path
        self.tags = tags if tags is not None else []

        if not (0 <= rating <= 5):
            raise ValueError("Rating deve ser entre 0 e 5.")
        self.rating = rating

        # Se o ts for uma string, primeiro checamos se ela contém apenas números
        if isinstance(ts, str):
            if ts.strip().isdigit():
                self.ts = int(ts)  # Se for só número (ex: "1718985600"), converte direto para int
            else:
                self.ts = self.parse_timestamp(ts)  # Se for formato de data (ex: "2026-06-21"), faz o parse
        else:
            self.ts = int(ts)  # Se já vier como número (int)


    @staticmethod
    def parse_timestamp(ts_str: str) -> int:
        """Converte strings ISO para timestamp inteiro (segundos desde a epoch)."""
        formats = [
            "%Y-%m-%d %H:%M:%S",
            "%Y-%m-%d %H:%M",
            "%Y-%m-%d"
        ]
        for fmt in formats:
            try:
                dt = datetime.strptime(ts_str.strip(), fmt)
                return int(dt.timestamp())
            except ValueError:
                continue
        raise ValueError(f"Formato de data inválido: {ts_str}")

    # --- Operadores de Comparação usando a chave composta (ts, id) ---
    def __lt__(self, other: 'Photo') -> bool:
        if not isinstance(other, Photo): return NotImplemented
        return (self.ts, self.id) < (other.ts, other.id)

    def __le__(self, other: 'Photo') -> bool:
        if not isinstance(other, Photo): return NotImplemented
        return (self.ts, self.id) <= (other.ts, other.id)

    def __gt__(self, other: 'Photo') -> bool:
        if not isinstance(other, Photo): return NotImplemented
        return (self.ts, self.id) > (other.ts, other.id)

    def __ge__(self, other: 'Photo') -> bool:
        if not isinstance(other, Photo): return NotImplemented
        return (self.ts, self.id) >= (other.ts, other.id)

    def __eq__(self, other: 'Photo') -> bool:
        if not isinstance(other, Photo): return False
        return (self.ts, self.id) == (other.ts, other.id)

    def __repr__(self):
        return f"Photo(id={self.id}, ts={self.ts}, path='{self.path}', rating={self.rating})"

