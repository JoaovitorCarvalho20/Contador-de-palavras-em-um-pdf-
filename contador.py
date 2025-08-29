import pdfplumber
import os
import csv
import matplotlib.pyplot as plt
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, BooleanVar
import numpy as np

# ---------- Interface ----------
janela = tk.Tk()
janela.title("Contador de Palavras em PDFs")
janela.geometry("700x550")
janela.configure(bg="#f0f0f0")  # fundo cinza claro

# Variáveis
pasta_pdfs_var = tk.StringVar()
pasta_csv_var = tk.StringVar()
gerar_csv_var = BooleanVar(value=False)

# Widgets
lbl_step1 = tk.Label(janela, text="Escolher a pasta com PDFs", bg="#f0f0f0")
lbl_step1.pack(pady=(10,2))

btn_pdfs = tk.Button(janela, text="Selecionar Pasta PDFs", bg="#4CAF50", fg="white",
                     relief="raised", borderwidth=3)
btn_pdfs.pack(pady=2)

lbl_status_pdfs = tk.Label(janela, text="Pasta PDFs: Nenhuma pasta selecionada", bg="#f0f0f0")
lbl_status_pdfs.pack(pady=2)

lbl_step2 = tk.Label(janela, text="Digite as palavras-chave (separadas por vírgula):", bg="#f0f0f0")
lbl_step2.pack(pady=(10,2))

entrada_keywords = tk.Entry(janela, width=60, bg="white")
entrada_keywords.pack(pady=2)
entrada_keywords.insert(0, "python, dados, algoritmo")

lbl_step3 = tk.Label(janela, text="Gerar CSV (opcional)", bg="#f0f0f0")
lbl_step3.pack(pady=(10,2))

chk_csv = tk.Checkbutton(janela, text="Gerar CSV", variable=gerar_csv_var, bg="#f0f0f0")
chk_csv.pack(pady=2)

lbl_step4 = tk.Label(janela, text="Processar e gerar resultados", bg="#f0f0f0")
lbl_step4.pack(pady=(10,2))

btn_processar = tk.Button(janela, text="Processar PDFs", bg="#2196F3", fg="white",
                          relief="raised", borderwidth=3)
btn_processar.pack(pady=5)

resultado_text = scrolledtext.ScrolledText(janela, width=80, height=20, bg="white")
resultado_text.pack(pady=10, padx=10)

# ---------- Funções ----------
def escolher_pasta_pdfs():
    pasta = filedialog.askdirectory(title="Selecione a pasta com PDFs")
    if pasta:
        pasta_pdfs_var.set(pasta)
        lbl_status_pdfs.config(text=f"Pasta PDFs: {pasta}")
    else:
        lbl_status_pdfs.config(text="Pasta PDFs: Nenhuma pasta selecionada")

def marcar_csv():
    pasta = filedialog.askdirectory(title="Selecione a pasta para salvar o CSV")
    if pasta:
        pasta_csv_var.set(pasta)
        gerar_csv_var.set(True)
    else:
        gerar_csv_var.set(False)

def contar_palavras(pdf_teste, keywords):
    contagem = {k: 0 for k in keywords}
    with pdfplumber.open(pdf_teste) as pdf:
        for pagina in pdf.pages:
            texto = pagina.extract_text()
            if texto:
                texto = texto.lower()
                for k in keywords:
                    contagem[k] += texto.count(k.lower())
    return contagem

def gerar_grafico_comparativo(resultados_csv, keywords):
    arquivos = [r['Arquivo'] for r in resultados_csv]
    x = np.arange(len(arquivos))
    largura = 0.8 / len(keywords)
    
    plt.figure(figsize=(10,6))
    for i, palavra in enumerate(keywords):
        valores = [r[palavra] for r in resultados_csv]
        plt.bar(x + i*largura, valores, width=largura, label=palavra)
    
    plt.xticks(x + largura*(len(keywords)-1)/2, arquivos, rotation=45, ha="right")
    plt.ylabel("Ocorrências")
    plt.title("Contagem de palavras por PDF")
    plt.legend()
    plt.tight_layout()
    plt.show()

def processar():
    pasta = pasta_pdfs_var.get()
    if not pasta:
        messagebox.showwarning("Aviso", "Escolha a pasta com PDFs primeiro.")
        return
    
    keywords = entrada_keywords.get().split(",")
    keywords = [k.strip().lower() for k in keywords if k.strip()]
    if not keywords:
        messagebox.showwarning("Aviso", "Digite pelo menos uma palavra-chave.")
        return
    
    arquivos = [f for f in os.listdir(pasta) if f.endswith(".pdf")]
    if not arquivos:
        messagebox.showinfo("Aviso", "Nenhum PDF encontrado na pasta.")
        return
    
    resultado_text.delete("1.0", "end")
    resultados_csv = []

    for arquivo in arquivos:
        caminho_pdf = os.path.join(pasta, arquivo)
        resultado = contar_palavras(caminho_pdf, keywords)
        resultado_text.insert("end", f"\nArquivo: {arquivo}\n")
        linha = {"Arquivo": arquivo}
        for palavra, qtd in resultado.items():
            resultado_text.insert("end", f"{palavra}: {qtd}\n")
            linha[palavra] = qtd
        resultados_csv.append(linha)
        resultado_text.insert("end", "-"*30 + "\n")
    
    if gerar_csv_var.get() and pasta_csv_var.get():
        csv_path = os.path.join(pasta_csv_var.get(), "relatorio.csv")
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["Arquivo"] + keywords)
            writer.writeheader()
            writer.writerows(resultados_csv)
        messagebox.showinfo("Sucesso", f"Relatório CSV salvo em:\n{csv_path}")

    gerar_grafico_comparativo(resultados_csv, keywords)

# ---------- Conectar funções aos botões ----------
btn_pdfs.config(command=escolher_pasta_pdfs)
chk_csv.config(command=marcar_csv)
btn_processar.config(command=processar)

janela.mainloop()
