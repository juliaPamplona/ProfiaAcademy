import random
from abc import ABC, abstractmethod

# --- PASSO 0: CONFIGURAÇÃO DA SIMULAÇÃO ---
CONFIG = {
    "DIAS_SIMULACAO": 20,
    "POPULACAO_INICIAL": {
        "Planta": 30,
        "Coelho": 15,  # Herbívoro
        "Capivara": 10, # Herbívoro
        "Raposa": 5,   # Carnívoro
        "Urso": 3      # Onívoro
    },
    "ENERGIA": {
        "CUSTO_POR_DIA_ANIMAL": 8,
        "GANHO_FOTOSSINTESE": 6,
        "CUSTO_REPRODUCAO_ANIMAL": 30,
        "ENERGIA_INICIAL_FILHOTE": 40
    },
    "REPRODUCAO": {
        "CHANCE_PLANTA": 0.25,
        "CHANCE_ANIMAL": 0.3,
        "ENERGIA_MINIMA_ANIMAL": 60
    },
    "CACA": {
        "CHANCE_SUCESSO": 0.7
    },
    "EXPECTATIVA_VIDA": {
        "Planta": 10,
        "Herbivoro": 25,
        "Carnivoro": 35,
        "Onivoro": 40
    }
}


# --- PASSO 1: CLASSES BASE E ABSTRATAS ---
# obs.: o random.random() retorna um valor float entre 0.0 e 1.0
class SerVivo(ABC):
    """Classe base evoluída com idade e expectativa de vida."""
    def __init__(self, energia, expectativa_vida):
        self.energia = energia
        self.esta_vivo = True
        self.idade = 0
        self.expectativa_vida = expectativa_vida

    @abstractmethod
    def ciclo_de_vida(self, ecossistema):
        """Define o comportamento do ser vivo a cada ciclo (dia)."""
        if self.esta_vivo:
            self.idade += 1
            if self.idade > self.expectativa_vida:
                self.morrer("velhice")
    
    def morrer(self, causa="desconhecida"):
        if self.esta_vivo:
            self.esta_vivo = False
            # O nome da instância pode não existir, então verificamos
            nome = getattr(self, 'nome') # esse metodo verifica se o nome existe em self
            print(f"{nome} morreu de {causa}.")

class Planta(SerVivo):
    """Plantas agora podem se reproduzir."""
    def __init__(self, energia=20):
        super().__init__(energia, CONFIG["EXPECTATIVA_VIDA"]["Planta"])

    def ciclo_de_vida(self, ecossistema):
        super().ciclo_de_vida(ecossistema)
        if self.esta_vivo:
            self.energia += CONFIG["ENERGIA"]["GANHO_FOTOSSINTESE"] 
            # Tenta se reproduzir (espalhar sementes)
            if random.random() < CONFIG["REPRODUCAO"]["CHANCE_PLANTA"]:
                ecossistema.adicionar_ser_nascido(Planta())

class Animal(SerVivo):
    """Classe base para animais com capacidade de reprodução."""
    def __init__(self, nome, energia, expectativa_vida):
        super().__init__(energia, expectativa_vida)
        self.nome = nome

    @abstractmethod
    def alimentar(self, ecossistema):
        pass

    def reproduzir(self):
        """Tenta reproduzir se tiver energia suficiente."""
        if self.energia > CONFIG["REPRODUCAO"]["ENERGIA_MINIMA_ANIMAL"] and random.random() < CONFIG["REPRODUCAO"]["CHANCE_ANIMAL"]:
            self.energia -= CONFIG["ENERGIA"]["CUSTO_REPRODUCAO_ANIMAL"]
            print(f"🐾 Nasceu um filhote de {self.__class__.__name__} de {self.nome}!")
            # Retorna uma nova instância da sua própria classe
            return self.__class__(f"{self.nome} Jr.", energia=CONFIG["ENERGIA"]["ENERGIA_INICIAL_FILHOTE"])
        return None

    def ciclo_de_vida(self, ecossistema):
        super().ciclo_de_vida(ecossistema)
        if self.esta_vivo:
            self.energia -= CONFIG["ENERGIA"]["CUSTO_POR_DIA_ANIMAL"]
            self.alimentar(ecossistema)
            
            filhote = self.reproduzir()
            if filhote:
                ecossistema.adicionar_ser_nascido(filhote)

            if self.energia <= 0:
                self.morrer("fome")


# --- PASSO 2: CLASSES CONCRETAS (COM ONÍVORO) ---

class Herbivoro(Animal):
    """Animais que se alimentam de Plantas."""
    def __init__(self, nome, energia=50):
        super().__init__(nome, energia, CONFIG["EXPECTATIVA_VIDA"]["Herbivoro"])

    def alimentar(self, ecossistema):
        plantas_disponiveis = [ser for ser in ecossistema.seres_vivos if isinstance(ser, Planta) and ser.esta_vivo]
        if plantas_disponiveis:
            planta_comida = random.choice(plantas_disponiveis)
            ganho_energia = planta_comida.energia
            self.energia += ganho_energia
            planta_comida.morrer("comida por um herbívoro")
            print(f"O herbívoro {self.nome} comeu uma planta e ganhou {ganho_energia} de energia.")
        else:
            print(f"O herbívoro {self.nome} não encontrou plantas para comer.")

class Carnivoro(Animal):
    """Animais que se alimentam de Herbívoros, com chance de falha na caça."""
    def __init__(self, nome, energia=100):
        super().__init__(nome, energia, CONFIG["EXPECTATIVA_VIDA"]["Carnivoro"])

    def alimentar(self, ecossistema):
        herbivoros_disponiveis = [ser for ser in ecossistema.seres_vivos if isinstance(ser, Herbivoro) and ser.esta_vivo]
        if herbivoros_disponiveis:
            if random.random() < CONFIG["CACA"]["CHANCE_SUCESSO"]:
                herbivoro_cacado = random.choice(herbivoros_disponiveis)
                ganho_energia = herbivoro_cacado.energia
                self.energia += ganho_energia
                herbivoro_cacado.morrer(f"caçado por {self.nome}")
                print(f"🎯 O carnívoro {self.nome} caçou {herbivoro_cacado.nome} e ganhou {ganho_energia} de energia.")
            else:
                print(f"❌ O carnívoro {self.nome} tentou caçar, mas falhou.")
        else:
            print(f"O carnívoro {self.nome} não encontrou herbívoros para caçar.")

class Onivoro(Animal):
    def __init__(self, nome, energia=120):
        super().__init__(nome, energia, CONFIG["EXPECTATIVA_VIDA"]["Onivoro"])

    def alimentar(self, ecossistema):
        # Onívoros são flexíveis: tentam caçar primeiro, se não conseguirem ou não houver presas, comem plantas.
        herbivoros_disponiveis = [ser for ser in ecossistema.seres_vivos if isinstance(ser, Herbivoro) and ser.esta_vivo]
        plantas_disponiveis = [ser for ser in ecossistema.seres_vivos if isinstance(ser, Planta) and ser.esta_vivo]

        # 50% de chance de tentar caçar primeiro se houver presas
        if herbivoros_disponiveis and random.random() < 0.5:
            if random.random() < CONFIG["CACA"]["CHANCE_SUCESSO"]:
                presa = random.choice(herbivoros_disponiveis)
                self.energia += presa.energia
                presa.morrer(f"caçado por {self.nome}")
                print(f"🐻 O onívoro {self.nome} caçou {presa.nome}.")
            # Se a caça falhar, não tenta comer planta no mesmo dia
        elif plantas_disponiveis:
            planta = random.choice(plantas_disponiveis)
            self.energia += planta.energia
            planta.morrer(f"comida por {self.nome}")
            print(f"🐻 O onívoro {self.nome} comeu uma planta.")


# --- PASSO 3: CLASSE ORQUESTRADORA (MELHORADA) ---

class Ecossistema:
    """Gerencia a simulação com um controle mais robusto de ciclos."""
    def __init__(self):
        self.seres_vivos = []
        self.seres_nascidos_no_ciclo = []

    def adicionar_ser_vivo(self, ser_vivo):
        self.seres_vivos.append(ser_vivo)
    
    def adicionar_ser_nascido(self, ser_vivo):
        self.seres_nascidos_no_ciclo.append(ser_vivo)

    def simular_dia(self):
        # Adiciona os nascidos no ciclo anterior à lista principal
        self.seres_vivos.extend(self.seres_nascidos_no_ciclo)
        self.seres_nascidos_no_ciclo = []

        # Percorre uma cópia da lista para que mortes e nascimentos não afetem o loop atual
        for ser in self.seres_vivos[:]:
            if ser.esta_vivo:
                ser.ciclo_de_vida(self)

        # Remove os seres que morreram da simulação
        self.seres_vivos = [ser for ser in self.seres_vivos if ser.esta_vivo]

        # Checa por condições de colapso
        if not any(isinstance(s, Planta) for s in self.seres_vivos):
            print("\nCOLAPSO DO ECOSSISTEMA: Todas as plantas morreram!")
            return False
        if not any(isinstance(s, Herbivoro) for s in self.seres_vivos):
            print("\nALERTA: Todos os herbívoros foram extintos!")
        
        return True # Continua a simulação

    def exibir_estado(self):
        num_plantas = len([s for s in self.seres_vivos if isinstance(s, Planta)])
        num_herbivoros = len([s for s in self.seres_vivos if isinstance(s, Herbivoro)])
        num_carnivoros = len([s for s in self.seres_vivos if isinstance(s, Carnivoro)])
        num_onivoros = len([s for s in self.seres_vivos if isinstance(s, Onivoro)])
        print(f"ESTADO: 🌱 {num_plantas} | 🐇 {num_herbivoros} | 🦊 {num_carnivoros} | 🐻 {num_onivoros}")


# --- PASSO 4: EXECUÇÃO DA SIMULAÇÃO (CONFIGURÁVEL) ---

# Configuração inicial a partir do dicionário CONFIG
meu_ecossistema = Ecossistema()
for _ in range(CONFIG["POPULACAO_INICIAL"]["Planta"]): meu_ecossistema.adicionar_ser_vivo(Planta())
for _ in range(CONFIG["POPULACAO_INICIAL"]["Coelho"]): meu_ecossistema.adicionar_ser_vivo(Herbivoro("Coelho"))
for _ in range(CONFIG["POPULACAO_INICIAL"]["Capivara"]): meu_ecossistema.adicionar_ser_vivo(Herbivoro("Capivara"))
for _ in range(CONFIG["POPULACAO_INICIAL"]["Raposa"]): meu_ecossistema.adicionar_ser_vivo(Carnivoro("Raposa"))
for _ in range(CONFIG["POPULACAO_INICIAL"]["Urso"]): meu_ecossistema.adicionar_ser_vivo(Onivoro("Urso"))

# Rodando a simulação
print("--- Início da Simulação ---")
meu_ecossistema.exibir_estado()

simulacao_ativa = True
for dia in range(1, CONFIG["DIAS_SIMULACAO"] + 1):
    if not simulacao_ativa:
        break
    print(f"\n--- Dia {dia} ---")
    simulacao_ativa = meu_ecossistema.simular_dia()
    meu_ecossistema.exibir_estado()

print("\n--- Fim da Simulação ---")