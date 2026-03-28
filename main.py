import streamlit as st
import requests
from bs4 import BeautifulSoup
from datetime import datetime

st.title("Processos Abertos SIGAA - UFMA")

# URL da página pública de processos
url = "https://sigaa.ufma.br/sigaa/public/processo_seletivo/lista.jsf?aba=p-stricto&nivel=S"

# Requisição HTTP
res = requests.get(url, headers={"User-Agent": "Mozilla/5.0"})
soup = BeautifulSoup(res.text, "html.parser")

# Data atual
hoje = datetime.today()

processos = []

# Seleciona todas as linhas da tabela de processos
for row in soup.select("tr.linhaPar, tr.linhaImpar"):
    try:
        # Nome do curso
        nome = row.find("td").get_text(strip=True)
        
        # Link do edital
        link_tag = row.find("a")
        if not link_tag:
            continue
        link = link_tag["href"]
        if link.startswith("showEdital"):
            link = "https://sigaa.ufma.br/sigaa/public/processo_seletivo/" + link

        # Período
        periodo_text = row.select_one("td.colData.periodo").get_text(strip=True)
        datas = periodo_text.split(" a ")
        if len(datas) == 2:
            inicio = datetime.strptime(datas[0], "%d/%m/%Y")
            fim = datetime.strptime(datas[1], "%d/%m/%Y")
        else:
            inicio = fim = hoje

        # Só inclui processos abertos hoje
        if inicio <= hoje <= fim:
            processos.append({
                "nome": nome,
                "link": link,
                "inicio": inicio.strftime("%d/%m/%Y"),
                "fim": fim.strftime("%d/%m/%Y")
            })
    except:
        continue

# --- Mostra tabela no Streamlit ---
if processos:
    st.subheader("Tabela de processos abertos")
    st.table(processos)

    st.subheader("JSON para consumo por Apps Script")
    st.json(processos)
else:
    st.write("Nenhum processo aberto encontrado hoje.")