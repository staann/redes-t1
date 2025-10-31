# Sistema de Mensagens Cliente-Servidor

Aplicação cliente-servidor simples para troca de mensagens usando sockets TCP.

## Protocolo de Comunicação

### Formato de Mensagem
Todas as mensagens seguem o formato: `COMANDO|DADOS`

- **COMANDO**: Tipo de operação (ENVIAR, LISTAR, CONTAR, SAIR)
- **DADOS**: Informações adicionais (opcional, dependendo do comando)

### Sequência de Transmissão

1. Cliente estabelece conexão TCP com servidor
2. Cliente envia comando no formato `COMANDO|DADOS`
3. Servidor processa e envia resposta no formato `STATUS|RESULTADO`
4. Conexão é mantida para múltiplos comandos (exceto SAIR)

### Comandos Disponíveis

- **ENVIAR|texto**: Envia uma mensagem ao servidor
  - Resposta: `OK|Mensagem recebida`

- **LISTAR|**: Lista todas as mensagens armazenadas
  - Resposta: `OK|msg1;msg2;msg3` ou `OK|Nenhuma mensagem`

- **CONTAR|**: Retorna quantidade de mensagens
  - Resposta: `OK|número`

- **SAIR|**: Encerra conexão
  - Resposta: `OK|Desconectando`

### Tipo de Transporte
- Protocolo: **TCP**
- Porta padrão: **8080**
- Tamanho máximo de mensagem: **1024 bytes**

## Como Executar

1. Inicie o servidor:
```bash
python servidor.py
```

2. Em outro terminal, inicie o cliente:
```bash
python cliente.py
```

3. Use os comandos no cliente:
- `enviar <texto>` - Envia uma mensagem
- `listar` - Lista todas as mensagens
- `contar` - Mostra quantidade de mensagens
- `sair` - Encerra o cliente

## Arquitetura

- **Servidor**: Suporta múltiplos clientes simultâneos usando threads
- **Cliente**: Interface de linha de comando para interação com servidor
- **Armazenamento**: Mensagens armazenadas em memória (lista Python)

