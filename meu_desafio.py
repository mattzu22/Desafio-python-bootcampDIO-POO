import textwrap
from abc import ABC, abstractmethod


def menu():
    menu = """\n
    ================ MENU ================
    [d]\tDepositar
    [s]\tSacar
    [e]\tExtrato
    [nc]\tNova conta
    [lc]\tListar contas
    [nu]\tNovo usuário
    [q]\tSair
    => """
    return input(textwrap.dedent(menu))
 
class Conta:
    def __init__(self, cliente, numero):
        self._saldo = 0
        self._numero = numero
        self._agencia = "0001"
        self._cliente = cliente
        self._historico = Historico()
    
    @property
    def saldo(self):
        return self._saldo
    
    @property
    def numero(self):
        return self._numero
    
    @property
    def agencia(self):
        return self._agencia   
    
    @property
    def cliente(self):
        return self._cliente
    
    @property
    def historico(self):
        return self._historico
    
    @classmethod
    def nova_conta(cls, cliente, numero):
        return cls(cliente, numero)

    def sacar(self, valor):
        excedeu_saldo = valor > self._saldo

        if excedeu_saldo:
            print("\n@@@ Operação falhou! Você não tem saldo suficiente. @@@")
            return
        
        if valor > 0:
            self._saldo -= valor
            print(f"\n=== Saque realizado com sucesso! ===")
            return True
        else:
            print("\n@@@ Operação falhou! O valor informado é inválido. @@@")
            return False

    
    def depositar(self, valor):
        if valor > 0:
            self._saldo += valor
            print(f"\n=== Depósito realizado com sucesso! ===")
            return True
        else:
            print("\n@@@ Operação falhou! O valor informado é inválido. @@@")
            return False

class ContaCorrente(Conta):
    def __init__(self,numero, cliente, limite=500, limite_saques=3):
        super().__init__(numero, cliente)
        self._limite_saques = limite_saques
        self._limite = limite

class Historico:
    def __init__(self):
        self._transacoes = []
    
    @property    
    def transacoes(self):
        return self._transacoes     
        
    def adicionar_transacao(self, transacao):
        self._transacoes.append(transacao) 
                 
class Transacao(ABC):
    @abstractmethod
    def registrar(self, conta):
        pass
    
class Deposito(Transacao):
    def __init__(self, valor):
        self._valor = valor
        
    @property
    def valor(self):
        return self._valor

    def registrar(self, conta):
        transacao_sucedida = conta.depositar(self._valor)
        
        if transacao_sucedida:
            conta.historico.adicionar_transacao(
                {
                    "tipo": self.__class__.__name__,
                    "valor": self._valor
                }
            )
    
class Saque(Transacao):
    def __init__(self, valor):
        self._valor = valor
        
    @property
    def valor(self):
        return self._valor
    
    def registrar(self, conta):
        transacao_sucedida = conta.sacar(self._valor)
        
        if transacao_sucedida:
            conta.historico.adicionar_transacao(
                {
                    "tipo": self.__class__.__name__,
                    "valor": self._valor
                } 
            )        
  
class Cliente:
    def __init__(self, endereco):
        self._endereco = endereco
        self._contas = []
        
    @property
    def endereco(self):
        return self._endereco
    
    @property
    def contas(self):
        return self._contas    

    def realizar_transacao(self, conta, transacao):
        transacao.registrar(conta)
    
    def adicionar_conta(self, conta):
        self._contas.append(conta)
        
class PessoaFisica(Cliente):
    def __init__(self, cpf, nome, data_nascimento, endereco):
            super().__init__(endereco)
            self._cpf = cpf
            self._nome = nome
            self._data_nascimento = data_nascimento
     
    @property
    def cpf(self):
            return self._cpf
    @property
    def nome(self):
            return self._nome
     
    @property
    def data_nascimento(self):
            return self._data_nascimento      
            
def depositar(usuarios):
    cpf = input("Informe o CPF do usuário: ")
    usuario = filtrar_usuario(cpf, usuarios)
    
    if not usuario:
        print("\n@@@ Usuário não encontrado, fluxo de depósito encerrado! @@@")
        return
    
    valor = float(input("Informe o valor do depósito: "))
    
    novo_deposito = Deposito(valor)
    
    if not usuario.contas:
        print("\n@@@ Usuário sem conta, fluxo de depósito encerrado! @@@")
        return
    
    conta = usuario.contas[0]
    
    usuario.realizar_transacao(conta, novo_deposito)

def sacar(usuarios):
    cpf = input("informe o cpf:")
    usuario = filtrar_usuario(cpf, usuarios)
    
    if not usuarios:
        print("\n@@@ Usuário não encontrado, fluxo de saque encerrado! @@@")
        return
    
    valor = float(input("Informe o valor do saque: "))
    novo_saque = Saque(valor)
    
    if not usuario.contas:
        print("\n@@@ Usuário sem conta, fluxo de saque encerrado! @@@")
        return
    
    conta = usuario.contas[0]
    
    usuario.realizar_transacao(conta, novo_saque)
    
def exibir_extrato(usuarios):
    cpf = input("Informe o CPF: ")
    usuario = filtrar_usuario(cpf, usuarios)
    
    if not usuario:
        print("\n@@@ Usuário não encontrado! @@@")
        return
    
    if not usuario.contas:
        print("\n@@@ Usuário sem conta! @@@")
        return
    
    conta = usuario.contas[0]
    trasacoes = conta.historico.transacoes
    extrato = ""
    
    print("\n================ EXTRATO ================")
    
    if not trasacoes:
        print("Nao foram realizadas movimentacoes.")
        return
    
    if trasacoes:
        for transacao in trasacoes:
            extrato += f"\n{transacao["tipo"]}: R${transacao["valor"]:.2f}"       
            
    print(extrato)
    print(f"\nSaldo:\t\tR$ {conta.saldo:.2f}")
    print("==========================================")

def criar_usuario(usuarios):
    cpf = input("Informe o CPF (somente número): ")
    usuario = filtrar_usuario(cpf, usuarios)

    if usuario:
        print("\n@@@ Já existe usuário com esse CPF! @@@")
        return

    nome = input("Informe o nome completo: ")
    data_nascimento = input("Informe a data de nascimento (dd-mm-aaaa): ")
    endereco = input("Informe o endereço (logradouro, nro - bairro - cidade/sigla estado): ")

    usuario = PessoaFisica(nome=nome, data_nascimento=data_nascimento, cpf=cpf, endereco=endereco)
    
    usuarios.append(usuario)
    
    print("=== Usuário criado com sucesso! ===")

def filtrar_usuario(cpf, usuarios):
    usuarios_filtrados = [usuario for usuario in usuarios if usuario.cpf == cpf]
    return usuarios_filtrados[0] if usuarios_filtrados else None

def criar_conta(numero_conta, contas, usuarios) : 
    cpf = input("Informe o CPF do usuário: ")
    usuario = filtrar_usuario(cpf, usuarios)

    if usuario:
        nova_conta = ContaCorrente.nova_conta(cliente=usuario, numero=numero_conta)
        
        contas.append(nova_conta)
        usuario.adicionar_conta(nova_conta)
        
        print("\n=== Conta criada com sucesso! ===")
        return

    print("\n@@@ Usuário não encontrado, fluxo de criação de conta encerrado! @@@")

def listar_contas(contas):
    print("\n========= Listagem de contas =========")
    for conta in contas:
        linha = f"""\
            Agência:\t{conta.agencia}
            C/C:\t\t{conta.numero}
            Titular:\t{conta.cliente.nome}
        """
        print(textwrap.dedent(linha))
        print("=" * 38)

def main():
    usuarios = []
    contas = []

    while True:
        opcao = menu()

        if opcao == "d":
            depositar(usuarios)

        elif opcao == "s":
            sacar(usuarios)
            
        elif opcao == "e":
            exibir_extrato(usuarios)

        elif opcao == "nu":
            criar_usuario(usuarios)

        elif opcao == "nc":
            numero_conta = len(contas) + 1
            criar_conta(numero_conta, contas, usuarios)

        elif opcao == "lc":
            listar_contas(contas)

        elif opcao == "q":
            break

        else:
            print("Operação inválida, por favor selecione novamente a operação desejada.")


main()
