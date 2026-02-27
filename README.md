# eth_transfer
a Python CLI app for testing ETHER transfering beetwin 2 diferent wallets via Ganache Network 


Este é um projeto acadêmico desenvolvido em Python para demonstrar, de forma prática, como realizar transferências de Ether (ETH) em uma blockchain Ethereum local utilizando o **Ganache**. A aplicação possui interface de linha de comando (CLI) e permite:

- Conectar-se a uma instância do Ganache.
- Autenticar-se com uma seed phrase de 12 palavras (visível, para fins didáticos).
- Derivar a primeira conta (endereço e chave privada) a partir da seed.
- Listar todas as contas disponíveis no Ganache com seus respectivos saldos.
- Escolher um destinatário (pelo índice da lista ou colando um endereço).
- Informar o valor em ETH a ser transferido.
- Calcular automaticamente o custo de gas e exibir o resumo da transação.
- Assinar e enviar a transação para a rede local.
- Aguardar a confirmação e exibir o hash da transação e o bloco.

> **Nota**: Este projeto é exclusivamente para fins educacionais. Em produção, **nunca** trate seed phrases ou chaves privadas de forma visível ou em texto puro

## 🧪 Tecnologias Utilizadas

- **Python 3.8+**
- [Web3.py](https://web3py.readthedocs.io/) – interação com a blockchain Ethereum.
- [eth-account](https://eth-account.readthedocs.io/) – derivação de contas a partir de seed phrases.
- [mnemonic](https://pypi.org/project/mnemonic/) – validação de seed phrases BIP39.
- [colorama](https://pypi.org/project/colorama/) – saída colorida no terminal (Windows).
- **Ganache** – blockchain Ethereum local para testes.

---

## ⚙️ Pré‑requisitos

- **Windows 11** (ou qualquer sistema operacional com suporte a Python).
- **Python 3.8 ou superior** instalado.
- **Ganache** (versão desktop ou CLI) – [Download oficial](https://trufflesuite.com/ganache/).
- **Git** (opcional, para clonar o repositório).
