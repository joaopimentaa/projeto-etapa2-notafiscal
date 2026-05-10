from django.shortcuts import render

# Agent1 é responsável pela Etapa 1:
# extrair os dados principais do PDF usando o Gemini.
from .agents.agent1.agent_extracaodados import Agent1

# Service responsável pela Etapa 2:
# consultar/criar registros no banco e lançar o movimento financeiro.
from .services import analisar_e_lancar_movimento


def interpretar_pdf(request):
    """
    View principal do sistema.

    Fluxo geral:
    1. Recebe o PDF enviado pelo usuário.
    2. Usa o Agent1 para extrair os dados do PDF.
    3. Usa o service da Etapa 2 para consultar/criar registros no banco.
    4. Cria MovimentoContas e ParcelaContas.
    5. Retorna os resultados para o template.
    """

    # Contexto inicial enviado para o HTML.
    # Esses valores começam vazios e são preenchidos após o envio do PDF.
    contexto = {
        "dados_extraidos": None,
        "resultado_etapa_2": None,
        "erro": None,
    }

    # Só processa o PDF quando o formulário for enviado via POST.
    if request.method == "POST":

        # Busca o arquivo enviado no input do formulário.
        # O nome "pdf_file" precisa ser o mesmo usado no HTML.
        pdf_file = request.FILES.get("pdf_file")

        # Validação simples: se nenhum arquivo foi enviado, mostra erro na tela.
        if not pdf_file:
            contexto["erro"] = "Nenhum arquivo PDF foi enviado."
            return render(request, "interpreter/extrair_dados.html", contexto)

        try:
            # =========================
            # ETAPA 1 - EXTRAÇÃO
            # =========================

            # Cria uma instância do agente de extração.
            agent = Agent1()

            # Envia o PDF para o agente extrair os dados estruturados.
            resultado_extracao = agent.extract_pdf_data(pdf_file)

            # Se a extração falhar, mostra o erro retornado pelo agente.
            if not resultado_extracao.get("success"):
                contexto["erro"] = resultado_extracao.get(
                    "error",
                    "Erro desconhecido durante a extração dos dados.",
                )
                return render(request, "interpreter/extrair_dados.html", contexto)

            # Dados extraídos pelo Gemini/Agent1.
            dados_extraidos = resultado_extracao.get("dados_extraidos")

            # =========================
            # ETAPA 2 - ANÁLISE E LANÇAMENTO
            # =========================

            # Aqui acontece a parte principal da Etapa 2:
            # - consulta se fornecedor existe;
            # - consulta se faturado existe;
            # - consulta se despesa existe;
            # - cria o que não existir;
            # - cria MovimentoContas;
            # - cria ParcelaContas.
            resultado_etapa_2 = analisar_e_lancar_movimento(dados_extraidos)

            # Envia para o template os dados extraídos e o resultado da Etapa 2.
            contexto["dados_extraidos"] = dados_extraidos
            contexto["resultado_etapa_2"] = resultado_etapa_2

        except Exception as erro:
            # Qualquer erro inesperado será exibido de forma amigável na tela.
            contexto["erro"] = f"Erro ao processar o PDF: {erro}"

    # Renderiza a tela inicial ou a tela com os resultados.
    return render(request, "interpreter/extrair_dados.html", contexto)