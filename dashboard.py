import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from tecnicos import supervisores

if "modal_idx" not in st.session_state:
    st.session_state.modal_idx = None

st.set_page_config(page_title="Dahshboard qualidade", layout="wide")
st.title("Dashboard Qualidade")

url = "https://docs.google.com/spreadsheets/d/1WVDNMTqQW9XXsVzUS5Z7wKtET_WW5dusmy9nAHNBPYM/gviz/tq?tqx=out:csv"
df = pd.read_csv(url, on_bad_lines='skip')

url_base = url = "https://docs.google.com/spreadsheets/d/1WVDNMTqQW9XXsVzUS5Z7wKtET_WW5dusmy9nAHNBPYM/gviz/tq?tqx=out:csv&gid=785059318"

@st.cache_data
def load_data():
    return pd.read_csv(url_base, on_bad_lines="skip")

df_dados = load_data()



df_base = df_dados[df_dados["MÊS"] == "NOV_DEZ"]

cols = ["RECENTE", "REINCIDENTE"]

for c in cols:
    df_base[c] = df_base[c].astype(str).str.strip().replace(["", "None", "nan"], pd.NA)

df_base = df_base.dropna(subset=cols, how="all")




def identificar_supervisor(nome):
    for supervisor, lista in supervisores.items():
        if nome.strip().upper() in [n.upper() for n in lista]:
            return supervisor
    return "Sem Supervisor"

df["Supervisor"] = df["EQUIPE"].apply(identificar_supervisor)

sup_escolhido = st.selectbox("Selecione o supervisor", sorted([s for s in df["Supervisor"].unique() if s != "Sem Supervisor"]))

filtrado = df[df["Supervisor"] == sup_escolhido]

df_temp_rec = filtrado.assign(
    pct_float = (
        filtrado["% RECENTE"]
        .astype(str)
        .str.replace("%", "", regex=False)
        .str.replace(",", ".", regex=False)
        .astype(float)
    )
)

top2_rencentes = df_temp_rec.nlargest(2, "pct_float")

df_temp_reinc = filtrado.assign(
    pct_float = (
        filtrado["% REINCIDENTE"]
        .astype(str)
        .str.replace("%", "", regex=False)
        .str.replace(",", ".", regex=False)
        .astype(float)
    )
)

top2_reincidentes = df_temp_reinc.nlargest(2, "pct_float")

valor_supervisor = df[df["EQUIPE"] == sup_escolhido].iloc[0]

df_recentes = df_base[
    (df_base["RECENTE.1"].astype(str).str.upper().str.strip() == "RECENTE") &
    (df_base["MÊS"].astype(str).str.upper().str.strip() == "NOV_DEZ") &
    (df_base["SUPERVISOR RECENTE"].astype(str).str.upper().str.strip() == sup_escolhido) 
    
]

df_group = df_recentes["Causa"].value_counts().reset_index()
df_group.columns = ["Causa", "Quantidade"]

df_reincidentes = df_base[
    (df_base["REINCIDENTE.1"].astype(str).str.upper().str.strip() == "REINCIDENTE") &
    (df_base["MÊS"].astype(str).str.upper().str.strip() == "NOV_DEZ") &
    (df_base["SUPERVISOR REINCIDENTE"].astype(str).str.upper().str.strip() == sup_escolhido) 
    
]

df_group2 = df_reincidentes["Causa"].value_counts().reset_index()
df_group2.columns = ["Causa", "Quantidade"]

causas = st.checkbox("Visualizar Causas")

margin = '-80px'

if causas:
    col2, col3 = st.columns(2)
    fig = px.bar(
        df_group,
        x="Quantidade",
        y="Causa",
        orientation="h",
        title="Causas Recentes"
    )

    fig.update_layout(
        xaxis_title=None,
        yaxis_title=None,
        font=dict(size=22),
        title_font=dict(size=24)
    )


    fig.update_xaxes(showticklabels=False)
    fig.update_traces(texttemplate='%{x}', textposition='outside')
    fig.update_yaxes(ticklabelposition="outside")
    col2.plotly_chart(fig, use_container_width=True)

    fig2 = px.bar(
        df_group2,
        x="Quantidade",
        y="Causa",
        orientation="h",
        title="Causas Reincidentes"
    )

    fig2.update_layout(
        xaxis_title=None,
        yaxis_title=None
    )

    fig2.update_layout(
        font=dict(size=22),
        title_font=dict(size=24)
        )

    fig2.update_xaxes(showticklabels=False)
    fig2.update_traces(texttemplate='%{x}', textposition='outside')
    fig2.update_yaxes(ticklabelposition="outside")
    col3.plotly_chart(fig2, use_container_width=True)
    
    margin = "-60px"


st.markdown("""
    <style>
        .content{
            max-width: 1400px;
            margin:auto;
        }
        .row1{
            margin-top: {margin};
            display: flex;
            justify-content:space-between;
            gap:30px
        }
        .row2{
            display: flex;
            justify-content: space-between;
            gap:10px;
        }
        .column{
            margin: 25px;
            text-align: center;
            justify-content:
        }
        .cards {
            display: flex;
            
            gap:20px;
            justify-content: center;
        }
        .card{
            min-width:175px;
            border-radius: 10px;
            background: #262730;
            text-align:center;
            font-size:25px;
            padding: 20px 10px;
            gap: 30px;
            box-shadow: 0px 4px 12px rgba(71, 72, 89, 0.2);
            border: solid 1px #61626b;
        }
        p{
            font-weight:bold;
            font-size:28px;
        }
        .card-table{
            background: #262730;

            width: fit-content; 
            border-radius:10px;
            margin: 25px 0;
            padding: 20px; 
            box-shadow: 0px 4px 12px rgba(71, 72, 89, 0.2);
            border: solid 1px #61626b;
            
        }
        .auto{
            margin: 25px auto !important;
        }
        table{
            
            border-radius: 10px;
            border-collapse: separate;
            border-spacing: 0;
            overflow: hidden;
        }
        label{
            font-size:22px;
            font-weight: 600;
            margin-bottom: 30px;
        }
        .link{
          color: white !important;
          text-decoration: none !important;
          transition: all ease-in-out 0.2s !important;
        }
        .link:hover{
            color: #827f7f !important;
            text-decoration: none;
        }
      
        .red{
            color: #9e0909;
            font-weight: bold;
        }
        .green{
            color:green;
            font-weight: bold;
        }
      

            
    </style>
""", unsafe_allow_html=True
)

if float(str(valor_supervisor["% RECENTE"]).replace("%", "").replace(",", ".")) > 7.0:

    recente =  f'<p style="color:red;">{float(str(valor_supervisor["% RECENTE"]).replace("%", "").replace(",", "."))} %</p>'
    recente_absoluto = f'<p style="color:red;">{int(str(valor_supervisor["RECENTES"]))}</p>'
else:
    recente =  f'<p style="color:green;">{float(str(valor_supervisor["% RECENTE"]).replace("%", "").replace(",", "."))} %</p>'
    recente_absoluto = f'<p style="color:green;">{int(str(valor_supervisor["RECENTES"]))}</p>'

if float(str(valor_supervisor["% REINCIDENTE"]).replace("%", "").replace(",", ".")) > 7.0:

    reincidente =  f'<p style="color:#9e0909;">{float(str(valor_supervisor["% REINCIDENTE"]).replace("%", "").replace(",", "."))} %</p>'
    reincidente_absoluto = f'<p style="color:#9e0909;">{int(str(valor_supervisor["REINCIDENTE"]))}</p>'
else:
    reincidente =  f'<p style="color:green;">{float(str(valor_supervisor["% REINCIDENTE"]).replace("%", "").replace(",", "."))} %</p>'
    reincidente_absoluto = f'<p style="color:green;">{int(str(valor_supervisor["REINCIDENTE"]))}</p>'

def color_value(recente, reincidente, recente_pr, reincidente_pr):
    linha_rec = f'<td class="green">{recente}</td>'
    linha_rec_pr = f'<td class="green">{recente_pr}</td>'
    linha_rei = f'<td class="green">{reincidente}</td>'
    linha_rei_pr = f'<td class="green">{reincidente_pr}</td>'
    
    if float(str(recente_pr).replace('%', "").replace(",", ".")) > 7.0:
        linha_rec = f'<td class="red">{recente}</td>'
        linha_rec_pr = f'<td class="red">{recente_pr}</td>'
    if float(str(reincidente_pr).replace('%', "").replace(",", ".")) > 7.0:
        linha_rei = f'<td class="red">{reincidente}</td>'
        linha_rei_pr = f'<td class="red">{reincidente_pr}</td>'
    
    return linha_rec, linha_rec_pr, linha_rei, linha_rei_pr

st.markdown(f"""
    <div class="row1 content">
        <div class="cards">
            <div class="card">
                <label>Total Adesões</>
                <p>{int(str(valor_supervisor["ADESÃO"])) + int(str(valor_supervisor["ME"]))}
            </div>
            <div class="card">
                <label>Recentes</>{recente_absoluto}
            </div>
            <div class="card">
                <label>% Recentes</>{recente} 
            </div>
        </div>
        <div class="cards">
            <div class="card">
                <label>Total Reparos</>
                <p>{int(str(valor_supervisor["REPARO"]))}
            </div>
            <div class="card">
                <label>Reincidentes</>{reincidente_absoluto}
            </div>
            <div class="card">
                <label>% Reincidentes</>{reincidente}            
            </div>
        </div>
    </div>
""", unsafe_allow_html=True)

rows_table = "<tbody>"

for idx, row in filtrado.iterrows():
    
    rec, rec_pr, rei, rei_pr, = color_value(row["RECENTES"], row["REINCIDENTE"], row["% RECENTE"], row["% REINCIDENTE"] )
   
    rows_table += f"""<tr>
            <td><a target="_self" class='link' href='?tech={idx}&sup={sup_escolhido}'>{row['EQUIPE']}</a></td>
            {rec}{rec_pr}{rei}{rei_pr}</tr>
        """
rows_table += "</tbody>"

rows_table_recentes = "<tbody>"

for idx, row in top2_rencentes.iterrows():
    
    rec, rec_pr, rei, rei_pr, = color_value(row["RECENTES"], row["REINCIDENTE"], row["% RECENTE"], row["% REINCIDENTE"] )

    rows_table_recentes += f"""<tr>
            <td><a target="_self" class='link' href='?tech={idx}&sup={sup_escolhido}'>{row['EQUIPE']}</a></td>
            {rec}{rec_pr}</tr>
        """
rows_table_recentes += "</tbody>"

rows_table_reincidentes = "<tbody>"

for idx, row in top2_reincidentes.iterrows():
    
    rec, rec_pr, rei, rei_pr, = color_value(row["RECENTES"], row["REINCIDENTE"], row["% RECENTE"], row["% REINCIDENTE"] )

    rows_table_reincidentes += f"""<tr>
            <td><a target="_self" class='link' href='?tech={idx}&sup={sup_escolhido}'>{row['EQUIPE']}</a></td>
            {rei}{rei_pr}</tr>
        """
rows_table_reincidentes += "</tbody>"


st.markdown(f"""
    <div class="row2 content">
        <div class="card-table">
            <table>
                <thead>
                    <tr>
                        <th>Equipe</th>
                        <th>Recentes</th>
                        <th>% Recente</th>
                        <th>Reincidentes</th>
                        <th>% Reincidente</th> 
                    </tr>
                </thead>{rows_table}
            </table>
        </div>
        <div class="column">
            <div class="card-table auto">
                <label>Ofensores reincidentes</label>
                <table>
                    <thead>
                        <tr>
                            <th>Equipe</th>
                            <th>Recentes</th>
                            <th>% Recente</th>
                        </tr>
                    </thead>{rows_table_recentes}
                </table>
            </div>
            <div class="card-table auto">
                <label>Ofensores recentes</label>
                <table>
                    <thead>
                        <tr>
                            <th>Equipe</th>
                            <th>Reincidentes</th>
                            <th>% Reincidentes</th>
                        </tr>
                    </thead>{rows_table_reincidentes}
                </table>
            <div>
        </div>
    </div>
    
    </div>
""", unsafe_allow_html=True)

@st.dialog("Detalhes do Técnico")
def show_modal(dados):
    name = dados["EQUIPE"]
    st.write(name)
    st.write("Recentes:")
   
    df_filtrado1 = df_base[(df_base["TÉCNICO RECENTE"] == name) & (df_base["MÊS"] == 'NOV_DEZ')][["TÉCNICO RECENTE", "DIAS RECENTE", "ORDEM RECENTE", "Cliente", "Causa", "FimData" ]]
    st.dataframe(df_filtrado1)
    
    st.write("Reincidentes:")
    name = dados["EQUIPE"]
    df_filtrado2 = df_base[(df_base["TÉCNICO REINCIDENTE"] == name) & (df_base["MÊS"] == 'NOV_DEZ')][["TÉCNICO REINCIDENTE", "DIAS REINCIDENTE", "ORDEM REINCIDENTE", "Cliente", "Causa", "FimData" ]]
    st.dataframe(df_filtrado2)
    
    

# Evento para abrir
if "tech" in st.query_params:
    idx = int(st.query_params["tech"])

    if idx in df.index:
        dados = df.loc[idx]
        show_modal(dados)
      
        if sup_escolhido != st.query_params["sup"] or st.query_params["sup"] == "ALEX FABIANO MENDONÇA CORREA":
            
            st.query_params.clear()
            
