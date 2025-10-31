import socket
import sys

HOST = '127.0.0.1'
PORT = 8080

def enviar_comando(comando):
    """Envia comando ao servidor e retorna resposta"""
    try:
        # Cria socket TCP
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client_socket.connect((HOST, PORT))
        
        # Envia comando
        client_socket.send(comando.encode('utf-8'))
        
        # Recebe resposta
        resposta = client_socket.recv(1024).decode('utf-8')
        
        client_socket.close()
        return resposta
        
    except Exception as e:
        return f'ERRO|{str(e)}'

def main():
    print("Cliente de Mensagens")
    print("Comandos: enviar <texto>, listar, contar, sair")
    print("-" * 40)
    
    while True:
        entrada = input("\n> ").strip()
        
        if not entrada:
            continue
        
        partes = entrada.split(' ', 1)
        cmd = partes[0].lower()
        
        if cmd == 'sair':
            resposta = enviar_comando('SAIR|')
            print(resposta.split('|')[1])
            break
            
        elif cmd == 'enviar':
            if len(partes) < 2:
                print("Uso: enviar <texto>")
                continue
            mensagem = partes[1]
            comando = f'ENVIAR|{mensagem}'
            resposta = enviar_comando(comando)
            resultado = resposta.split('|')
            if resultado[0] == 'OK':
                print(resultado[1])
            else:
                print(f"Erro: {resultado[1]}")
                
        elif cmd == 'listar':
            resposta = enviar_comando('LISTAR|')
            resultado = resposta.split('|')
            if resultado[0] == 'OK':
                mensagens = resultado[1].split(';') if resultado[1] != 'Nenhuma mensagem' else []
                if mensagens:
                    for i, msg in enumerate(mensagens, 1):
                        print(f"{i}. {msg}")
                else:
                    print("Nenhuma mensagem")
            else:
                print(f"Erro: {resultado[1]}")
                
        elif cmd == 'contar':
            resposta = enviar_comando('CONTAR|')
            resultado = resposta.split('|')
            if resultado[0] == 'OK':
                print(f"Total de mensagens: {resultado[1]}")
            else:
                print(f"Erro: {resultado[1]}")
        else:
            print("Comando inválido. Use: enviar, listar, contar ou sair")

if __name__ == '__main__':
    main()

