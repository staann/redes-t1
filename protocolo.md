# Descrição do Protocolo de Comunicação

## 1. Tipo de Aplicação
Sistema de mensagens cliente-servidor para envio, armazenamento e consulta de mensagens.

## 2. Protocolo de Transporte
- **Camada de Transporte**: TCP
- **Porta padrão**: 8080
- **Protocolo de aplicação**: Protocolo customizado baseado em texto

## 3. Formato de Mensagens

### Estrutura Geral
Todas as mensagens seguem o padrão: `COMANDO|DADOS`

- Delimitador: `|` (pipe)
- Codificação: UTF-8
- Tamanho máximo: 1024 bytes

### Tipos de Mensagens

#### Mensagens do Cliente para o Servidor

1. **ENVIAR|texto**
   - Propósito: Enviar uma mensagem ao servidor
   - Exemplo: `ENVIAR|Olá, servidor!`
   - Tamanho: Variável (máx 1015 bytes para dados)

2. **LISTAR|**
   - Propósito: Solicitar lista de todas as mensagens
   - Exemplo: `LISTAR|`
   - Tamanho: 6 bytes

3. **CONTAR|**
   - Propósito: Solicitar quantidade de mensagens armazenadas
   - Exemplo: `CONTAR|`
   - Tamanho: 7 bytes

4. **SAIR|**
   - Propósito: Encerrar conexão
   - Exemplo: `SAIR|`
   - Tamanho: 5 bytes

#### Mensagens do Servidor para o Cliente

Todas as respostas seguem o formato: `STATUS|RESULTADO`

1. **OK|Mensagem recebida**
   - Resposta para ENVIAR
   - Tamanho: 22 bytes

2. **OK|msg1;msg2;msg3**
   - Resposta para LISTAR
   - Mensagens separadas por `;`
   - Tamanho: Variável

3. **OK|número**
   - Resposta para CONTAR
   - Exemplo: `OK|5`
   - Tamanho: Variável (mín 4 bytes)

4. **ERRO|descrição**
   - Resposta para comandos inválidos ou erros
   - Tamanho: Variável

## 4. Sequência de Transmissão

### Fluxo Típico

1. **Estabelecimento de Conexão**
   - Cliente inicia conexão TCP com servidor (3-way handshake)
   - Servidor aceita conexão e cria thread dedicada

2. **Envio de Mensagem**
   ```
   Cliente → Servidor: ENVIAR|texto da mensagem
   Servidor → Cliente: OK|Mensagem recebida
   ```

3. **Consulta de Mensagens**
   ```
   Cliente → Servidor: LISTAR|
   Servidor → Cliente: OK|msg1;msg2;msg3
   ```

4. **Consulta de Quantidade**
   ```
   Cliente → Servidor: CONTAR|
   Servidor → Cliente: OK|3
   ```

5. **Encerramento**
   ```
   Cliente → Servidor: SAIR|
   Servidor → Cliente: OK|Desconectando
   [Conexão TCP encerrada]
   ```

## 5. Tratamento de Múltiplos Clientes
- Servidor usa threads para suportar conexões simultâneas
- Cada cliente possui uma thread dedicada
- Mensagens são armazenadas globalmente (compartilhadas entre clientes)

## 6. Tratamento de Erros
- Comandos inválidos retornam: `ERRO|Comando inválido`
- Falhas de conexão são tratadas via exceções
- Timeout não implementado (pode ser adicionado)

