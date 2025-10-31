import socket
import threading

HOST = '127.0.0.1'
PORT = 8080

# Armazena mensagens enviadas
mensagens = []
# Armazena clientes conectados com seus IDs
clientes_conectados = {}  # {socket: id_usuario}
proximo_id = 1
lock = threading.Lock()

def handle_client(client_socket, addr):
    """Gerencia comunicação com um cliente"""
    global proximo_id
    
    # Atribui ID ao cliente
    with lock:
        id_usuario = proximo_id
        proximo_id += 1
        clientes_conectados[client_socket] = id_usuario
    
    print(f"Usuário {id_usuario} conectado de {addr}")
    
    # Envia ID ao cliente
    try:
        client_socket.send(f'ID|{id_usuario}'.encode('utf-8'))
    except:
        pass
    
    while True:
        try:
            # Recebe mensagem do cliente
            dados = client_socket.recv(1024).decode('utf-8')
            if not dados:
                break
            
            # Formato: COMANDO|DADOS
            partes = dados.split('|', 1)
            comando = partes[0]
            
            id_usuario_atual = clientes_conectados.get(client_socket, id_usuario)
            
            if comando == 'ENVIAR':
                # Adiciona mensagem à lista
                mensagem = partes[1] if len(partes) > 1 else ''
                mensagens.append(f"Usuário {id_usuario_atual}: {mensagem}")
                print(f"[Usuário {id_usuario_atual}] Mensagem recebida: {mensagem}")
                
                # Primeiro envia resposta OK ao cliente que enviou
                resposta = 'OK|Mensagem recebida'
                client_socket.send(resposta.encode('utf-8'))
                
                # Depois transmite mensagem para todos os outros clientes
                resposta_broadcast = f'MSG|{id_usuario_atual}|{mensagem}'
                for cliente, cliente_id in list(clientes_conectados.items()):
                    try:
                        if cliente != client_socket:
                            cliente.send(resposta_broadcast.encode('utf-8'))
                    except:
                        if cliente in clientes_conectados:
                            del clientes_conectados[cliente]
                
            elif comando == 'LISTAR':
                # Envia todas as mensagens
                print(f"[Usuário {id_usuario_atual}] Listagem de mensagens solicitada")
                resposta = 'OK|' + ';'.join(mensagens) if mensagens else 'OK|Nenhuma mensagem'
                client_socket.send(resposta.encode('utf-8'))
                
            elif comando == 'CONTAR':
                # Retorna quantidade de mensagens
                print(f"[Usuário {id_usuario_atual}] Contagem solicitada: {len(mensagens)} mensagens")
                resposta = f'OK|{len(mensagens)}'
                client_socket.send(resposta.encode('utf-8'))
                
            elif comando == 'SAIR':
                resposta = 'OK|Desconectando'
                client_socket.send(resposta.encode('utf-8'))
                break
                
            else:
                resposta = 'ERRO|Comando inválido'
                client_socket.send(resposta.encode('utf-8'))
            
        except Exception as e:
            print(f"Erro ao processar cliente {addr}: {e}")
            break
    
    # Remove cliente da lista ao desconectar
    if client_socket in clientes_conectados:
        id_removido = clientes_conectados[client_socket]
        del clientes_conectados[client_socket]
        print(f"Usuário {id_removido} desconectado de {addr}")
    client_socket.close()

def main():
    # Cria socket TCP
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind((HOST, PORT))
    server_socket.listen(5)
    
    print(f"Servidor iniciado em {HOST}:{PORT}")
    print("Aguardando conexões...")
    
    while True:
        client_socket, addr = server_socket.accept()
        # Cria thread para cada cliente
        thread = threading.Thread(target=handle_client, args=(client_socket, addr))
        thread.daemon = True
        thread.start()

if __name__ == '__main__':
    main()
