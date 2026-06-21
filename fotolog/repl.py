# repl.py
import sys
import shlex
from photo import Photo
from catalog import Catalog


def print_help():
    print("""
Comandos Disponíveis:
  :add <id> <ts> <path> [rating]  - Adiciona uma foto manualmente.
  :import <manifest.json>         - Importa várias fotos de um ficheiro JSON.
  :get <id>                       - Mostra os metadados de uma foto pelo ID.
  :range <ts1> <ts2>              - Lista fotos no intervalo cronológico.
  :nearest <ts>                   - Procura a foto com o timestamp mais próximo.
  :next <id>                      - Mostra o sucessor cronológico da foto.
  :prev <id>                      - Mostra o predecessor cronológico da foto.
  :tag <id> <tag>                 - Adiciona uma etiqueta/tag a uma foto.
  :rate <id> <0..5>               - Atribui uma avaliação (rating) de 0 a 5.
  :find-tag <tag>                 - Lista fotos com a tag especificada (in-order).
  :remove <id>                    - Remove uma foto específica pelo ID.
  :remove-range <ts1> <ts2>       - Remove em lote todas as fotos no intervalo.
  :stats                          - Exibe estatísticas (total, rating médio, etc.).
  :list                           - Lista todas as fotos em ordem cronológica.
  :help                           - Mostra este menu de ajuda.
  :quit                           - Encerra o programa.
""")


def main():
    catalog = Catalog()
    print("--- Fotolog Indexado por BST Inicializado ---")
    print("Digite :help para ver os comandos disponíveis.")

    while True:
        try:
            # Lê a linha de comando do utilizador
            line = input("fotolog> ").strip()
            if not line:
                continue

            # --- PROTEÇÃO EXTRA CONTRA BUFFER SUJO ---
            # Se o terminal concatenar coisas estranhas sem o espaço (ex: '3:range'),
            # nós separamos o comando real baseado nos dois pontos ':'
            if ":" in line and not line.startswith(":"):
                # Captura apenas a partir do primeiro ':' encontrado
                line = line[line.find(":"):]
            # ------------------------------------------

            # Processa a linha usando shlex para respeitar aspas em caminhos ou tags
            parts = shlex.split(line)
            if not parts:
                continue

            command = parts[0]
            args = parts[1:]

            if command == ":quit":
                print("A encerrar o sistema... Até breve!")
                break

            elif command == ":help":
                print_help()

            elif command == ":add":
                if len(args) < 3:
                    print("Erro: Uso correto: :add <id> <ts> <path> [rating]")
                    continue
                try:
                    photo_id = int(args[0])
                    ts = args[1]
                    path = args[2]
                    rating = int(args[3]) if len(args) > 3 else 0

                    nova_foto = Photo(photo_id, ts, path, rating=rating)
                    if catalog.add(nova_foto):
                        print(f"Sucesso: Foto {photo_id} adicionada.")
                    else:
                        print(f"Erro: Já existe uma foto com o ID {photo_id}.")
                except ValueError as ve:
                    print(f"Erro de validação: {ve}")

            elif command == ":import":
                if len(args) < 1:
                    print("Erro: Uso correto: :import <manifest.json>")
                    continue
                total_importado = catalog.load(args[0])
                print(f"Importação concluída. Total de registos válidos adicionados: {total_importado}")

            elif command == ":get":
                if len(args) < 1:
                    print("Erro: Uso correto: :get <id>")
                    continue
                photo = catalog.get_by_id(int(args[0]))
                if photo:
                    print(
                        f"ID: {photo.id} | TS: {photo.ts} | Caminho: {photo.path} | Tags: {photo.tags} | Rating: {photo.rating}")
                else:
                    print("Erro: Foto não encontrada.")

            elif command == ":range":
                if len(args) < 2:
                    print("Erro: Uso correto: :range <ts1> <ts2>")
                    continue
                try:
                    photos = catalog.range_photos(args[0], args[1])
                    print(f"--- Fotos encontradas no intervalo ({len(photos)}) ---")
                    for p in photos:
                        print(p)
                except ValueError as ve:
                    print(f"Erro de validação: {ve}")

            elif command == ":nearest":
                if len(args) < 1:
                    print("Erro: Uso correto: :nearest <ts>")
                    continue
                try:
                    photo = catalog.nearest_photo(args[0])
                    if photo:
                        print(f"Foto mais próxima: {photo}")
                    else:
                        print("Catálogo vazio.")
                except ValueError as ve:
                    print(f"Erro de validação: {ve}")

            elif command == ":next":
                if len(args) < 1:
                    print("Erro: Uso correto: :next <id>")
                    continue
                photo = catalog.next_of(int(args[0]))
                if photo:
                    print(f"Sucessor cronológico: {photo}")
                else:
                    print("Não há sucessor cronológico para esta foto.")

            elif command == ":prev":
                if len(args) < 1:
                    print("Erro: Uso correto: :prev <id>")
                    continue
                photo = catalog.prev_of(int(args[0]))
                if photo:
                    print(f"Predecessor cronológico: {photo}")
                else:
                    print("Não há predecessor cronológico para esta foto.")

            elif command == ":tag":
                if len(args) < 2:
                    print("Erro: Uso correto: :tag <id> <tag>")
                    continue
                if catalog.tag(int(args[0]), args[1]):
                    print(f"Tag '{args[1]}' adicionada com sucesso.")
                else:
                    print("Erro: Foto não encontrada.")

            elif command == ":rate":
                if len(args) < 2:
                    print("Erro: Uso correto: :rate <id> <0..5>")
                    continue
                if catalog.rate(int(args[0]), int(args[1])):
                    print(f"Avaliação da foto atualizada para {args[1]}.")
                else:
                    print("Erro: Certifique-se de que a foto existe e o rating está entre 0 e 5.")

            elif command == ":find-tag":
                if len(args) < 1:
                    print("Erro: Uso correto: :find-tag <tag>")
                    continue
                photos = catalog.find_by_tag(args[0])
                print(f"--- Fotos com a tag '{args[0]}' ({len(photos)}) ---")
                for p in photos:
                    print(p)

            elif command == ":remove":
                if len(args) < 1:
                    print("Erro: Uso correto: :remove <id>")
                    continue
                if catalog.remove(int(args[0])):
                    print(f"Foto {args[0]} removida com sucesso.")
                else:
                    print("Erro: Foto não encontrada.")

            elif command == ":remove-range":
                if len(args) < 2:
                    print("Erro: Uso correto: :remove-range <ts1> <ts2>")
                    continue
                try:
                    removidas = catalog.remove_range(args[0], args[1])
                    print(f"Remoção concluída. Total de fotos removidas: {removidas}")
                except ValueError as ve:
                    print(f"Erro de validação: {ve}")

            elif command == ":stats":
                s = catalog.stats()
                print(f"--- Estatísticas do Fotolog ---")
                print(f"Total de Fotos: {s['total']}")
                print(f"Mais Antiga: {s['mais_antiga']}")
                print(f"Mais Recente: {s['mais_recente']}")
                print(f"Rating Médio: {s['rating_medio']}")
                print(f"Rating Mediano: {s['rating_mediano']}")

            elif command == ":list":
                photos = catalog.bst.inorder_photos()
                print(f"--- Listagem Geral Cronológica ({len(photos)}) ---")
                for p in photos:
                    print(p)

            elif command.startswith(":"):
                print(f"Erro: Comando '{command}' desconhecido. Digite :help para ver a lista.")
            else:
                print("Erro: Comandos devem começar com ':'. Exemplo: :help")

        except Exception as e:
            print(f"Ocorreu um erro inesperado ao processar o comando: {e}")


if __name__ == "__main__":
    main()