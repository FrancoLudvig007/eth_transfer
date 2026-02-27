import sys
from decimal import Decimal
from web3 import Web3
from eth_account import Account
from mnemonic import Mnemonic
from colorama import Fore, Style, init

# Inicializa colorama
init(autoreset=True)

# Habilita recursos HD wallet
Account.enable_unaudited_hdwallet_features()

# ======================================================
# CONFIGURAÇÕES DA REDE (Ganache)
# ======================================================
GANACHE_URL = "http://127.0.0.1:7545"

# ======================================================
# FUNÇÕES AUXILIARES
# ======================================================
def conectar_ganache():
    w3 = Web3(Web3.HTTPProvider(GANACHE_URL))
    if w3.is_connected():
        print(Fore.GREEN + "✅ Conectado ao Ganache com sucesso!")
        print(f"   - Chain ID: {w3.eth.chain_id}")
        print(f"   - Bloco atual: {w3.eth.block_number}")
        return w3
    else:
        print(Fore.RED + "❌ Erro: Não foi possível conectar ao Ganache.")
        print("   Verifique se o Ganache está rodando em", GANACHE_URL)
        sys.exit(1)

def derivar_conta_da_seed(seed_phrase):
    mnemo = Mnemonic("english")
    seed_phrase = seed_phrase.strip().lower()
    if not mnemo.check(seed_phrase):
        print(Fore.RED + "❌ A seed phrase fornecida não é válida (deve ter 12 palavras em inglês).")
        sys.exit(1)
    
    account = Account.from_mnemonic(seed_phrase, account_path="m/44'/60'/0'/0/0")
    print(Fore.CYAN + f"\n📌 Conta derivada da seed (índice 0):")
    print(f"   Endereço: {account.address}")
    return account

def listar_contas_ganache(w3):
    return w3.eth.accounts

def obter_saldo(w3, endereco):
    wei = w3.eth.get_balance(endereco)
    eth = w3.from_wei(wei, 'ether')
    return eth  # retorna Decimal

def exibir_contas_com_saldo(w3, contas):
    print(Fore.YELLOW + "\n📋 Contas disponíveis no Ganache:")
    for i, conta in enumerate(contas):
        saldo = obter_saldo(w3, conta)
        print(f"   [{i}] {conta}  (Saldo: {saldo:.4f} ETH)")

def escolher_destinatario(w3, contas):
    exibir_contas_com_saldo(w3, contas)
    opcao = input("\nDigite o número da conta de destino ou cole um endereço personalizado: ").strip()
    
    if opcao.isdigit():
        idx = int(opcao)
        if 0 <= idx < len(contas):
            return contas[idx]
        else:
            print(Fore.RED + "❌ Índice inválido. Usando o primeiro da lista.")
            return contas[0]
    
    if Web3.is_address(opcao):
        return Web3.to_checksum_address(opcao)
    else:
        print(Fore.RED + "❌ Endereço inválido. Usando o primeiro da lista.")
        return contas[0]

def obter_valor_transacao(w3, remetente):
    saldo = obter_saldo(w3, remetente)  # Decimal
    print(Fore.CYAN + f"\n💰 Seu saldo atual: {saldo:.6f} ETH")
    
    while True:
        try:
            valor_eth = float(input("Valor a enviar (em ETH): "))
            if valor_eth <= 0:
                print("O valor deve ser positivo.")
                continue
            
            # Converte valor_eth para Decimal para operações seguras
            valor_eth_dec = Decimal(str(valor_eth))
            
            # Estima o gas
            try:
                estimativa = w3.eth.estimate_gas({
                    'from': remetente,
                    'to': remetente,
                    'value': w3.to_wei(valor_eth_dec, 'ether')
                })
                gas_estimate = estimativa
            except:
                gas_estimate = 21000
                print(Fore.YELLOW + "   ⚠ Não foi possível estimar o gas automaticamente. Usando 21000 (padrão para transferência).")
            
            gas_price = w3.eth.gas_price  # em wei (int)
            
            # Calcula custo do gas em ETH (Decimal)
            custo_gas_wei = gas_estimate * gas_price
            custo_gas_eth = w3.from_wei(custo_gas_wei, 'ether')  # Decimal
            
            total_eth = valor_eth_dec + custo_gas_eth  # Decimal + Decimal
            
            print(f"   ⛽ Gas estimado: {gas_estimate} units")
            print(f"   ⛽ Preço do gas: {w3.from_wei(gas_price, 'gwei'):.2f} Gwei")
            print(f"   ⛽ Custo do gas: {custo_gas_eth:.6f} ETH")
            print(Fore.YELLOW + f"   💸 Total a debitar: {total_eth:.6f} ETH")
            
            if total_eth > saldo:
                print(Fore.RED + f"❌ Saldo insuficiente! Você precisa de {total_eth:.6f} ETH e tem apenas {saldo:.6f} ETH.")
                continue
            
            # Retorna valor_eth como float para consistência com o resto do código, mas pode ser Decimal
            return float(valor_eth_dec), gas_estimate, gas_price
        except ValueError:
            print("Por favor, digite um número válido.")

def enviar_transacao(w3, remetente, chave_privada, destinatario, valor_eth, gas, gas_price):
    valor_wei = w3.to_wei(valor_eth, 'ether')
    nonce = w3.eth.get_transaction_count(remetente)
    chain_id = w3.eth.chain_id
    
    transacao = {
        'nonce': nonce,
        'to': destinatario,
        'value': valor_wei,
        'gas': gas,
        'gasPrice': gas_price,
        'chainId': chain_id
    }
    
    signed_txn = w3.eth.account.sign_transaction(transacao, chave_privada)
    tx_hash = w3.eth.send_raw_transaction(signed_txn.raw_transaction)
    
    print(Fore.GREEN + f"\n✅ Transação enviada! Hash: {tx_hash.hex()}")
    print("   Aguardando confirmação...")
    recibo = w3.eth.wait_for_transaction_receipt(tx_hash)
    print(f"   Bloco: {recibo['blockNumber']} | Gas usado: {recibo['gasUsed']}")
    return tx_hash

# ======================================================
# FUNÇÃO PRINCIPAL
# ======================================================
def main():
    print(Fore.MAGENTA + "="*50)
    print("   TRANSFERÊNCIA ETH VIA GANACHE")
    print("="*50)
    
    w3 = conectar_ganache()
    
    print(Fore.YELLOW + "\n🔐 Autenticação")
    seed = input("Digite sua seed phrase de 12 palavras: ").strip()
    
    remetente_obj = derivar_conta_da_seed(seed)
    remetente = remetente_obj.address
    chave_privada = remetente_obj.key.hex()
    
    saldo_remetente = obter_saldo(w3, remetente)
    if saldo_remetente == 0:
        print(Fore.RED + "⚠  Aviso: A conta derivada não possui saldo!")
        print("   Certifique-se de que a seed phrase corresponde à usada no Ganache.")
        continuar = input("Deseja continuar mesmo assim? (s/N): ").strip().lower()
        if continuar != 's':
            print("Operação cancelada.")
            sys.exit(0)
    
    contas_ganache = listar_contas_ganache(w3)
    destinatario = escolher_destinatario(w3, contas_ganache)
    print(Fore.CYAN + f"📬 Destinatário escolhido: {destinatario}")
    
    valor_eth, gas, gas_price = obter_valor_transacao(w3, remetente)
    
    print(Fore.YELLOW + "\n📝 Resumo da transação:")
    print(f"   De:      {remetente}")
    print(f"   Para:    {destinatario}")
    print(f"   Valor:   {valor_eth} ETH")
    print(f"   Gas:     {gas} units")
    print(f"   Preço:   {w3.from_wei(gas_price, 'gwei'):.2f} Gwei")
    
    confirm = input("\nConfirmar envio? (s/N): ").strip().lower()
    if confirm == 's':
        enviar_transacao(w3, remetente, chave_privada, destinatario, valor_eth, gas, gas_price)
        print(Fore.GREEN + "\n🎉 Operação concluída!")
    else:
        print(Fore.RED + "❌ Operação cancelada.")

if __name__ == "__main__":
    main()