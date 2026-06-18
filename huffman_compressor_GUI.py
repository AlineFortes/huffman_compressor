# ── Bibliotecas – todas incluídas no Python padrão ───────────
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import heapq
import struct
import os
import time


#  ALGORITMO DE HUFFMAN  (toda a lógica aqui dentro)

class NoHuffman:
    """Representa um nó da Árvore de Huffman."""
    def __init__(self, simbolo, frequencia):
        self.simbolo    = simbolo     # caractere (None nos nós internos)
        self.frequencia = frequencia  # peso do nó
        self.esquerdo   = None        # filho esquerdo → código '0'
        self.direito    = None        # filho direito  → código '1'

    def __lt__(self, outro):
        # necessário para o heapq ordenar os nós pela frequência
        return self.frequencia < outro.frequencia

    def eh_folha(self):
        return self.esquerdo is None and self.direito is None


def calcular_frequencias(texto):
    """Conta quantas vezes cada caractere aparece no texto."""
    freq = {}
    for c in texto:
        freq[c] = freq.get(c, 0) + 1
    return freq


def construir_arvore(frequencias):
    """Constrói a Árvore de Huffman usando um min-heap."""
    # caso especial: só um símbolo único no ficheiro
    if len(frequencias) == 1:
        s, f = list(frequencias.items())[0]
        raiz = NoHuffman(None, f)
        raiz.esquerdo = NoHuffman(s, f)
        return raiz

    heap = [NoHuffman(s, f) for s, f in frequencias.items()]
    heapq.heapify(heap)

    while len(heap) > 1:
        esq = heapq.heappop(heap)   # menor frequência
        dir = heapq.heappop(heap)   # segunda menor
        pai = NoHuffman(None, esq.frequencia + dir.frequencia)
        pai.esquerdo = esq
        pai.direito  = dir
        heapq.heappush(heap, pai)

    return heap[0]  # raiz da árvore


def gerar_codigos(no, prefixo="", codigos=None):
    """Percorre a árvore e gera os códigos binários de cada símbolo."""
    if codigos is None:
        codigos = {}
    if no.eh_folha():
        codigos[no.simbolo] = prefixo if prefixo else "0"
        return codigos
    if no.esquerdo:
        gerar_codigos(no.esquerdo, prefixo + "0", codigos)
    if no.direito:
        gerar_codigos(no.direito,  prefixo + "1", codigos)
    return codigos


def comprimir(caminho_entrada, caminho_saida):
    """Comprime um ficheiro .txt e guarda como .huf"""
    with open(caminho_entrada, 'r', encoding='utf-8') as f:
        texto = f.read()

    if not texto:
        raise ValueError("O ficheiro está vazio!")

    frequencias   = calcular_frequencias(texto)
    raiz          = construir_arvore(frequencias)
    codigos       = gerar_codigos(raiz)
    string_bits   = ''.join(codigos[c] for c in texto)

    # padding para completar o último byte
    padding = (8 - len(string_bits) % 8) % 8
    string_bits += '0' * padding

    dados_bytes = bytearray()
    for i in range(0, len(string_bits), 8):
        dados_bytes.append(int(string_bits[i:i+8], 2))

    with open(caminho_saida, 'wb') as f:
        # cabeçalho: número de símbolos
        f.write(struct.pack('>I', len(frequencias)))
        # tabela de frequências (codepoint Unicode + frequência)
        for simbolo, freq in frequencias.items():
            f.write(struct.pack('>I', ord(simbolo)))
            f.write(struct.pack('>I', freq))
        # padding e dados
        f.write(struct.pack('>B', padding))
        f.write(dados_bytes)

    return frequencias, codigos, len(string_bits) - padding, padding


def descomprimir(caminho_entrada, caminho_saida):
    """Descomprime um ficheiro .huf e recupera o texto original."""
    with open(caminho_entrada, 'rb') as f:
        # ler cabeçalho
        n = struct.unpack('>I', f.read(4))[0]
        frequencias = {}
        for _ in range(n):
            cp   = struct.unpack('>I', f.read(4))[0]
            freq = struct.unpack('>I', f.read(4))[0]
            frequencias[chr(cp)] = freq
        padding    = struct.unpack('>B', f.read(1))[0]
        dados_bytes = f.read()

    raiz = construir_arvore(frequencias)

    # converter bytes → bits e remover padding
    bits = ''.join(f'{b:08b}' for b in dados_bytes)
    if padding:
        bits = bits[:-padding]

    # percorrer a árvore bit a bit
    texto, no = [], raiz
    for bit in bits:
        no = no.esquerdo if bit == '0' else no.direito
        if no.eh_folha():
            texto.append(no.simbolo)
            no = raiz

    texto_final = ''.join(texto)
    with open(caminho_saida, 'w', encoding='utf-8') as f:
        f.write(texto_final)

    return texto_final


#  INTERFACE GRÁFICA  (tkinter)

COR_FUNDO    = "#0D1B2A"
COR_PAINEL   = "#1B3A5C"
COR_DESTAQUE = "#00B4D8"
COR_VERDE    = "#06D6A0"
COR_LARANJA  = "#FFB703"
COR_VERMELHO = "#EF476F"
COR_TEXTO    = "#E0F4FF"
COR_CINZA    = "#8BA5BB"
COR_BOTAO    = "#0077A8"


class AplicacaoHuffman:
    def __init__(self, raiz_janela):
        self.janela = raiz_janela
        self.janela.title("Compressor Huffman – Sistemas Multimédia – UM")
        self.janela.geometry("820x700")
        self.janela.configure(bg=COR_FUNDO)
        self.janela.resizable(True, True)

        # variáveis de estado
        self.ficheiro_selecionado = tk.StringVar(value="Nenhum ficheiro selecionado")
        self.modo = tk.StringVar(value="comprimir")  # "comprimir" ou "descomprimir"

        self._construir_interface()

    # CONSTRUÇÃO DA INTERFACE 

    def _construir_interface(self):
        # Cabeçalho 
        cabecalho = tk.Frame(self.janela, bg=COR_PAINEL, pady=12)
        cabecalho.pack(fill="x")

        tk.Label(
            cabecalho,
            text="🗜  Compressor de Arquivos  –  Algoritmo de Huffman",
            font=("Helvetica", 16, "bold"),
            bg=COR_PAINEL, fg=COR_DESTAQUE
        ).pack()

        tk.Label(
            cabecalho,
            text="Sistemas Multimédia  ·  Universidade do Mindelo  ·  2.º Ano LEI",
            font=("Helvetica", 9),
            bg=COR_PAINEL, fg=COR_CINZA
        ).pack()

        # Selector de modo 
        frame_modo = tk.Frame(self.janela, bg=COR_FUNDO, pady=14)
        frame_modo.pack(fill="x", padx=30)

        tk.Label(
            frame_modo, text="Modo:", font=("Helvetica", 11, "bold"),
            bg=COR_FUNDO, fg=COR_TEXTO
        ).pack(side="left", padx=(0, 12))

        self.btn_comprimir = tk.Button(
            frame_modo, text="📦  Comprimir",
            font=("Helvetica", 11, "bold"),
            bg=COR_BOTAO, fg="white",
            relief="flat", padx=18, pady=6, cursor="hand2",
            command=lambda: self._selecionar_modo("comprimir")
        )
        self.btn_comprimir.pack(side="left", padx=4)

        self.btn_descomprimir = tk.Button(
            frame_modo, text="📂  Descomprimir",
            font=("Helvetica", 11),
            bg=COR_PAINEL, fg=COR_CINZA,
            relief="flat", padx=18, pady=6, cursor="hand2",
            command=lambda: self._selecionar_modo("descomprimir")
        )
        self.btn_descomprimir.pack(side="left", padx=4)

        # Seleção de ficheiro 
        frame_ficheiro = tk.Frame(self.janela, bg=COR_FUNDO, pady=4)
        frame_ficheiro.pack(fill="x", padx=30)

        tk.Label(
            frame_ficheiro, text="Ficheiro:",
            font=("Helvetica", 11, "bold"),
            bg=COR_FUNDO, fg=COR_TEXTO
        ).pack(side="left", padx=(0, 10))

        tk.Label(
            frame_ficheiro,
            textvariable=self.ficheiro_selecionado,
            font=("Helvetica", 10),
            bg=COR_PAINEL, fg=COR_TEXTO,
            width=52, anchor="w", padx=10, pady=6,
            relief="flat"
        ).pack(side="left", padx=4)

        tk.Button(
            frame_ficheiro, text="📁  Escolher",
            font=("Helvetica", 10, "bold"),
            bg=COR_DESTAQUE, fg=COR_FUNDO,
            relief="flat", padx=12, pady=6, cursor="hand2",
            command=self._escolher_ficheiro
        ).pack(side="left", padx=4)

        # Botão principal 
        frame_acao = tk.Frame(self.janela, bg=COR_FUNDO, pady=12)
        frame_acao.pack(fill="x", padx=30)

        self.btn_executar = tk.Button(
            frame_acao,
            text="▶   COMPRIMIR AGORA",
            font=("Helvetica", 13, "bold"),
            bg=COR_VERDE, fg=COR_FUNDO,
            relief="flat", padx=24, pady=10, cursor="hand2",
            command=self._executar
        )
        self.btn_executar.pack(side="left", padx=4)

        tk.Button(
            frame_acao, text="🔄  Demo automática",
            font=("Helvetica", 10),
            bg=COR_PAINEL, fg=COR_TEXTO,
            relief="flat", padx=14, pady=10, cursor="hand2",
            command=self._executar_demo
        ).pack(side="left", padx=8)

        tk.Button(
            frame_acao, text="🗑  Limpar",
            font=("Helvetica", 10),
            bg=COR_PAINEL, fg=COR_CINZA,
            relief="flat", padx=14, pady=10, cursor="hand2",
            command=self._limpar
        ).pack(side="left", padx=4)

        # Barra de estatísticas 
        frame_stats = tk.Frame(self.janela, bg=COR_PAINEL, pady=10)
        frame_stats.pack(fill="x", padx=30, pady=(6, 0))

        self.lbl_original   = self._stat_label(frame_stats, "Original",    "–")
        self.lbl_comprimido = self._stat_label(frame_stats, "Comprimido",  "–")
        self.lbl_reducao    = self._stat_label(frame_stats, "Redução",     "–")
        self.lbl_simbolos   = self._stat_label(frame_stats, "Símbolos",    "–")
        self.lbl_tempo      = self._stat_label(frame_stats, "Tempo",       "–")

        # Separador
        tk.Frame(self.janela, bg=COR_DESTAQUE, height=2).pack(
            fill="x", padx=30, pady=(10, 0)
        )

        # Abas: Log / Tabela de códigos 
        self.notebook = ttk.Notebook(self.janela)
        self.notebook.pack(fill="both", expand=True, padx=30, pady=10)

        style = ttk.Style()
        style.theme_use("default")
        style.configure(
            "TNotebook", background=COR_FUNDO, borderwidth=0
        )
        style.configure(
            "TNotebook.Tab",
            background=COR_PAINEL, foreground=COR_CINZA,
            padding=[14, 6], font=("Helvetica", 10)
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", COR_BOTAO)],
            foreground=[("selected", "white")]
        )

        # Aba 1 – Log de saída
        frame_log = tk.Frame(self.notebook, bg=COR_FUNDO)
        self.notebook.add(frame_log, text="  📋  Resultado  ")

        self.area_log = scrolledtext.ScrolledText(
            frame_log,
            font=("Courier New", 10),
            bg="#0A0E1A", fg=COR_TEXTO,
            insertbackground=COR_TEXTO,
            relief="flat", padx=10, pady=10,
            state="disabled"
        )
        self.area_log.pack(fill="both", expand=True)

        # Aba 2 – Tabela de códigos
        frame_tabela = tk.Frame(self.notebook, bg=COR_FUNDO)
        self.notebook.add(frame_tabela, text="  🔢  Tabela de Códigos  ")

        colunas = ("Símbolo", "Frequência", "Código Huffman", "Bits")
        self.tabela = ttk.Treeview(
            frame_tabela, columns=colunas, show="headings", height=18
        )

        style.configure(
            "Treeview",
            background="#0A0E1A", foreground=COR_TEXTO,
            fieldbackground="#0A0E1A", rowheight=24,
            font=("Courier New", 10)
        )
        style.configure(
            "Treeview.Heading",
            background=COR_PAINEL, foreground=COR_DESTAQUE,
            font=("Helvetica", 10, "bold")
        )

        for col in colunas:
            self.tabela.heading(col, text=col)

        self.tabela.column("Símbolo",       width=120, anchor="center")
        self.tabela.column("Frequência",    width=120, anchor="center")
        self.tabela.column("Código Huffman",width=220, anchor="center")
        self.tabela.column("Bits",          width=80,  anchor="center")

        scroll_tabela = ttk.Scrollbar(
            frame_tabela, orient="vertical", command=self.tabela.yview
        )
        self.tabela.configure(yscrollcommand=scroll_tabela.set)
        self.tabela.pack(side="left", fill="both", expand=True)
        scroll_tabela.pack(side="right", fill="y")

        # Rodapé 
        rodape = tk.Frame(self.janela, bg=COR_PAINEL, pady=5)
        rodape.pack(fill="x", side="bottom")
        tk.Label(
            rodape,
            text="Universidade do Mindelo  ·  Sistemas Multimédia  ·  Algoritmo de Huffman (1952)",
            font=("Helvetica", 8), bg=COR_PAINEL, fg=COR_CINZA
        ).pack()

        # mensagem inicial no log
        self._log("Bem-vindo ao Compressor Huffman!\n", COR_DESTAQUE)
        self._log("─" * 55 + "\n", COR_CINZA)
        self._log("1. Escolhe o modo:  Comprimir  ou  Descomprimir\n")
        self._log("2. Clica em  📁 Escolher  para selecionar o ficheiro\n")
        self._log("3. Clica em  ▶ COMPRIMIR AGORA  para executar\n\n")
        self._log("Ou clica em  🔄 Demo automática  para ver um exemplo!\n", COR_VERDE)

    def _stat_label(self, pai, titulo, valor):
        """Cria um label de estatística no painel de stats."""
        frame = tk.Frame(pai, bg=COR_PAINEL, padx=14)
        frame.pack(side="left", expand=True)
        tk.Label(
            frame, text=titulo.upper(),
            font=("Helvetica", 7, "bold"),
            bg=COR_PAINEL, fg=COR_CINZA
        ).pack()
        lbl = tk.Label(
            frame, text=valor,
            font=("Helvetica", 13, "bold"),
            bg=COR_PAINEL, fg=COR_TEXTO
        )
        lbl.pack()
        return lbl

    # LÓGICA DOS BOTÕES 

    def _selecionar_modo(self, modo):
        self.modo.set(modo)
        if modo == "comprimir":
            self.btn_comprimir.config(bg=COR_BOTAO, fg="white", font=("Helvetica", 11, "bold"))
            self.btn_descomprimir.config(bg=COR_PAINEL, fg=COR_CINZA, font=("Helvetica", 11))
            self.btn_executar.config(text="▶   COMPRIMIR AGORA", bg=COR_VERDE)
        else:
            self.btn_comprimir.config(bg=COR_PAINEL, fg=COR_CINZA, font=("Helvetica", 11))
            self.btn_descomprimir.config(bg=COR_BOTAO, fg="white", font=("Helvetica", 11, "bold"))
            self.btn_executar.config(text="▶   DESCOMPRIMIR AGORA", bg=COR_LARANJA)
        self.ficheiro_selecionado.set("Nenhum ficheiro selecionado")

    def _escolher_ficheiro(self):
        if self.modo.get() == "comprimir":
            tipos = [("Ficheiros de texto", "*.txt"), ("Todos os ficheiros", "*.*")]
        else:
            tipos = [("Ficheiros Huffman", "*.huf"), ("Todos os ficheiros", "*.*")]

        caminho = filedialog.askopenfilename(filetypes=tipos)
        if caminho:
            self.ficheiro_selecionado.set(caminho)

    def _executar(self):
        caminho = self.ficheiro_selecionado.get()

        if caminho == "Nenhum ficheiro selecionado":
            messagebox.showwarning("Atenção", "Escolhe primeiro um ficheiro!")
            return

        if not os.path.exists(caminho):
            messagebox.showerror("Erro", f"Ficheiro não encontrado:\n{caminho}")
            return

        self._limpar_log()

        if self.modo.get() == "comprimir":
            self._fazer_comprimir(caminho)
        else:
            self._fazer_descomprimir(caminho)

    def _fazer_comprimir(self, caminho_entrada):
        pasta   = os.path.dirname(caminho_entrada)
        nome    = os.path.splitext(os.path.basename(caminho_entrada))[0]
        saida   = os.path.join(pasta, nome + ".huf")

        self._log("📦 A COMPRIMIR\n", COR_DESTAQUE)
        self._log("─" * 55 + "\n", COR_CINZA)
        self._log(f"Entrada : {os.path.basename(caminho_entrada)}\n")
        self._log(f"Saída   : {os.path.basename(saida)}\n\n")

        try:
            t0 = time.time()
            frequencias, codigos, total_bits, padding = comprimir(caminho_entrada, saida)
            tempo = time.time() - t0

            tam_orig  = os.path.getsize(caminho_entrada)
            tam_comp  = os.path.getsize(saida)
            reducao   = (1 - tam_comp / tam_orig) * 100

            # atualizar stats
            self.lbl_original.config(  text=f"{tam_orig} B",  fg=COR_TEXTO)
            self.lbl_comprimido.config(text=f"{tam_comp} B",  fg=COR_TEXTO)
            cor_red = COR_VERDE if reducao > 0 else COR_VERMELHO
            self.lbl_reducao.config(   text=f"{reducao:.1f}%", fg=cor_red)
            self.lbl_simbolos.config(  text=str(len(frequencias)), fg=COR_TEXTO)
            self.lbl_tempo.config(     text=f"{tempo:.3f}s", fg=COR_TEXTO)

            # log de resultado
            self._log("✅ COMPRESSÃO CONCLUÍDA\n\n", COR_VERDE)
            self._log(f"  Tamanho original  : {tam_orig:>8} bytes\n")
            self._log(f"  Tamanho comprimido: {tam_comp:>8} bytes\n")
            self._log(f"  Redução           : {reducao:>8.1f} %\n", cor_red)
            self._log(f"  Símbolos únicos   : {len(frequencias):>8}\n")
            self._log(f"  Total de bits     : {total_bits:>8}\n")
            self._log(f"  Padding           : {padding:>8} bit(s)\n")
            self._log(f"  Tempo             : {tempo:>8.4f} s\n\n")

            if reducao > 0:
                self._log(f"  Ficheiro guardado em:\n  {saida}\n", COR_VERDE)
            else:
                self._log("  ℹ️  Ficheiro pequeno – o cabeçalho pesa mais que os dados.\n", COR_LARANJA)
                self._log("  Testa com ficheiros maiores (> 1 KB) para ver redução real.\n", COR_LARANJA)
                self._log(f"\n  Ficheiro guardado em:\n  {saida}\n", COR_CINZA)

            # preencher tabela de códigos
            self._preencher_tabela(frequencias, codigos)
            self.notebook.select(1)  # mostrar aba da tabela

        except Exception as e:
            self._log(f"\n❌ ERRO: {e}\n", COR_VERMELHO)
            messagebox.showerror("Erro", str(e))

    def _fazer_descomprimir(self, caminho_entrada):
        pasta = os.path.dirname(caminho_entrada)
        nome  = os.path.splitext(os.path.basename(caminho_entrada))[0]
        saida = os.path.join(pasta, nome + "_recuperado.txt")

        self._log("📂 A DESCOMPRIMIR\n", COR_LARANJA)
        self._log("─" * 55 + "\n", COR_CINZA)
        self._log(f"Entrada : {os.path.basename(caminho_entrada)}\n")
        self._log(f"Saída   : {os.path.basename(saida)}\n\n")

        try:
            t0 = time.time()
            texto = descomprimir(caminho_entrada, saida)
            tempo = time.time() - t0

            tam_comp = os.path.getsize(caminho_entrada)
            tam_rec  = os.path.getsize(saida)

            self.lbl_original.config(  text="–",           fg=COR_CINZA)
            self.lbl_comprimido.config(text=f"{tam_comp} B", fg=COR_TEXTO)
            self.lbl_reducao.config(   text="–",           fg=COR_CINZA)
            self.lbl_simbolos.config(  text=f"{len(texto)} chars", fg=COR_TEXTO)
            self.lbl_tempo.config(     text=f"{tempo:.3f}s", fg=COR_TEXTO)

            self._log("✅ DESCOMPRESSÃO CONCLUÍDA\n\n", COR_VERDE)
            self._log(f"  Tamanho comprimido : {tam_comp:>8} bytes\n")
            self._log(f"  Tamanho recuperado : {tam_rec:>8} bytes\n")
            self._log(f"  Caracteres         : {len(texto):>8}\n")
            self._log(f"  Tempo              : {tempo:>8.4f} s\n\n")
            self._log(f"  Ficheiro guardado em:\n  {saida}\n", COR_VERDE)

            # preview do texto recuperado
            self._log("\n── Pré-visualização do texto recuperado ──\n\n", COR_CINZA)
            preview = texto[:400] + ("..." if len(texto) > 400 else "")
            self._log(preview + "\n", COR_TEXTO)

        except Exception as e:
            self._log(f"\n❌ ERRO: {e}\n", COR_VERMELHO)
            messagebox.showerror("Erro", str(e))

    def _executar_demo(self):
        """Corre uma demonstração automática com texto de exemplo."""
        self._limpar_log()
        self._limpar_tabela()

        texto_demo = () * 8  # repetir para ter ficheiro maior

        # ficheiros temporários
        tmp_txt = "_demo_huffman_entrada.txt"
        tmp_huf = "_demo_huffman.huf"
        tmp_rec = "_demo_huffman_recuperado.txt"

        try:
            with open(tmp_txt, 'w', encoding='utf-8') as f:
                f.write(texto_demo)

            self._log("🎓 DEMONSTRAÇÃO AUTOMÁTICA\n", COR_DESTAQUE)
            self._log("─" * 55 + "\n", COR_CINZA)
            self._log(f"Texto de entrada: {len(texto_demo)} caracteres\n\n")

            # comprimir
            t0 = time.time()
            frequencias, codigos, total_bits, padding = comprimir(tmp_txt, tmp_huf)
            t_comp = time.time() - t0

            tam_orig = os.path.getsize(tmp_txt)
            tam_comp = os.path.getsize(tmp_huf)
            reducao  = (1 - tam_comp / tam_orig) * 100

            self._log("📦 COMPRESSÃO\n", COR_VERDE)
            self._log(f"  Original  : {tam_orig} bytes\n")
            self._log(f"  Comprimido: {tam_comp} bytes\n")
            self._log(f"  Redução   : {reducao:.1f}%\n", COR_VERDE)
            self._log(f"  Tempo     : {t_comp:.4f}s\n\n")

            # descomprimir
            t0 = time.time()
            texto_rec = descomprimir(tmp_huf, tmp_rec)
            t_dec = time.time() - t0

            self._log("📂 DESCOMPRESSÃO\n", COR_LARANJA)
            self._log(f"  Caracteres recuperados: {len(texto_rec)}\n")
            self._log(f"  Tempo: {t_dec:.4f}s\n\n")

            # verificar integridade
            if texto_demo == texto_rec:
                self._log("✅ VERIFICAÇÃO PASSOU!\n", COR_VERDE)
                self._log("   O texto recuperado é 100% idêntico ao original.\n\n", COR_VERDE)
            else:
                self._log("❌ VERIFICAÇÃO FALHOU – algo correu mal.\n", COR_VERMELHO)

            # atualizar stats
            self.lbl_original.config(  text=f"{tam_orig} B",  fg=COR_TEXTO)
            self.lbl_comprimido.config(text=f"{tam_comp} B",  fg=COR_TEXTO)
            self.lbl_reducao.config(   text=f"{reducao:.1f}%", fg=COR_VERDE)
            self.lbl_simbolos.config(  text=str(len(frequencias)), fg=COR_TEXTO)
            self.lbl_tempo.config(     text=f"{t_comp:.3f}s", fg=COR_TEXTO)

            # tabela de códigos
            self._preencher_tabela(frequencias, codigos)
            self._log("─" * 55 + "\n", COR_CINZA)
            self._log("Top 5 códigos mais curtos:\n\n", COR_CINZA)
            top5 = sorted(codigos.items(), key=lambda x: len(x[1]))[:5]
            for s, c in top5:
                self._log(f"  {repr(s):<10}  freq={frequencias[s]:<5}  código={c}\n")

        except Exception as e:
            self._log(f"\n❌ ERRO na demo: {e}\n", COR_VERMELHO)
        finally:
            # limpar ficheiros temporários
            for f in [tmp_txt, tmp_huf, tmp_rec]:
                if os.path.exists(f):
                    os.remove(f)

    # AUXILIARES 

    def _log(self, mensagem, cor=None):
        """Escreve uma linha na área de log com cor opcional."""
        self.area_log.config(state="normal")
        if cor:
            tag = f"cor_{cor.replace('#','')}"
            self.area_log.tag_config(tag, foreground=cor)
            self.area_log.insert("end", mensagem, tag)
        else:
            self.area_log.insert("end", mensagem)
        self.area_log.see("end")
        self.area_log.config(state="disabled")

    def _limpar_log(self):
        self.area_log.config(state="normal")
        self.area_log.delete("1.0", "end")
        self.area_log.config(state="disabled")
        self._limpar_tabela()
        for lbl in [self.lbl_original, self.lbl_comprimido,
                    self.lbl_reducao, self.lbl_simbolos, self.lbl_tempo]:
            lbl.config(text="–", fg=COR_TEXTO)

    def _limpar(self):
        self._limpar_log()
        self.ficheiro_selecionado.set("Nenhum ficheiro selecionado")
        self._log("Log limpo. Pronto para um novo ficheiro!\n", COR_CINZA)

    def _limpar_tabela(self):
        for row in self.tabela.get_children():
            self.tabela.delete(row)

    def _preencher_tabela(self, frequencias, codigos):
        """Preenche a aba de tabela de códigos Huffman."""
        self._limpar_tabela()
        # ordenar por frequência decrescente
        ordenado = sorted(codigos.items(), key=lambda x: -frequencias[x[0]])
        for i, (simbolo, codigo) in enumerate(ordenado):
            tag = "par" if i % 2 == 0 else "impar"
            self.tabela.insert(
                "", "end",
                values=(repr(simbolo), frequencias[simbolo], codigo, len(codigo)),
                tags=(tag,)
            )
        self.tabela.tag_configure("par",   background="#0D1B2A")
        self.tabela.tag_configure("impar", background="#0F2235")


#  ARRANQUE DA APLICAÇÃO

if __name__ == "__main__":
    janela = tk.Tk()

    # ícone da janela (tenta usar emoji como ícone no título)
    try:
        janela.iconbitmap(default="")
    except Exception:
        pass

    app = AplicacaoHuffman(janela)
    janela.mainloop()
