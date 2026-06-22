# Fotolog Indexado por Árvore Binária de Busca (BST)


---

## 1. Descrição do Projeto
Este projeto consiste no desenvolvimento do núcleo lógico de um **Fotolog** — um acervo digital de fotografias organizadas cronologicamente. O sistema utiliza uma arquitetura híbrida de dados para garantir alta eficiência nas operações:
* **Índice Principal (Cronológico):** Uma Árvore Binária de Busca (`PhotoBST`), herdada e estendida a partir da classe base fornecida em aula, em que a chave de ordenação é uma estrutura composta.
* **Índice Secundário (Acesso Direto):** Um dicionário nativo do Python que mapeia o identificador único (`id`) para o objeto da foto, garantindo buscas e edições de metadados em tempo constante.

A interface com o utilizador é disponibilizada por meio de um loop interativo de terminal (REPL), permitindo a manipulação e consulta do acervo em tempo real.

---

## 2. Decisões de Projeto

### 2.1. Chave Composta e Desempate Determinístico
Como exigido pela especificação, o sistema deve suportar múltiplas fotos com o mesmo *timestamp*. Para assegurar a propriedade de busca da BST e evitar colisões na árvore, implementamos uma **chave composta determinística** sob a forma de uma tupla: `(timestamp, id)`.
Os operadores de comparação da classe `Photo` (`__lt__`, `__le__`, `__gt__`, `__ge__`, `__eq__`) foram sobrecarregados para respeitar esta hierarquia. Se duas fotografias forem registradas exatamente no mesmo segundo, o critério de desempate será o menor ID numérico.

### 2.2. Otimização de Consultas por Intervalo e Proximidade
* **Busca por Intervalo (`range_search`):** Em vez de realizar uma travessia linear ingênua por todo o acervo, o algoritmo avalia os limites `[ts1, ts2]` em cada nó. Se o valor máximo do nó atual for menor que `ts1`, a subárvore esquerda é completamente podada. Se for maior que `ts2`, a subárvore direita é ignorada. Isso garante uma complexidade de $O(\log n + k)$, onde $k$ é o número de elementos retornados.
* **Vizinho mais Próximo (`nearest_search`):** O algoritmo desce pela árvore guardando o nó que minimiza a distância absoluta $|p.ts - ts\_alvo|$. Em caso de empate exato de distância (equidistância entre dois nós vizinhos), o critério de desempate escolhe deterministicamente a menor chave de acordo com o operador `<`.

### 2.3. Subida Pelo Pai (`Successor` e `Predecessor`)
Para contornar as limitações estruturais da árvore base fornecida, os métodos `next_of` e `prev_of` na camada do `Catalog` implementam algoritmos clássicos de subida pelo ponteiro `parent_node()`. Quando um nó não possui filho direito (para sucessor) ou filho esquerdo (para predecessor), o algoritmo sobe iterativamente pelos ancestrais até identificar a inversão de direção necessária, cumprindo rigorosamente os requisitos de projeto.

### 2.4. Tratamento Flexível de Tempo
Para proporcionar uma boa experiência de uso no REPL, todas as funções que recebem um parâmetro temporal realizam coerção de tipos dinâmica utilizando blocos `try/except`:
1. Se a entrada consistir em uma sequência puramente numérica, ela é tratada diretamente como um *Timestamp Unix* inteiro.
2. Caso contrário, a string é submetida a um *parser* iterativo que aceita os padrões ISO `YYYY-MM-DD HH:MM:SS`, `YYYY-MM-DD HH:MM` e `YYYY-MM-DD`.

---

## 3. Como Executar o Projeto

Certifique-se de estar utilizando o ambiente virtual (`.venv`) configurado com o Python 3.10 ou superior. Nenhuma biblioteca externa é necessária (o projeto utiliza estritamente o ecossistema padrão).

### 3.1. Executar a Aplicação Interativa (REPL)
No terminal da raiz do projeto, execute:
```bash
python repl.p
````
### 3.2. Comandos de uso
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

### 3.3. Exemplo de seção

fotolog> :import fotos_teste.json

Importação concluída. Total de registos válidos adicionados: 3

fotolog> :list

--- Listagem Geral Cronológica (3) ---

Photo(id=1, ts=1718928000, path='/imagens/verao_praia.jpg', rating=5)

Photo(id=2, ts=1719075600, path='/imagens/surf_campeonato.jpg', rating=4)

Photo(id=3, ts=1767236400, path='/imagens/ano_novo_familia.jpg', rating=5)

fotolog> :tag 2 oceano

Tag 'oceano' adicionada com sucesso.

fotolog> :rate 2 5

Avaliação da foto atualizada para 5.

## 4. Limitações Conhecidas

1. **Degeneração e Falta de Balanceamento da Árvore (Pior Caso):**
   Como o projeto estende a classe `BinaryTree` original estudada em aula (que não possui rotinas de rotação automática), a árvore está sujeita a ficar severamente desbalanceada. Se o usuário inserir as fotos em ordem estritamente cronológica (por exemplo, importando um histórico antigo ordenado), a BST se degenerará em uma lista encadeada (árvore zigue-zague ou degenerada). Nesses cenários, a complexidade das buscas, inserções e remoções decairá de $O(\log n)$ para o pior caso, que é $O(n)$.

2. **Custo de Memória Duplicado (Arquitetura Híbrida):**
   Para garantir que a busca por ID e a edição de metadados ocorram em tempo constante $O(1)$, mantemos um índice secundário (dicionário). Embora isso otimize drasticamente a velocidade, cria uma limitação de espaço: cada foto inserida ocupa memória simultaneamente na árvore binária (com ponteiros para filho esquerdo, direito e pai) e na tabela de dispersão do dicionário, duplicando as referências em memória RAM.

3. **Dependência do Fuso Horário (Timezone) Local:**
   A conversão de strings de data legíveis (formatos ISO) para segundos absolutos baseia-se na biblioteca `datetime.timestamp()` nativa do Python. Essa função utiliza a configuração de fuso horário da máquina local para calcular a época Unix. Portanto, se o mesmo manifesto JSON for importado em computadores configurados em fusos horários diferentes, os inteiros gerados para o `ts` serão ligeiramente diferentes, o que pode afetar testes rigorosos de equidistância.

4. **Persistência de Dados Manual (Não-Reativa):**
   A sincronização com o sistema de arquivos (JSON) não ocorre de forma reativa a cada comando. Se o usuário utilizar os comandos `:add`, `:tag`, `:rate` ou `:remove`, as alterações são salvas estritamente em memória RAM. Caso ocorra uma queda de energia ou o terminal seja fechado sem a execução explícita do método de salvamento, os dados modificados na sessão atual serão permanentemente perdidos.

