import tkinter as tk
from tkinter import messagebox
import sqlite3
import datetime

# Criar banco de dados
conn = sqlite3.connect("missoes.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS missoes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    concluida INTEGER DEFAULT 0
)
""")
conn.commit()

cursor.execute("""
CREATE TABLE IF NOT EXISTS controle (
    id INTEGER PRIMARY KEY,
    ultima_data TEXT
)
""")
conn.commit()

# Inserir missões padrão (se não existir nenhuma)
cursor.execute("SELECT COUNT(*) FROM missoes")
if cursor.fetchone()[0] == 0:
    missoes_padrao = [
        ("Missão Diária 1",),
        ("Missão Diária 2",),
        ("Caçar Monstros",),
        ("Coletar Recursos",),
        ("Arena PvP",)
    ]
    cursor.executemany("INSERT INTO missoes (nome) VALUES (?)", missoes_padrao)
    conn.commit()

# Função para atualizar lista
def atualizar_lista():
    lista.delete(0, tk.END)
    cursor.execute("SELECT id, nome, concluida FROM missoes")
    for missao in cursor.fetchall():
        status = "✔" if missao[2] == 1 else "❌"
        lista.insert(tk.END, f"{missao[0]} - {missao[1]} [{status}]")

        atualizar_progresso()

# Marcar como concluída
def concluir_missao():
    selecionado = lista.curselection()
    if not selecionado:
        messagebox.showwarning("Aviso", "Selecione uma missão!")
        return
    
    item = lista.get(selecionado)
    id_missao = int(item.split(" - ")[0])
    
    cursor.execute("UPDATE missoes SET concluida = 1 WHERE id = ?", (id_missao,))
    conn.commit()
    atualizar_lista()

# Resetar dia
def resetar_missoes():
    cursor.execute("UPDATE missoes SET concluida = 0")
    conn.commit()
    atualizar_lista()

def atualizar_progresso():
    cursor.execute("SELECT COUNT(*) FROM missoes")
    total = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM missoes WHERE concluida = 1")
    concluidas = cursor.fetchone()[0]

    if total > 0:
        porcentagem = int((concluidas / total) * 100)
    else:
        porcentagem = 0

    label_progresso.config(
        text=f"Progresso: {concluidas} de {total} missões ({porcentagem}%)"
    )

def verificar_pendentes():
    cursor.execute("SELECT COUNT(*) FROM missoes WHERE concluida = 0")
    pendentes = cursor.fetchone()[0]

    if pendentes > 0:
        messagebox.showinfo(
            "Missões Pendentes",
            f"Você ainda tem {pendentes} missões pendentes hoje!"
        )

def reset_automatico():
    hoje = datetime.date.today().isoformat()

    cursor.execute("SELECT ultima_data FROM controle WHERE id = 1")
    resultado = cursor.fetchone()

    if resultado is None:
        cursor.execute("INSERT INTO controle (id, ultima_data) VALUES (1, ?)", (hoje,))
        conn.commit()
    else:
        ultima_data = resultado[0]

        if ultima_data != hoje:
            cursor.execute("UPDATE missoes SET concluida = 0")
            cursor.execute("UPDATE controle SET ultima_data = ?", (hoje,))
            conn.commit()

# Interface
root = tk.Tk()
root.title("Gerenciador de Missões - Mir4")
root.geometry("400x400")

lista = tk.Listbox(root, width=50)
lista.pack(pady=20)

btn_concluir = tk.Button(root, text="Marcar como Concluída", command=concluir_missao)
btn_concluir.pack(pady=5)

btn_reset = tk.Button(root, text="Resetar Missões", command=resetar_missoes)
btn_reset.pack(pady=5)

label_progresso = tk.Label(root, text="")
label_progresso.pack(pady=10)

# AGORA SIM chamamos as funções
reset_automatico()
atualizar_lista()
atualizar_progresso()
verificar_pendentes()

root.mainloop()
