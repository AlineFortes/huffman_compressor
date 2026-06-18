import heapq  # Módulo da biblioteca padrão para fila de prioridade (min-heap)


# CLASSE: NoHuffman
# Representa um nó da árvore binária de Huffman.
# Pode ser um nó folha (com símbolo) ou nó interno (sem símbolo).

class NoHuffman:
    def __init__(self, simbolo, frequencia):
        """
        Inicializa um nó da árvore de Huffman.

        Parâmetros:
            simbolo    (str ou None): O caractere que este nó representa.
                                     É None nos nós internos (não-folha).
            frequencia (int)        : A frequência/peso deste nó.
                                     Nos nós internos, é a soma dos filhos.
        """
        self.simbolo = simbolo          # Caractere (só nos nós folha)
        self.frequencia = frequencia    # Peso do nó
        self.esquerdo = None            # Filho esquerdo (código '0')
        self.direito = None             # Filho direito (código '1')

    def __lt__(self, outro):
        """
        Operador de comparação "menor que" (<).
        Necessário para que o heapq consiga ordenar os nós
        automaticamente pelo campo 'frequencia'.
        """
        return self.frequencia < outro.frequencia

    def eh_folha(self):
        """
        Verifica se este nó é uma folha (não tem filhos).
        Os nós folha são os que contêm um símbolo real.
        """
        return self.esquerdo is None and self.direito is None


# FUNÇÃO: calcular_frequencias
# Conta quantas vezes cada caractere aparece no texto.

def calcular_frequencias(texto):
    """
    Percorre o texto e conta a frequência de cada caractere.

    Parâmetro:
        texto (str): O conteúdo do ficheiro a comprimir.

    Retorna:
        dict: Dicionário { caractere: frequência }.
              Exemplo: {'a': 5, 'b': 2, 'c': 1}
    """
    frequencias = {}

    for caractere in texto:
        # Se o caractere já existe no dicionário, incrementa;
        # caso contrário, inicia a contagem em 0 e soma 1.
        frequencias[caractere] = frequencias.get(caractere, 0) + 1

    return frequencias


# FUNÇÃO: construir_arvore
# Constrói a Árvore de Huffman a partir das frequências.

def construir_arvore(frequencias):
    """
    Algoritmo de construção da Árvore de Huffman usando min-heap.

    Passos do algoritmo:
        1. Criar um nó folha para cada símbolo e inserir no heap.
        2. Repetir até restar 1 nó no heap:
            a. Extrair os 2 nós de menor frequência (A e B).
            b. Criar nó interno com frequência = freq(A) + freq(B).
            c. A → filho esquerdo, B → filho direito.
            d. Inserir o nó interno de volta no heap.
        3. O nó final é a raiz da árvore.

    Parâmetro:
        frequencias (dict): Dicionário { símbolo: frequência }.

    Retorna:
        NoHuffman: A raiz da árvore de Huffman construída.
    """
    # Caso especial: ficheiro com apenas um tipo de caractere.
    # Cria uma árvore mínima com apenas a raiz e um filho.
    if len(frequencias) == 1:
        simbolo, freq = list(frequencias.items())[0]
        raiz = NoHuffman(None, freq)
        raiz.esquerdo = NoHuffman(simbolo, freq)
        return raiz

    # Passo 1: Criar lista de nós folha e transformar em min-heap
    heap = [NoHuffman(s, f) for s, f in frequencias.items()]
    heapq.heapify(heap)  # O(n) – organiza a lista como heap mínimo

    # Passo 2: Construir a árvore combinando os dois nós de menor peso
    while len(heap) > 1:
        # Extrai os dois nós com menor frequência – O(log n) cada
        esquerdo = heapq.heappop(heap)
        direito = heapq.heappop(heap)

        # Cria o nó pai com frequência = soma dos dois filhos
        # O nó pai não tem símbolo (é nó interno)
        pai = NoHuffman(None, esquerdo.frequencia + direito.frequencia)
        pai.esquerdo = esquerdo
        pai.direito = direito

        # Insere o nó pai de volta no heap – O(log n)
        heapq.heappush(heap, pai)

    # Passo 3: O único nó restante é a raiz da árvore
    return heap[0]



# FUNÇÃO: gerar_codigos
# Percorre a árvore recursivamente e atribui códigos binários.

def gerar_codigos(no, prefixo="", codigos=None):
    """
    Gera os códigos de Huffman percorrendo a árvore em profundidade (DFS).

    Regra de codificação:
        - Ao descer para o filho ESQUERDO → acrescenta '0' ao prefixo
        - Ao descer para o filho DIREITO  → acrescenta '1' ao prefixo
        - Quando chega a um nó FOLHA      → atribui o prefixo como código

    Parâmetros:
        no      (NoHuffman): O nó atual da travessia.
        prefixo (str)      : O código acumulado até ao nó atual.
        codigos (dict)     : Dicionário onde os códigos são guardados.

    Retorna:
        dict: { símbolo: código_binário }
              Exemplo: {'a': '0', 'b': '10', 'c': '11'}
    """
    # Inicializa o dicionário apenas na primeira chamada (raiz)
    if codigos is None:
        codigos = {}

    # Caso base: nó é folha → guarda o código deste símbolo
    if no.eh_folha():
        # Se o prefixo está vazio (árvore com um único nó), usa '0'
        codigos[no.simbolo] = prefixo if prefixo else "0"
        return codigos

    # Recursão: desce para filho esquerdo adicionando '0'
    if no.esquerdo:
        gerar_codigos(no.esquerdo, prefixo + "0", codigos)

    # Recursão: desce para filho direito adicionando '1'
    if no.direito:
        gerar_codigos(no.direito, prefixo + "1", codigos)

    return codigos


# FUNÇÃO: imprimir_arvore (debug/visualização)
# Imprime a estrutura da árvore de forma legível no terminal.

def imprimir_arvore(no, nivel=0, direcao="raiz"):
    """
    Imprime a árvore de Huffman de forma visual no terminal.
    Útil para depuração e compreensão da estrutura.

    Parâmetros:
        no        (NoHuffman): O nó atual.
        nivel     (int)      : Profundidade na árvore (para indentação).
        direcao   (str)      : Indica se é raiz, filho esquerdo ou direito.
    """
    if no is None:
        return

    # Indentação visual baseada no nível da árvore
    indent = "    " * nivel
    seta = "└── " if nivel > 0 else ""

    if no.eh_folha():
        # Nó folha: mostra o símbolo e a frequência
        simbolo_repr = repr(no.simbolo)  # Mostra '\n' para newline, etc.
        print(f"{indent}{seta}[{simbolo_repr}] freq={no.frequencia} ({direcao})")
    else:
        # Nó interno: mostra apenas a frequência acumulada
        print(f"{indent}{seta}[interno] freq={no.frequencia} ({direcao})")

    # Percorre recursivamente os filhos
    imprimir_arvore(no.esquerdo, nivel + 1, "esq '0'")
    imprimir_arvore(no.direito, nivel + 1, "dir '1'")
