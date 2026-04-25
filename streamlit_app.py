import streamlit as st
from streamlit_gsheets import GSheetsConnection
import pandas as pd
from datetime import date

# Configuração da Página
st.set_page_config(page_title="Estoque Cloud", page_icon="📦")

st.title("📦 Controle de Estoque na Nuvem")

# Conexão com Google Sheets (Configurar URL no Secrets do Streamlit Cloud)
conn = st.connection("gsheets", type=GSheetsConnection)

# Carregar dados existentes
# Substitua a parte de carregar dados por esta:
try:
    df_estoque = conn.read()
    # Remove linhas totalmente vazias que o Sheets às vezes cria
    df_estoque = df_estoque.dropna(how='all') 
except Exception:
    df_estoque = pd.DataFrame(columns=['Código', 'Produto', 'Preço', 'Quantidade', 'Validade'])





#try:
#    df_estoque = conn.read(ttl="0s") # ttl=0 força a atualização em tempo real
#except:
#    df_estoque = pd.DataFrame(columns=['Código', 'Produto', 'Preço', 'Quantidade', 'Validade'])

menu = st.sidebar.selectbox("Menu", ["Ver Estoque", "Adicionar Produto"])

if menu == "Adicionar Produto":
    st.subheader("➕ Cadastrar Item")
    with st.form("add_form"):
        codigo = st.text_input("Código de Barras (Use o scanner do celular)")
        nome = st.text_input("Nome do Produto")
        preco = st.number_input("Preço (R$)", min_value=0.0)
        qtd = st.number_input("Quantidade", min_value=0)
        validade = st.date_input("Validade", min_value=date.today())
        
        if st.form_submit_button("Salvar na Planilha"):
            novo_dado = pd.DataFrame([[codigo, nome, preco, qtd, str(validade)]], 
                                     columns=['Código', 'Produto', 'Preço', 'Quantidade', 'Validade'])
            
            # Adiciona ao dataframe atual e atualiza a planilha
            df_atualizado = pd.concat([df_estoque, novo_dado], ignore_index=True)
            conn.update(data=df_atualizado)
            st.success("Dados salvos no Google Sheets!")
            st.cache_data.clear() # Limpa o cache para mostrar o novo item

elif menu == "Ver Estoque":
    st.subheader("📋 Itens Cadastrados")
    
    if not df_estoque.empty:
        # Lógica de Validade
        df_exibicao = df_estoque.copy()
        hoje = date.today()
        
        def status_validade(val):
            try:
                dt = pd.to_datetime(val).date()
                if dt < hoje: return "❌ VENCIDO"
                if (dt - hoje).days <= 15: return "⚠️ BREVE"
                return "✅ OK"
            except: return "S/ DATA"

        df_exibicao['Status'] = df_exibicao['Validade'].apply(status_validade)
        
        # Filtro de Busca
        busca = st.text_input("🔍 Buscar Produto")
        if busca:
            df_exibicao = df_exibicao[df_exibicao['Produto'].str.contains(busca, case=False)]
            
        st.dataframe(df_exibicao, use_container_width=True)
        
        # Resumo
        total = (pd.to_numeric(df_exibicao['Preço']) * pd.to_numeric(df_exibicao['Quantidade'])).sum()
        st.metric("Valor Total em Estoque", f"R$ {total:,.2f}")
    else:
        st.info("Nenhum dado encontrado na planilha.")
