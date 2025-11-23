import sys


class Node:
    """Nó da lista duplamente encadeada.
    Guarda uma cópia do mapa (matriz de listas de caracteres) e a posição do agente.
    """
    def __init__(self, mapa, pos):
        self.mapa = mapa # é uma cópia daquele momento do jogo
        self.pos = pos # salva posição do agente naquele instante/tupla (x, y)
        self.prev = None #Ponteiro para o nó anterior
        self.next = None # Ponteiro para o próximo nó


class DoublyLinkedHistory:
    """Histórico implementado como lista duplamente encadeada.
    Mantém um ponteiro para o estado atual (self.current).
    """
    def __init__(self):
        self.head = None # primeiro nó
        self.tail = None # último nó
        self.current = None # nó correspondente ao estado atual
        self._size = 0

    def is_empty(self):
        """Retorna True se não há estados armazenados."""
        return self.head is None

    def append(self, mapa, pos):
        """Insere um novo nó no final da lista."""
        copia_mapa = [linha[:] for linha in mapa]
        new_node = Node(copia_mapa, pos)

        if self.is_empty():
            self.head = self.tail = new_node
        else:
            self.tail.next = new_node
            new_node.prev = self.tail
            self.tail = new_node

        self._size += 1
        return new_node

    def append_after_current(self, mapa, pos):
        """Anexa um novo estado **após** o estado atual.
        Se existirem estados 'futuros' (current.next), eles são descartados — comportamento típico de undo/redo.
        """
        copia_mapa = [linha[:] for linha in mapa]
        novo = Node(copia_mapa, pos)

        if self.is_empty():
            self.head = self.tail = self.current = novo
            self._size += 1
            return

        if self.current.next is not None:
            node_to_remove = self.current.next
            while node_to_remove:
                 self._size -= 1 # Decrementa o tamanho para cada nó removido
                 node_to_remove = node_to_remove.next
                 
            self.current.next = None
            self.tail = self.current # Atualiza self.tail para self.current
            
        # Adiciona o novo nó
        self.current.next = novo
        novo.prev = self.current
        self.tail = novo
        self.current = novo
        self._size += 1

    def unlink(self, node):
        """Remove um nó da lista, ajustando os ponteiros."""
        if node.prev:
            node.prev.next = node.next
        else:
            self.head = node.next 
        if node.next:
            node.next.prev = node.prev
        else:
            self.tail = node.prev
        self._size -= 1

    def get_first(self):
        """Retorna o primeiro nó da lista (head)."""
        return self.head

    def get_last(self):
        """Retorna o último nó da lista (tail)."""
        return self.tail

    def __iter__(self):
        """Permite percorrer a lista usando 'for'."""
        node = self.head
        while node:
            yield node
            node = node.next

    def __len__(self):
        """Retorna quantos nós existem na lista."""
        return self._size

    def __str__(self):
        """Retorna uma representação em texto dos elementos da lista."""
        if self.is_empty():
            return "[vazia]"
        node = self.head
        s = ""
        while node:
            # Utilizando a posição para representação, já que 'node.data' não existe
            s += str(node.pos) 
            if node.next:
                s += " <-> "
            node = node.next
        return s

    def voltar_n(self, n):
        """Move o ponteiro current n estados para trás (se possível).
        Retorna o nó atual após a operação.
        """
        for _ in range(n):
            if self.current is None:
                break
            if self.current.prev is not None:
                self.current = self.current.prev
            else: 
                break
        return self.current 

    def obter_estado_atual(self):
        """Fornece o estado atual do simulador."""
        if self.current is None:
            return None, None
        return self.current.mapa, self.current.pos


class SimuladorMapa:
    """Representa e manipula o mapa, e interage com o histórico."""

    def __init__(self, mapa_inicial):
        self.mapa_inicial = [list(linha) for linha in mapa_inicial]
        self.mapa_atual = [linha[:] for linha in self.mapa_inicial]
        self.posicao_agente = self._encontrar_agente(self.mapa_atual)
        self.hist = DoublyLinkedHistory()
        self.salvar_estado()

    def mover_para(self, nx, ny):
        """
        [CORREÇÃO] Lógica de atualização de mapa movida para cá para garantir 
        que apenas o rastro '.' seja deixado e o 'S' seja movido.
        """
        x, y = self.posicao_agente

        if not self.nao_quebra_parede(nx, ny):
            return

        self.mapa_atual[x][y] = '.'  # Deixa o rastro na célula antiga
        self.posicao_agente = (nx, ny) # Atualiza a posição
        self.mapa_atual[nx][ny] = 'S'  # Coloca o 'S' na nova posição
        self.salvar_estado() # Salva o novo estado

    def cima(self):
        x, y = self.posicao_agente
        self.mover_para(x - 1, y)

    def baixo(self):
        x, y = self.posicao_agente
        self.mover_para(x + 1, y)

    def esquerda(self):
        x, y = self.posicao_agente
        self.mover_para(x, y - 1)

    def direita(self):
        x, y = self.posicao_agente
        self.mover_para(x, y + 1)
    
    def _encontrar_agente(self, mapa):
        """Procura o caractere 'S' no mapa e retorna a posição (linha, coluna)."""
        for i in range(len(mapa)):
            for j in range(len(mapa[i])):
                if mapa[i][j] == 'S':
                    return (i, j)
        return (1, 1)

    def mostrar_mapa(self):
        """Imprime o mapa atual no stdout, linha por linha."""
        for linha in self.mapa_atual:
            print("".join(linha))

    def salvar_estado(self):
        """Salva o estado (cópia do mapa + posição) no histórico, após ação."""
        self.hist.append_after_current(self.mapa_atual, self.posicao_agente)

    def carregar_estado_do_no(self, node):
        """Carrega no simulador o estado guardado no node (usa cópia para mapa_atual)."""
        if node is None:
            return
        self.mapa_atual = [linha[:] for linha in node.mapa]
        self.posicao_agente = node.pos

    def restart(self):
        """Restaura mapa e posição iniciais (exatamente como no começo)."""
        self.mapa_atual = [linha[:] for linha in self.mapa_inicial] 
        self.posicao_agente = self._encontrar_agente(self.mapa_atual)
        self.salvar_estado()

    def nao_quebra_parede(self, nx, ny):
        """Verifica se (nx,ny) está dentro dos limites e não é parede (#)."""
        rows = len(self.mapa_atual)
        cols = len(self.mapa_atual[0])
        if nx < 0 or ny < 0 or nx >= rows or ny >= cols:
            return False
        if self.mapa_atual[nx][ny] == '#':
            return False
        return True

    def quebrar_parede(self):
        """
        [CORREÇÃO] Adiciona 'changed' para só salvar o estado se alguma parede for quebrada.
        """
        x, y = self.posicao_agente
        rows = len(self.mapa_atual)
        cols = len(self.mapa_atual[0])
        direcoes = [(-1,0),(1,0),(0,-1),(0,1)]
        
        changed = False # Flag para rastrear se alguma parede foi quebrada

        for dx, dy in direcoes:
            nx, ny = x + dx, y + dy
            # checar limites: não quebra as bordas do mapa (linha/coluna 0 e max-1)
            if nx <= 0 or ny <= 0 or nx >= rows - 1 or ny >= cols - 1:
                continue
                
            if self.mapa_atual[nx][ny] == '#':
                self.mapa_atual[nx][ny] = ' ' # quebra a parede interior
                changed = True # Marca a mudança
                
        if changed: # Salva estado SOMENTE se houve alteração
            self.salvar_estado()


def executar(mapa_inicial, comandos):
    sim = SimuladorMapa(mapa_inicial)
    for cmd in comandos:
        if cmd=="MOSTRAR_MAPA": sim.mostrar_mapa()
        elif cmd=="CIMA": sim.cima()
        elif cmd=="BAIXO": sim.baixo()
        elif cmd=="ESQUERDA": sim.esquerda()
        elif cmd=="DIREITA": sim.direita()
        elif cmd=="QUEBRAR_PAREDE": sim.quebrar_parede()
        elif cmd=="RESTART": sim.restart()
        elif cmd.startswith("VOLTAR"):
            partes = cmd.split()
            n = int(partes[1]) if len(partes)>1 else 1
            estado = sim.hist.voltar_n(n) 
            if estado:
                sim.carregar_estado_do_no(estado)


def ler_entrada():
    mapa=[]
    comandos=[]
    lendo_mapa=True
    for linha in sys.stdin:
        linha = linha.rstrip("\n")
        if linha=="":
            continue
        # Verifica se a linha pertence ao mapa (#, S ou ' ' no começo da linha)
        if (linha.startswith('#') or linha.startswith('S') or linha.startswith(' ')) and lendo_mapa:
             if linha.strip() != "": 
                 mapa.append(linha)
        else:
            if lendo_mapa: # Transiciona do modo mapa para comandos
                lendo_mapa = False
            comandos.append(linha)
    return mapa, comandos


if __name__=="__main__":
    mapa, comandos = ler_entrada()
    if mapa:
        executar(mapa, comandos)