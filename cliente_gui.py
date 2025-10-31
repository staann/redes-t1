import socket
import tkinter as tk
from tkinter import scrolledtext, messagebox
import threading
import queue

HOST = '127.0.0.1'
PORT = 8080

class ClienteGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Cliente de Mensagens")
        self.root.geometry("600x500")
        self.socket_conectado = None
        self.recebendo_mensagens = False
        self.respostas_queue = queue.Queue()
        self.id_usuario = None
        
        # Frame principal
        frame = tk.Frame(root, padx=10, pady=10)
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Área de mensagens
        tk.Label(frame, text="Mensagens:", font=("Arial", 10, "bold")).pack(anchor=tk.W)
        self.area_mensagens = scrolledtext.ScrolledText(frame, height=15, width=70)
        self.area_mensagens.pack(fill=tk.BOTH, expand=True, pady=(5, 10))
        self.area_mensagens.config(state=tk.DISABLED)
        
        # Frame de entrada
        frame_entrada = tk.Frame(frame)
        frame_entrada.pack(fill=tk.X, pady=5)
        
        tk.Label(frame_entrada, text="Digite sua mensagem:").pack(anchor=tk.W)
        self.entry_mensagem = tk.Entry(frame_entrada, width=50)
        self.entry_mensagem.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        self.entry_mensagem.bind('<Return>', lambda e: self.enviar_mensagem())
        
        # Botões
        frame_botoes = tk.Frame(frame)
        frame_botoes.pack(fill=tk.X, pady=5)
        
        btn_conectar = tk.Button(frame_botoes, text="Conectar", command=self.conectar, width=10)
        btn_conectar.pack(side=tk.LEFT, padx=2)
        
        btn_enviar = tk.Button(frame_botoes, text="Enviar", command=self.enviar_mensagem, width=10)
        btn_enviar.pack(side=tk.LEFT, padx=2)
        
        btn_listar = tk.Button(frame_botoes, text="Listar", command=self.listar_mensagens, width=10)
        btn_listar.pack(side=tk.LEFT, padx=2)
        
        btn_contar = tk.Button(frame_botoes, text="Contar", command=self.contar_mensagens, width=10)
        btn_contar.pack(side=tk.LEFT, padx=2)
        
        btn_sair = tk.Button(frame_botoes, text="Desconectar", command=self.desconectar, width=10, bg="#ffcccc")
        btn_sair.pack(side=tk.LEFT, padx=2)
        
        # Conecta automaticamente após um pequeno delay
        self.root.after(100, self.conectar)
        
    def adicionar_texto(self, texto):
        """Adiciona texto à área de mensagens"""
        self.area_mensagens.config(state=tk.NORMAL)
        self.area_mensagens.insert(tk.END, texto + "\n")
        self.area_mensagens.config(state=tk.DISABLED)
        self.area_mensagens.see(tk.END)
        
    def conectar(self):
        """Conecta ao servidor"""
        try:
            if self.socket_conectado:
                self.desconectar()
                
            self.socket_conectado = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket_conectado.connect((HOST, PORT))
            self.recebendo_mensagens = True
            
            # Thread para receber mensagens do servidor
            thread = threading.Thread(target=self.receber_mensagens, daemon=True)
            thread.start()
            
            self.adicionar_texto("Conectando ao servidor...")
                
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao conectar: {e}")
            self.adicionar_texto(f"✗ Erro ao conectar: {e}")
    
    def receber_mensagens(self):
        """Recebe mensagens do servidor continuamente"""
        while self.recebendo_mensagens and self.socket_conectado:
            try:
                dados = self.socket_conectado.recv(1024).decode('utf-8')
                if not dados:
                    break
                
                partes = dados.split('|', 2)
                comando = partes[0]
                
                if comando == 'ID':
                    # ID recebido ao conectar
                    self.id_usuario = int(partes[1]) if len(partes) > 1 else None
                    if self.id_usuario:
                        self.root.after(0, lambda: self.root.title(f"Cliente de Mensagens - Usuário {self.id_usuario}"))
                        self.root.after(0, lambda: self.adicionar_texto(f"✓ Conectado ao servidor como Usuário {self.id_usuario}"))
                        
                elif comando == 'MSG':
                    # Mensagem broadcast: MSG|id_usuario|mensagem
                    id_remetente = partes[1] if len(partes) > 1 else '?'
                    mensagem = partes[2] if len(partes) > 2 else ''
                    
                    # Verifica se é própria mensagem
                    if self.id_usuario and str(id_remetente) == str(self.id_usuario):
                        texto = f"Você: {mensagem}"
                    else:
                        texto = f"Usuário {id_remetente}: {mensagem}"
                    
                    self.root.after(0, lambda t=texto: self.adicionar_texto(f"📨 {t}"))
                    
                elif comando in ['OK', 'ERRO']:
                    # Resposta de comando (OK, ERRO, etc)
                    self.respostas_queue.put(dados)
                else:
                    # Qualquer outra resposta desconhecida também vai para a fila
                    self.respostas_queue.put(dados)
                    
            except Exception as e:
                if self.recebendo_mensagens:
                    print(f"Erro ao receber: {e}")
                break
    
    def enviar_comando(self, comando, timeout=10):
        """Envia comando ao servidor e retorna resposta"""
        if not self.socket_conectado:
            return 'ERRO|Não conectado ao servidor'
        
        try:
            self.socket_conectado.send(comando.encode('utf-8'))
            
            # Aguarda resposta na fila
            try:
                resposta = self.respostas_queue.get(timeout=timeout)
                return resposta
            except queue.Empty:
                return 'ERRO|Timeout aguardando resposta'
                
        except Exception as e:
            return f'ERRO|{str(e)}'
    
    def enviar_mensagem(self):
        """Envia mensagem ao servidor"""
        if not self.socket_conectado:
            messagebox.showwarning("Aviso", "Conecte-se ao servidor primeiro!")
            return
        
        mensagem = self.entry_mensagem.get().strip()
        if not mensagem:
            messagebox.showwarning("Aviso", "Digite uma mensagem!")
            return
        
        self.adicionar_texto(f"> Enviando: {mensagem}")
        resposta = self.enviar_comando(f'ENVIAR|{mensagem}')
        resultado = resposta.split('|')
        
        if resultado[0] == 'OK':
            self.adicionar_texto(f"✓ {resultado[1]}")
            self.entry_mensagem.delete(0, tk.END)
        else:
            self.adicionar_texto(f"✗ Erro: {resultado[1]}")
            messagebox.showerror("Erro", resultado[1])
    
    def listar_mensagens(self):
        """Lista todas as mensagens do servidor"""
        if not self.socket_conectado:
            messagebox.showwarning("Aviso", "Conecte-se ao servidor primeiro!")
            return
        
        self.adicionar_texto("> Solicitando lista de mensagens...")
        resposta = self.enviar_comando('LISTAR|')
        resultado = resposta.split('|')
        
        if resultado[0] == 'OK':
            if resultado[1] == 'Nenhuma mensagem':
                self.adicionar_texto("Nenhuma mensagem armazenada")
            else:
                mensagens = resultado[1].split(';')
                self.adicionar_texto("--- Mensagens no servidor ---")
                for i, msg in enumerate(mensagens, 1):
                    self.adicionar_texto(f"{i}. {msg}")
                self.adicionar_texto("---")
        else:
            self.adicionar_texto(f"✗ Erro: {resultado[1]}")
            messagebox.showerror("Erro", resultado[1])
    
    def contar_mensagens(self):
        """Mostra quantidade de mensagens"""
        if not self.socket_conectado:
            messagebox.showwarning("Aviso", "Conecte-se ao servidor primeiro!")
            return
        
        self.adicionar_texto("> Solicitando contagem...")
        resposta = self.enviar_comando('CONTAR|')
        resultado = resposta.split('|')
        
        if resultado[0] == 'OK':
            self.adicionar_texto(f"Total de mensagens: {resultado[1]}")
        else:
            self.adicionar_texto(f"✗ Erro: {resultado[1]}")
            messagebox.showerror("Erro", resultado[1])
    
    def desconectar(self):
        """Encerra conexão"""
        if self.socket_conectado:
            try:
                self.recebendo_mensagens = False
                if self.socket_conectado:
                    try:
                        self.enviar_comando('SAIR|')
                    except:
                        pass
                    self.socket_conectado.close()
                self.socket_conectado = None
                self.id_usuario = None
                self.root.title("Cliente de Mensagens")
                self.adicionar_texto("Desconectado do servidor")
            except:
                pass
    
    def sair(self):
        """Encerra aplicação"""
        self.desconectar()
        self.root.quit()

def main():
    root = tk.Tk()
    app = ClienteGUI(root)
    root.protocol("WM_DELETE_WINDOW", app.sair)
    root.mainloop()

if __name__ == '__main__':
    main()
