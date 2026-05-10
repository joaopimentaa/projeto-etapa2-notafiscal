import json
import re
import PyPDF2
import google.generativeai as genai
from django.conf import settings


class Agent1:
    """Agente responsável pela extração de dados de PDFs."""

    def __init__(self):
        """Inicializa o agente com as configurações do Gemini."""

        if not settings.GEMINI_API_KEY:
            raise ValueError(
                "GEMINI_API_KEY não encontrada. Verifique se ela foi configurada corretamente no arquivo .env."
            )

        genai.configure(api_key=settings.GEMINI_API_KEY)
        self.model = genai.GenerativeModel("gemini-2.5-flash")

    def validar_dados_extraidos(self, dados):
        """Valida e sanitiza os dados extraídos da IA."""
        dados_validados = {}

        # 1. Fornecedor
        fornecedor = dados.get("Fornecedor") or {}

        dados_validados["Fornecedor"] = {
            "Razão Social": str(fornecedor.get("Razão Social", "Não encontrado")).strip(),
            "Fantasia": str(fornecedor.get("Fantasia", "Não encontrado")).strip(),
            "CNPJ": str(fornecedor.get("CNPJ", "Não encontrado")).strip(),
        }

        # 2. Faturado
        faturado = dados.get("Faturado") or {}

        nome_bruto = str(faturado.get("Nome Completo", "Não encontrado")).strip()

        dados_validados["Faturado"] = {
            "Nome Completo": nome_bruto,
            "CPF": str(faturado.get("CPF", "Não encontrado")).strip(),
            "CNPJ": str(faturado.get("CNPJ", "Não encontrado")).strip(),
        }

        # 3. Demais campos
        def _get_str(campo):
            valor = dados.get(campo)
            return str(valor).strip() if valor else "Não encontrado"

        dados_validados["Número da Nota Fiscal"] = _get_str("Número da Nota Fiscal")
        dados_validados["Data de Emissão"] = _get_str("Data de Emissão")
        dados_validados["Descrição dos produtos"] = _get_str("Descrição dos produtos")
        dados_validados["Quantidade de Parcelas"] = _get_str("Quantidade de Parcelas")
        dados_validados["Data de Vencimento"] = _get_str("Data de Vencimento")
        dados_validados["ValorTotal"] = _get_str("ValorTotal")

        # 4. Classificação da DESPESA
        classificacao = dados.get("Classificação da DESPESA") or []

        classificacoes_prontas = []

        if isinstance(classificacao, list):
            for item in classificacao:
                if isinstance(item, dict):
                    classificacoes_prontas.append(
                        {
                            "categoria": str(item.get("categoria", "Não Classificado")).strip(),
                            "termos_utilizados": [
                                str(termo).strip()
                                for termo in item.get("termos_utilizados", [])
                            ],
                        }
                    )
                else:
                    classificacoes_prontas.append(
                        {
                            "categoria": str(item).strip(),
                            "termos_utilizados": [],
                        }
                    )

        elif isinstance(classificacao, str) and classificacao.strip():
            classificacoes_prontas.append(
                {
                    "categoria": classificacao.strip(),
                    "termos_utilizados": [],
                }
            )

        else:
            classificacoes_prontas.append(
                {
                    "categoria": "Não Classificado",
                    "termos_utilizados": [],
                }
            )

        dados_validados["Classificação da DESPESA"] = classificacoes_prontas

        # 5. Parcelas
        parcelas = dados.get("Parcelas")

        if isinstance(parcelas, list):
            dados_validados["Parcelas"] = parcelas
        else:
            dados_validados["Parcelas"] = []

        return dados_validados

    def processar_resposta_ia(self, response_text):
        """Processa a resposta da IA com validação completa."""

        try:
            dados = json.loads(response_text)
            return self.validar_dados_extraidos(dados)

        except json.JSONDecodeError:
            json_match = re.search(r"\{.*\}", response_text, re.DOTALL)

            if json_match:
                try:
                    dados = json.loads(json_match.group(0))
                    return self.validar_dados_extraidos(dados)

                except json.JSONDecodeError:
                    pass

        return {
            "Fornecedor": {
                "Razão Social": "Não encontrado",
                "Fantasia": "Não encontrado",
                "CNPJ": "Não encontrado",
            },
            "Faturado": {
                "Nome Completo": "Não encontrado",
                "CPF": "Não encontrado",
                "CNPJ": "Não encontrado",
            },
            "Número da Nota Fiscal": "Não encontrado",
            "Data de Emissão": "Não encontrado",
            "Descrição dos produtos": "Não encontrado",
            "Quantidade de Parcelas": "0",
            "Data de Vencimento": "Não encontrado",
            "ValorTotal": "0",
            "Classificação da DESPESA": [
                {
                    "categoria": "Não Classificado",
                    "termos_utilizados": [],
                }
            ],
            "Parcelas": [],
        }

    def extract_pdf_data(self, pdf_file):
        """Extrai dados de PDF usando o Agent1."""

        try:
            pdf_file.seek(0)
            pdf_reader = PyPDF2.PdfReader(pdf_file)

            texto = ""

            for pagina in pdf_reader.pages:
                texto += pagina.extract_text() or ""

            if not texto.strip():
                return {
                    "success": False,
                    "error": "Não foi possível extrair texto do PDF.",
                }

            prompt = f"""
Você é um sistema de IA avançado projetado para extrair informações de notas fiscais.

Por favor, extraia as seguintes informações do texto fornecido e retorne-as EXCLUSIVAMENTE em formato JSON:

{{
  "Fornecedor": {{
    "Razão Social": "",
    "Fantasia": "",
    "CNPJ": ""
  }},
  "Faturado": {{
    "Nome Completo": "Extraia o conteúdo do campo 'Nome/Razão Social' do destinatário",
    "CPF": "",
    "CNPJ": ""
  }},
  "Número da Nota Fiscal": "Extraia como TEXTO LITERAL, mantendo todos os zeros à esquerda (ex: '000.089.123')",
  "Data de Emissão": "",
  "Descrição dos produtos": "Faça um resumo ou lista dos itens",
  "Quantidade de Parcelas": "1",
  "Data de Vencimento": "",
  "ValorTotal": "",
  "Classificação da DESPESA": [
    {{
      "categoria": "",
      "termos_utilizados": [""]
    }}
  ],
  "Parcelas": [
    {{
      "numero": "1",
      "valor": "",
      "vencimento": ""
    }}
  ]
}}

REGRAS DE EXTRAÇÃO:

- Faturado: O nome do faturado está localizado obrigatoriamente no campo 'Nome/Razão Social' do destinatário.
- Faturado: Ignore informações de endereço como Rua, Avenida, Bairro, CEP ou Município.
- Faturado: Preencha o campo com a string exata e integral da Razão Social/Nome.
- Faturado: É proibido cortar ou resumir a string.
- Faturado: Se o nome contiver traços, setores ou sufixos, copie rigorosamente do mesmo jeito.
- Faturado: Remova apenas siglas intrusas do PDF caso venham coladas na frente, como 'ANTT'.
- Data de Vencimento: Se não localizar, retorne a mesma data de emissão.
- Descrição dos Produtos: Não será necessário criar uma entidade PRODUTOS.
- Quantidade de Parcelas: Neste momento vamos trabalhar com uma parcela, porém com estrutura para receber mais de uma parcela.
- Classificação: Neste momento vamos trabalhar com uma classificação de DESPESA por registro, porém com estrutura para receber mais de uma classificação.
- Valores Monetários: Todo valor deve ser formatado exclusivamente no padrão brasileiro, com ponto de milhar e vírgula de centavos. Exemplo: '3.254,07'.
- Número da Nota Fiscal: Extraia como texto literal.
- Número da Nota Fiscal: Mantenha todos os zeros à esquerda.
- Número da Nota Fiscal: Não converta para número inteiro.
- Número da Nota Fiscal: Caso o PyPDF grude a Série com o Número, remova a Série e mantenha apenas o número da nota.
- Número da Nota Fiscal: Exemplo: se vier '25SÉRIE000693983', retorne apenas '000693983'.

CLASSIFICAÇÃO DA DESPESA:

Classifique a Nota Fiscal em uma das categorias abaixo:

- INSUMOS AGRÍCOLAS: Sementes; Fertilizantes; Defensivos Agrícolas; Corretivos.
- MANUTENÇÃO E OPERAÇÃO: Combustíveis e Lubrificantes; Peças; Parafusos; Componentes Mecânicos; Manutenção de Máquinas e Equipamentos; Pneus; Filtros; Correias; Ferramentas e Utensílios.
- RECURSOS HUMANOS: Mão de Obra Temporária; Salários e Encargos.
- SERVIÇOS OPERACIONAIS: Frete e Transporte; Colheita Terceirizada; Secagem e Armazenagem; Pulverização e Aplicação.
- INFRAESTRUTURA E UTILIDADES: Energia Elétrica; Arrendamento de Terras; Construções e Reformas; Materiais de Construção.
- ADMINISTRATIVAS: Honorários Contábeis, Advocatícios e Agronômicos; Despesas Bancárias; Despesas Financeiras; Despesas Diversas; Consumo geral; Limpeza; Alimentação; Eventos.
- SEGUROS E PROTEÇÃO: Seguro Agrícola; Seguro de Ativos; Seguro de Máquinas; Seguro de Veículos; Seguro Prestamista.
- IMPOSTOS E TAXAS: ITR; IPTU; IPVA; INCRA-CCIR.
- INVESTIMENTOS: Aquisição de Máquinas e Implementos; Aquisição de Veículos; Aquisição de Imóveis; Infraestrutura Rural.

CRITÉRIOS:

- Não desista da classificação.
- Se os produtos não forem estritamente agrícolas, utilize a lógica de uso no ambiente rural.
- Itens de consumo geral, limpeza, alimentação ou eventos/festas devem ser classificados como "ADMINISTRATIVAS".
- Ferramentas pequenas ou itens de manutenção predial devem ir para "MANUTENÇÃO E OPERAÇÃO".
- Se encontrar itens como 'Balão' ou 'Bala de coco', classifique como "ADMINISTRATIVAS".
- A categoria "Não Classificado" só deve ser usada se o texto for completamente ilegível.

TEXTO DO PDF:

{texto}
"""

            response = self.model.generate_content(prompt)

            dados_extraidos = self.processar_resposta_ia(response.text)

            return {
                "success": True,
                "dados_extraidos": dados_extraidos,
            }

        except Exception as e:
            erro_str = str(e)

            if "429" in erro_str or "Quota exceeded" in erro_str:
                return {
                    "success": False,
                    "error": "Limite de requisições da IA atingido. O plano gratuito do Gemini permite poucas requisições por minuto. Aguarde cerca de 1 minuto e tente novamente.",
                }

            return {
                "success": False,
                "error": f"Erro durante extração: {erro_str}",
            }