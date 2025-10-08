import random
from abc import ABC, abstractmethod

# PASSO 1: CLASSES BASE E ABSTRATAS 

class SerVivo(ABC):
    def __init__(self, energia):
        self.energia = energia
        self.esta_vivo = True

    @abstractmethod
    def ciclo_de_vida(self, ecossistema):
        """Define o comportamento do ser vivo a cada dia da simulação"""
        pass

    def morrer(self):
        self.esta_vivo = False
        # print(f"{self.__class__.__name__} morreu.")

class Planta(SerVivo):
    """As plantas realizam fotossíntese para ganhar energia."""
    def __init__(self, energia=20):
        super().__init__(energia)

    def ciclo_de_vida(self, ecossistema):
        # A cada ciclo, a planta ganha um pouco de energia (fotossíntese)
        if self.esta_vivo:
            self.energia += 5

class Animal(SerVivo):
    """Classe base para animais, que precisam se alimentar."""
    def __init__(self, nome, energia):
        super().__init__(energia)
        self.nome = nome

    @abstractmethod
    def alimentar(self, ecossistema):
        pass

    def ciclo_de_vida(self, ecossistema):
        if self.esta_vivo:
            self.energia -= 10 # Custo de energia para viver um dia
            self.alimentar(ecossistema)
            if self.energia <= 0:
                self.morrer()

# --- PASSO 2: CLASSES CONCRETAS (HERANÇA MÚLTIPLA E POLIMORFISMO) ---

class Herbivoro(Animal):
    """Animais que se alimentam de Plantas."""
    def __init__(self, nome, energia=50):
        super().__init__(nome, energia)

    def alimentar(self, ecossistema):
        # Polimorfismo: a forma de se alimentar do Herbívoro
        plantas_disponiveis = [ser for ser in ecossistema.seres_vivos if isinstance(ser, Planta) and ser.esta_vivo]
        if plantas_disponiveis:
            planta_comida = random.choice(plantas_disponiveis)
            self.energia += planta_comida.energia
            planta_comida.morrer()
            print(f"O herbívoro {self.nome} comeu uma planta.")

class Carnivoro(Animal):
    """Animais que se alimentam de Herbívoros."""
    def __init__(self, nome, energia=100):
        super().__init__(nome, energia)

    def alimentar(self, ecossistema):
        # Polimorfismo: a forma de se alimentar do Carnívoro
        herbivoros_disponiveis = [ser for ser in ecossistema.seres_vivos if isinstance(ser, Herbivoro) and ser.esta_vivo]
        if herbivoros_disponiveis:
            herbivoro_cacado = random.choice(herbivoros_disponiveis)
            self.energia += herbivoro_cacado.energia
            herbivoro_cacado.morrer()
            print(f"O carnívoro {self.nome} caçou {herbivoro_cacado.nome}.")

# --- PASSO 3: CLASSE ORQUESTRADORA ---

class Ecossistema:
    """Gerencia todos os seres vivos e o fluxo da simulação."""
    def __init__(self):
        self.seres_vivos = []

    def adicionar_ser_vivo(self, ser_vivo):
        self.seres_vivos.append(ser_vivo)

    def simular_dia(self):
        # Percorre uma cópia da lista para poder remover itens da original
        for ser in self.seres_vivos[:]:
            ser.ciclo_de_vida(self)

        # Remove os seres que morreram da simulação
        self.seres_vivos = [ser for ser in self.seres_vivos if ser.esta_vivo]
    
    def exibir_estado(self):
        num_plantas = len([s for s in self.seres_vivos if isinstance(s, Planta)])
        num_herbivoros = len([s for s in self.seres_vivos if isinstance(s, Herbivoro)])
        num_carnivoros = len([s for s in self.seres_vivos if isinstance(s, Carnivoro)])
        print(f"ESTADO: 🌱 {num_plantas} | 🐇 {num_herbivoros} | 🦊 {num_carnivoros}")

# --- PASSO 4: EXECUÇÃO DA SIMULAÇÃO ---

# Configuração inicial
meu_ecossistema = Ecossistema()
for _ in range(15): meu_ecossistema.adicionar_ser_vivo(Planta())
for _ in range(25): meu_ecossistema.adicionar_ser_vivo(Herbivoro("Coelho"))
for _ in range(2): meu_ecossistema.adicionar_ser_vivo(Carnivoro("Raposa"))
for _ in range(3): meu_ecossistema.adicionar_ser_vivo(Carnivoro("Cachorro"))
for _ in range(2): meu_ecossistema.adicionar_ser_vivo(Herbivoro("peixe"))

# Rodando a simulação
print("--- Início da Simulação ---")
meu_ecossistema.exibir_estado()

for dia in range(1, 11):
    print(f"\n--- Dia {dia} ---")
    meu_ecossistema.simular_dia()
    meu_ecossistema.exibir_estado()

print("\n--- Fim da Simulação ---")