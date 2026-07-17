import streamlit as st
import pandas as pd
import numpy as np
import time
import PyPDF2
import re
import skfuzzy as fuzz
from skfuzzy import control as ctrl

st.set_page_config(page_title="O VETERANO - Protótipo", layout="wide")

# BANCO DE DADOS SIMULADO
DISCIPLINAS_DB = {
    # 1º Período
    "CÁLCULO I": {"periodo": 1, "dificuldade": 8.0, "correlacionadas": [], "pesos": []},
    "GEOMETRIA ANALÍTICA": {"periodo": 1, "dificuldade": 7.0, "correlacionadas": [], "pesos": []},
    "ALGORITMO E PROGRAMAÇÃO DE COMPUTADORES 1": {"periodo": 1, "dificuldade": 7.5, "correlacionadas": [], "pesos": []},
    "INTRODUÇÃO À ENGENHARIA MECATRÔNICA": {"periodo": 1, "dificuldade": 3.0, "correlacionadas": [], "pesos": []},
    "QUÍMICA GERAL TEÓRICA": {"periodo": 1, "dificuldade": 6.5, "correlacionadas": [], "pesos": []},
    "CÁLCULOS EM QUÍMICA": {"periodo": 1, "dificuldade": 6.0, "correlacionadas": [], "pesos": []},
    "LEITURA E PRODUÇÃO TEXTUAL 1": {"periodo": 1, "dificuldade": 4.0, "correlacionadas": [], "pesos": []},
    
    # 2º Período
    "CÁLCULO II": {"periodo": 2, "dificuldade": 8.5, "correlacionadas": ["CÁLCULO I", "GEOMETRIA ANALÍTICA"], "pesos": [0.7, 0.3]},
    "ÁLGEBRA LINEAR": {"periodo": 2, "dificuldade": 7.5, "correlacionadas": ["GEOMETRIA ANALÍTICA"], "pesos": [1.0]},
    "PROGRAMAÇÃO ORIENTADA A OBJETOS": {"periodo": 2, "dificuldade": 7.0, "correlacionadas": ["ALGORITMO E PROGRAMAÇÃO DE COMPUTADORES 1"], "pesos": [1.0]},
    "FÍSICA 1": {"periodo": 2, "dificuldade": 8.5, "correlacionadas": ["CÁLCULO I", "GEOMETRIA ANALÍTICA"], "pesos": [0.6, 0.4]},
    "LABORATÓRIO DE FÍSICA 1": {"periodo": 2, "dificuldade": 5.0, "correlacionadas": ["FÍSICA 1"], "pesos": [1.0]},
    "QUÍMICA GERAL EXPERIMENTAL": {"periodo": 2, "dificuldade": 5.0, "correlacionadas": ["QUÍMICA GERAL TEÓRICA", "CÁLCULOS EM QUÍMICA"], "pesos": [0.6, 0.4]},
    "DESENHO TÉCNICO": {"periodo": 2, "dificuldade": 6.0, "correlacionadas": ["GEOMETRIA ANALÍTICA"], "pesos": [1.0]},

    # 3º Período
    "CÁLCULO III": {"periodo": 3, "dificuldade": 9.0, "correlacionadas": ["CÁLCULO II"], "pesos": [1.0]},
    "PROBABILIDADE E ESTATÍSTICA": {"periodo": 3, "dificuldade": 7.5, "correlacionadas": ["CÁLCULO I"], "pesos": [1.0]},
    "ESTRUTURAS DE DADOS": {"periodo": 3, "dificuldade": 8.0, "correlacionadas": ["PROGRAMAÇÃO ORIENTADA A OBJETOS"], "pesos": [1.0]},
    "FÍSICA 2": {"periodo": 3, "dificuldade": 9.0, "correlacionadas": ["FÍSICA 1", "CÁLCULO II"], "pesos": [0.6, 0.4]},
    "INTRODUÇÃO À ROBÓTICA": {"periodo": 3, "dificuldade": 7.0, "correlacionadas": ["ÁLGEBRA LINEAR", "ALGORITMO E PROGRAMAÇÃO DE COMPUTADORES 1"], "pesos": [0.5, 0.5]},
    "ESTÁTICA": {"periodo": 3, "dificuldade": 8.0, "correlacionadas": ["FÍSICA 1", "GEOMETRIA ANALÍTICA"], "pesos": [0.6, 0.4]},

    # 4º Período
    "CÁLCULO NUMÉRICO": {"periodo": 4, "dificuldade": 8.0, "correlacionadas": ["CÁLCULO II", "ALGORITMO E PROGRAMAÇÃO DE COMPUTADORES 1"], "pesos": [0.6, 0.4]},
    "INFERÊNCIA": {"periodo": 4, "dificuldade": 7.5, "correlacionadas": ["PROBABILIDADE E ESTATÍSTICA"], "pesos": [1.0]},
    "TEORIA DOS GRAFOS": {"periodo": 4, "dificuldade": 7.5, "correlacionadas": ["ESTRUTURAS DE DADOS"], "pesos": [1.0]},
    "FÍSICA 3": {"periodo": 4, "dificuldade": 8.5, "correlacionadas": ["FÍSICA 2", "CÁLCULO III"], "pesos": [0.6, 0.4]},
    "MATEMÁTICA FINANCEIRA E ENGENHARIA ECONÔMICA": {"periodo": 4, "dificuldade": 6.0, "correlacionadas": ["PROBABILIDADE E ESTATÍSTICA"], "pesos": [1.0]},
    "RESISTÊNCIA DOS MATERIAIS 1": {"periodo": 4, "dificuldade": 8.5, "correlacionadas": ["ESTÁTICA", "CÁLCULO II"], "pesos": [0.7, 0.3]},
    "INGLÊS INSTRUMENTAL I": {"periodo": 4, "dificuldade": 4.0, "correlacionadas": ["LEITURA E PRODUÇÃO TEXTUAL 1"], "pesos": [1.0]},
    "LABORATÓRIO DE ROBÓTICA": {"periodo": 4, "dificuldade": 7.5, "correlacionadas": ["INTRODUÇÃO À ROBÓTICA", "PROGRAMAÇÃO ORIENTADA A OBJETOS"], "pesos": [0.6, 0.4]},

    # 5º Período
    "OTIMIZAÇÃO NUMÉRICA": {"periodo": 5, "dificuldade": 8.0, "correlacionadas": ["CÁLCULO NUMÉRICO", "TEORIA DOS GRAFOS"], "pesos": [0.6, 0.4]},
    "PESQUISA OPERACIONAL": {"periodo": 5, "dificuldade": 6.0, "correlacionadas": ["ÁLGEBRA LINEAR", "INFERÊNCIA", "CÁLCULO NUMÉRICO"], "pesos": [0.3, 0.3,0.3]},
    "BANCO DE DADOS": {"periodo": 5, "dificuldade": 6.5, "correlacionadas": ["ESTRUTURAS DE DADOS", "ALGORITMO E PROGRAMAÇÃO DE COMPUTADORES 1"], "pesos": [0.5, 0.5]},
    "INTELIGÊNCIA ARTIFICIAL": {"periodo": 5, "dificuldade": 7.0, "correlacionadas": ["PROBABILIDADE E ESTATÍSTICA", "ALGORITMO E PROGRAMAÇÃO DE COMPUTADORES 1"], "pesos": [0.5, 0.5]},
    "VIBRAÇÕES MECÂNICAS": {"periodo": 5, "dificuldade": 8.5, "correlacionadas": ["ESTÁTICA", "CÁLCULO III"], "pesos": [0.6, 0.4]},
    "CIRCUITOS ELÉTRICOS": {"periodo": 5, "dificuldade": 8.5, "correlacionadas": ["FÍSICA 3", "CÁLCULO III"], "pesos": [0.6, 0.4]},
    "LÓGICA DIGITAL": {"periodo": 6, "dificuldade": 6.0, "correlacionadas": ["DESENHO TÉCNICO", "LABORATÓRIO DE ROBÓTICA"], "pesos": [4.0, 6.0]},

    # 6º Período
    "MÉTODO DOS ELEMENTOS FINITOS": {"periodo": 6, "dificuldade": 8.0, "correlacionadas": ["CÁLCULO NUMÉRICO", "RESISTÊNCIA DOS MATERIAIS 1"], "pesos": [0.5, 0.5]},
    "FUNDAMENTOS DE ADMINISTRAÇÃO": {"periodo": 6, "dificuldade": 3.0, "correlacionadas": [], "pesos": []},
    "TERMODINÂMICA": {"periodo": 6, "dificuldade": 7.5, "correlacionadas": ["FÍSICA 2", "CÁLCULO II"], "pesos": [0.6, 0.4]},
    "PROCESSOS E SISTEMAS ADMINISTRATIVOS": {"periodo": 6, "dificuldade": 3.0, "correlacionadas": ["FUNDAMENTOS DE ADMINISTRAÇÃO"], "pesos": [1.0]},
    "PRINCÍPIOS DE CONTROLE E SERVOMECANISMOS": {"periodo": 6, "dificuldade": 7.0, "correlacionadas": ["CIRCUITOS ELÉTRICOS", "CÁLCULO III"], "pesos": [0.5, 0.5]},
    "MECÂNICA DOS FLUIDOS": {"periodo": 5, "dificuldade": 8.0, "correlacionadas": ["FÍSICA 2", "CÁLCULO II", "CÁLCULO III"], "pesos": [0.4, 0.3, 0.3]},

    # 7º Período
    "MICROCONTROLADORES": {"periodo": 7, "dificuldade": 7.5, "correlacionadas": ["LÓGICA DIGITAL", "ALGORITMO E PROGRAMAÇÃO DE COMPUTADORES 1"], "pesos": [0.6, 0.4]},
    "PROCESSOS QUÍMICOS": {"periodo": 7, "dificuldade": 7.5, "correlacionadas": ["TERMODINÂMICA", "QUÍMICA GERAL TEÓRICA"], "pesos": [0.7, 0.3]},
    "ELEMENTOS DE MÁQUINAS": {"periodo": 7, "dificuldade": 7.5, "correlacionadas": ["RESISTÊNCIA DOS MATERIAIS 1", "DESENHO TÉCNICO"], "pesos": [0.7, 0.3]},
    "GESTÃO DE PESSOAS": {"periodo": 7, "dificuldade": 3.0, "correlacionadas": ["FUNDAMENTOS DE ADMINISTRAÇÃO"], "pesos": [1.0]},
    "INGLÊS INSTRUMENTAL II": {"periodo": 7, "dificuldade": 3.0, "correlacionadas": ["INGLÊS INSTRUMENTAL I"], "pesos": [1.0]},

    # 8º Período
    "SISTEMAS HIDRÁULICOS E PNEUMÁTICOS": {"periodo": 8, "dificuldade": 8.0, "correlacionadas": ["MECÂNICA DOS FLUIDOS"], "pesos": [1.0]},
    "TRANSFERÊNCIA DE CALOR": {"periodo": 8, "dificuldade": 8.5, "correlacionadas": ["TERMODINÂMICA", "MECÂNICA DOS FLUIDOS"], "pesos": [0.6, 0.4]},
    "MANUTENÇÃO ELETROMECÂNICA": {"periodo": 8, "dificuldade": 7.5, "correlacionadas": ["ELEMENTOS DE MÁQUINAS"], "pesos": [1.0]},
    "AUTOMAÇÃO INDUSTRIAL": {"periodo": 8, "dificuldade": 7.5, "correlacionadas": ["PRINCÍPIOS DE CONTROLE E SERVOMECANISMOS", "MICROCONTROLADORES"], "pesos": [0.5, 0.5]},
    "COMPORTAMENTO ORGANIZACIONAL": {"periodo": 8, "dificuldade": 3.0, "correlacionadas": ["GESTÃO DE PESSOAS"], "pesos": [1.0]},

    # 9º Período
    "LEITURA E PRODUÇÃO TEXTUAL II": {"periodo": 9, "dificuldade": 3.5, "correlacionadas": ["LEITURA E PRODUÇÃO TEXTUAL 1"], "pesos": [1.0]},
    "TRABALHO DE CONCLUSÃO DE CURSO": {"periodo": 9, "dificuldade": 9.0, "correlacionadas": ["LEITURA E PRODUÇÃO TEXTUAL 1", "LEITURA E PRODUÇÃO TEXTUAL II"], "pesos": [0.5, 0.5]},
    "MEIO AMBIENTE E SUSTENTABILIDADE": {"periodo": 9, "dificuldade": 3.0, "correlacionadas": [], "pesos": []},

    # 10º Período
    "ESTÁGIO SUPERVISIONADO": {"periodo": 10, "dificuldade": 5.0, "correlacionadas": [], "pesos": []},
}

# EXTRATOR DE PDF 
def extrair_dados_historico(uploaded_file):
    reader = PyPDF2.PdfReader(uploaded_file)
    text = ""
    for page in reader.pages:
        text += page.extract_text() + "\n"

    # Extrair MGA
    mga_match = re.search(r'Média Global do Aluno:\s*([\d,]+)', text)
    mga = float(mga_match.group(1).replace(',', '.')) if mga_match else 0.0

    # Extrair Nome
    nome_match = re.search(r'Nome:\s*(.*?)\n', text)
    nome = nome_match.group(1).strip() if nome_match else "Aluno(a)"
    
    notas = {}
    status_dict = {}
    semestres_cursados = {}
    
    full_text = text.replace('\n', ' ')
    
    # Regex que busca semestre, disciplina, o status e a nota. Ignora 'SISTEMA' de 'SISTEMA DE SELEÇÃO UNIFICADA'
    # E funciona independentemente das quebras de linha do PDF
    pattern = r'\b(20\d{2}\.\d)\s*(?!SISTEMA)([A-ZÀ-Úa-z0-9\-\s,]{2,80}?)\s*(?:Docente\(s\):.*?|)(AP|RM|RMF|CS|RF|AV|CC|DS|MT|AVM|DNL|AVP)\s+([A-Z0-9]+)\s+(\d{2,3}?)\s*(10\.0|\d{1,2}\.\d|--)'
    
    matches = re.finditer(pattern, full_text)
    
    for match in matches:
        semestre = match.group(1).strip()
        disciplina = match.group(2).strip()
        status = match.group(3).strip()
        nota_str = match.group(6).strip()
        
        # Vamos manter o status mais recente/melhor
        status_dict[disciplina] = status
        
        if semestre not in semestres_cursados:
            semestres_cursados[semestre] = []
        semestres_cursados[semestre].append({
            "Disciplina": disciplina,
            "Status": status,
            "Nota": nota_str
        })
        
        if status in ['AP', 'RM', 'RMF', 'RF', 'AV', 'DS', 'DNL', 'AVP']:
            try:
                nota = float(nota_str)
                if disciplina in notas:
                    notas[disciplina] = max(notas[disciplina], nota)
                else:
                    notas[disciplina] = nota
            except:
                pass
                        
    return {
        "nome": nome,
        "mga": mga,
        "notas": notas,
        "status": status_dict,
        "semestres": semestres_cursados
    }

def descobrir_grade_restante(status_dict):
    # Projeta todas as disciplinas que o aluno ainda precisa fazer agrupadas por período
    grade_pendente = {}
    for mat, info in DISCIPLINAS_DB.items():
        # Filtra as matérias que não têm status 'AP' (Aprovado) nem 'CS' (Cursando atualmente)
        if status_dict.get(mat) not in ['AP', 'CS']:
            periodo = info['periodo']
            if periodo not in grade_pendente:
                grade_pendente[periodo] = []
            grade_pendente[periodo].append(mat)
                
    return grade_pendente

# MOTOR DE INFERÊNCIA FUZZY
_fuzzy_engine = None

def get_fuzzy_engine():
    global _fuzzy_engine
    if _fuzzy_engine is not None:
        return _fuzzy_engine
        
    # Antecedentes (Entradas) e Consequentes (Saídas)
    nota_base = ctrl.Antecedent(np.arange(0, 10.1, 0.1), 'nota_base')
    dificuldade = ctrl.Antecedent(np.arange(0, 10.1, 0.1), 'dificuldade')
    
    probabilidade = ctrl.Consequent(np.arange(0, 101, 1), 'probabilidade')
    nota_prevista = ctrl.Consequent(np.arange(0, 10.1, 0.1), 'nota_prevista')

    # Funções de pertinência (Membership Functions)
    nota_base.automf(3, names=['baixa', 'media', 'alta'])
    dificuldade.automf(3, names=['facil', 'media', 'dificil'])
    
    # Probabilidade: Baixa, Media, Alta
    probabilidade['baixa'] = fuzz.trimf(probabilidade.universe, [0, 0, 60])
    probabilidade['media'] = fuzz.trimf(probabilidade.universe, [30, 50, 80])
    probabilidade['alta'] = fuzz.trimf(probabilidade.universe, [60, 100, 100])
    
    # Nota Prevista: Baixa, Media, Alta
    nota_prevista['baixa'] = fuzz.trimf(nota_prevista.universe, [0, 0, 6])
    nota_prevista['media'] = fuzz.trimf(nota_prevista.universe, [4, 6, 7])
    nota_prevista['alta'] = fuzz.trimf(nota_prevista.universe, [7, 10, 10])

    # Regras Fuzzy (Base de Conhecimento)
    regras = []
    
    # Se Dificuldade é Difícil
    regras.append(ctrl.Rule(nota_base['baixa'] & dificuldade['dificil'], (probabilidade['baixa'], nota_prevista['baixa'])))
    regras.append(ctrl.Rule(nota_base['media'] & dificuldade['dificil'], (probabilidade['baixa'], nota_prevista['baixa'])))
    regras.append(ctrl.Rule(nota_base['alta'] & dificuldade['dificil'], (probabilidade['media'], nota_prevista['media'])))
    
    # Se Dificuldade é Média
    regras.append(ctrl.Rule(nota_base['baixa'] & dificuldade['media'], (probabilidade['baixa'], nota_prevista['baixa'])))
    regras.append(ctrl.Rule(nota_base['media'] & dificuldade['media'], (probabilidade['media'], nota_prevista['media'])))
    regras.append(ctrl.Rule(nota_base['alta'] & dificuldade['media'], (probabilidade['alta'], nota_prevista['alta'])))

    # Se Dificuldade é Fácil
    regras.append(ctrl.Rule(nota_base['baixa'] & dificuldade['facil'], (probabilidade['media'], nota_prevista['media'])))
    regras.append(ctrl.Rule(nota_base['media'] & dificuldade['facil'], (probabilidade['alta'], nota_prevista['alta'])))
    regras.append(ctrl.Rule(nota_base['alta'] & dificuldade['facil'], (probabilidade['alta'], nota_prevista['alta'])))

    sistema_controle = ctrl.ControlSystem(regras)
    _fuzzy_engine = ctrl.ControlSystemSimulation(sistema_controle)
    
    return _fuzzy_engine


# LÓGICA DE PREVISÃO FUZZY
def calcular_previsao(disciplina_alvo, notas_aluno, mga=0.0):
    info = DISCIPLINAS_DB.get(disciplina_alvo)
    if not info:
        return None, "Disciplina não cadastrada na base de conhecimento."
    
    nota_base = 0
    soma_pesos = 0
    detalhes = []
    
    for mat, peso in zip(info["correlacionadas"], info["pesos"]):
        if mat in notas_aluno:
            nota_mat = notas_aluno[mat]
            nota_base += nota_mat * peso
            soma_pesos += peso
            
            status_emoji = "🟢" if nota_mat >= 6.0 else "🔴"
            detalhes.append(f"{status_emoji} **{mat}:** {nota_mat} (Impacto: {int(peso*100)}%)")
        else:
            detalhes.append(f"⚪ **{mat}:** Não cursada/Não encontrada")
            
    if soma_pesos > 0:
        nota_especifica = nota_base / soma_pesos
        # Mistura a nota das matérias base (70% de peso) com o MGA do aluno (30% de peso)
        nota_base = (nota_especifica * 0.7) + (mga * 0.3)
        detalhes.append(f"⭐ **MGA ({mga}):** Utilizado como bônus/penalidade global (Impacto: 30%)")
    else:
        # Se não tem matérias correlacionadas, o MGA do aluno dita a proficiência base dele!
        if mga > 0:
            nota_base = mga
            detalhes.append(f"⭐ **MGA ({mga}):** Como não há pré-requisitos, a avaliação usou seu MGA como base principal.")
        else:
            nota_base = 5.5 
            detalhes.append("Sem matérias base e sem MGA. Avaliação neutra.")
        
    # Inferência usando o Sistema Especialista Fuzzy
    engine = get_fuzzy_engine()
    
    # Injetar os valores de entrada na rede fuzzy
    engine.input['nota_base'] = float(nota_base)
    engine.input['dificuldade'] = float(info["dificuldade"])
    
    try:
        # Processamento/Defuzzificação (Centroide)
        engine.compute()
        nota_prevista = engine.output['nota_prevista']
        prob_aprovacao = engine.output['probabilidade']
    except Exception as e:
        # Fallback de segurança 
        nota_prevista = nota_base
        prob_aprovacao = 50.0
    
    # Garantir que os limites fiquem entre 0-10 e 0-100%
    nota_prevista = max(0, min(10, nota_prevista))
    prob_aprovacao = max(0, min(100, prob_aprovacao))
    
    return {
        "nota_prevista": nota_prevista,
        "probabilidade": prob_aprovacao,
        "detalhes": detalhes,
        "dificuldade": info["dificuldade"],
        "periodo": info["periodo"]
    }, "Sucesso"


# INTERFACE STREAMLIT
st.title("🎓 O VETERANO - Assistente de Grade Curricular")
st.write("Faça o upload do seu histórico acadêmico e descubra sua probabilidade de sucesso nas próximas disciplinas!")

col_upload, col_result = st.columns([1, 2])

with col_upload:
    st.subheader("1. Seu Histórico")
    uploaded_pdf = st.file_uploader("Envie seu Histórico (PDF)", type=["pdf"])
    
    if uploaded_pdf is not None:
        with st.spinner("Lendo histórico via PDF..."):
            st.session_state.aluno = extrair_dados_historico(uploaded_pdf)
        
        st.success(f"Bem-vindo(a)!")
        st.write(f"**MGA Atual:** {st.session_state.aluno['mga']}")
        
        with st.expander("Ver Notas Extraídas"):
            df_notas = pd.DataFrame([
                {"Disciplina": k, "Nota": v, "Status": st.session_state.aluno['status'][k]} 
                for k, v in st.session_state.aluno['notas'].items()
            ])
            st.dataframe(df_notas, hide_index=True)

with col_result:
    st.subheader("2. Simulação de Disciplina")
    if "aluno" in st.session_state:
        aba_unica, aba_atual, aba_semestre, aba_historico = st.tabs([
            "Análise Única", 
            "Semestre Atual", 
            "Grade Restante", 
            "Histórico"
        ])
        
        with aba_unica:
            # Filtrar matérias que o aluno já foi aprovado (AP)
            disciplinas_disponiveis = [
                d for d in DISCIPLINAS_DB.keys() 
                if st.session_state.aluno['status'].get(d) != 'AP'
            ]
            if not disciplinas_disponiveis:
                st.success("Você já concluiu todas as disciplinas cadastradas na base!")
            else:
                alvo = st.selectbox("Qual disciplina você quer cursar?", disciplinas_disponiveis)
                
                if st.button("🔮 Prever meu Desempenho", type="primary"):
                    resultado, msg = calcular_previsao(alvo, st.session_state.aluno['notas'], st.session_state.aluno.get('mga', 0.0))
                    
                    if resultado:
                        st.divider()
                        st.markdown(f"### Análise para: **{alvo}** ({resultado['periodo']}º Período)")
                        
                        met1, met2, met3 = st.columns(3)
                        met1.metric("Dificuldade Histórica", f"{resultado['dificuldade']}/10")
                        met2.metric("Sua Nota Prevista", f"{resultado['nota_prevista']:.1f}")
                        
                        prob = resultado['probabilidade']
                        cor = "green" if prob >= 60 else "orange" if prob >= 45 else "red"
                        risco = "Baixo Risco" if prob >= 60 else "Risco Moderado" if prob >= 45 else "Alto Risco"
                            
                        met3.metric("Probabilidade de Aprovação", f"{prob:.1f}%")
                        
                        st.markdown(f"**Diagnóstico:** Baseado no seu histórico, esta disciplina apresenta **:{cor}[{risco}]**.")
                        
                        st.markdown("#### 🔍 Por que chegamos nesse resultado?")
                        for det in resultado["detalhes"]:
                            st.write(det)
                            
        with aba_atual:
            st.write("Aqui estão as matérias que você está cursando neste momento e a nossa previsão de como você vai se sair nelas.")
            materias_cursando = [mat for mat, stat in st.session_state.aluno['status'].items() if stat == 'CS']
            
            if not materias_cursando:
                st.info("Você não está cursando nenhuma matéria no momento, ou o PDF não listou turmas com status 'CS'.")
            else:
                st.markdown("### 📚 Suas Disciplinas Atuais:")
                for mat in materias_cursando:
                    if mat in DISCIPLINAS_DB:
                        res, msg = calcular_previsao(mat, st.session_state.aluno['notas'], st.session_state.aluno.get('mga', 0.0))
                        prob = res['probabilidade']
                        cor_emoji = "🟢" if prob >= 60 else "🟡" if prob >= 45 else "🔴"
                        
                        with st.expander(f"{cor_emoji} {mat} (Probabilidade: {prob:.1f}%)"):
                            st.write(f"**Nota Prevista:** {res['nota_prevista']:.1f}")
                            st.write(f"**Dificuldade:** {res['dificuldade']}/10")
                            for det in res["detalhes"]:
                                st.write(det)
                    else:
                        st.warning(f"**{mat}:** Disciplina não mapeada na base de dados do VETERANO.")

        with aba_semestre:
            st.write("Aqui o sistema projeta todas as matérias que faltam para você concluir o curso, divididas por semestre.")
            if st.button("🎯 Avaliar Minha Grade Restante", type="primary"):
                grade_alvo = descobrir_grade_restante(st.session_state.aluno['status'])
                
                if not grade_alvo:
                    st.success("Você já concluiu ou está cursando todas as disciplinas! Parabéns!")
                else:
                    st.markdown("### 📋 Grade Sugerida até o Final do Curso:")
                    
                    # Iterar pelos períodos na ordem correta
                    for periodo in sorted(grade_alvo.keys()):
                        st.subheader(f"{periodo}º Período")
                        for mat in grade_alvo[periodo]:
                            res, msg = calcular_previsao(mat, st.session_state.aluno['notas'], st.session_state.aluno.get('mga', 0.0))
                            prob = res['probabilidade']
                            cor_emoji = "🟢" if prob >= 60 else "🟡" if prob >= 45 else "🔴"
                            
                            with st.expander(f"{cor_emoji} {mat} (Probabilidade: {prob:.1f}%)"):
                                st.write(f"**Nota Prevista:** {res['nota_prevista']:.1f}")
                                st.write(f"**Dificuldade:** {res['dificuldade']}/10")
                                for det in res["detalhes"]:
                                    st.write(det)
                                    
        with aba_historico:
            st.write("Aqui estão todas as matérias que você cursou, separadas pelo período letivo em que ocorreram.")
            if 'semestres' in st.session_state.aluno and st.session_state.aluno['semestres']:
                for sem in sorted(st.session_state.aluno['semestres'].keys()):
                    with st.expander(f"📅 Semestre {sem}", expanded=False):
                        df_sem = pd.DataFrame(st.session_state.aluno['semestres'][sem])
                        st.dataframe(df_sem, hide_index=True, use_container_width=True)
            else:
                st.warning("Não foi possível extrair a divisão de semestres do seu histórico.")
    else:
        st.info("Faça o upload do seu histórico acadêmico para iniciarmos.")
