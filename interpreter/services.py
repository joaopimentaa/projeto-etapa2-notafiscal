from decimal import Decimal, InvalidOperation
from datetime import datetime
import re

from django.db import transaction
from django.utils import timezone

from .models import Pessoa, Classificacao, MovimentoContas, ParcelaContas


def limpar_texto(valor):
    if valor is None:
        return ""

    valor = str(valor).strip()

    if valor.lower() in ["não encontrado", "nao encontrado", "none", "null"]:
        return ""

    return valor


def normalizar_documento(valor):
    """
    Remove pontos, traços e barras de CPF/CNPJ.
    Exemplo: 11.111.111/0001-00 -> 11111111000100
    """
    valor = limpar_texto(valor)
    return re.sub(r"\D", "", valor)


def converter_valor_brasileiro(valor):
    """
    Converte valores no padrão brasileiro para Decimal.
    Exemplo: '3.254,07' -> Decimal('3254.07')
    """
    valor = limpar_texto(valor)

    if not valor:
        return Decimal("0.00")

    valor = valor.replace("R$", "").strip()
    valor = valor.replace(".", "").replace(",", ".")

    try:
        return Decimal(valor)
    except InvalidOperation:
        return Decimal("0.00")


def converter_data(valor):
    """
    Converte datas mais comuns para date.
    Aceita:
    - 10/05/2026
    - 2026-05-10
    Se não conseguir converter, retorna a data atual.
    """
    valor = limpar_texto(valor)

    if not valor:
        return timezone.now().date()

    formatos = ["%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y"]

    for formato in formatos:
        try:
            return datetime.strptime(valor, formato).date()
        except ValueError:
            pass

    return timezone.now().date()


def obter_ou_criar_pessoa(tipo, razao_social, cpf_cnpj="", fantasia=""):
    """
    Consulta uma pessoa pelo CPF/CNPJ quando existir.
    Se não houver documento, consulta pela razão social e tipo.
    Se não existir, cria.
    """

    razao_social = limpar_texto(razao_social)
    fantasia = limpar_texto(fantasia)
    documento_limpo = normalizar_documento(cpf_cnpj)

    pessoa = None
    existia = False

    if documento_limpo:
        pessoa = Pessoa.objects.filter(
            tipo=tipo,
            cpf_cnpj=documento_limpo,
        ).first()

    if pessoa is None and razao_social:
        pessoa = Pessoa.objects.filter(
            tipo=tipo,
            razao_social__iexact=razao_social,
        ).first()

    if pessoa:
        existia = True

        if not pessoa.ativo:
            pessoa.ativo = True
            pessoa.save(update_fields=["ativo", "atualizado_em"])

        return pessoa, existia

    pessoa = Pessoa.objects.create(
        tipo=tipo,
        razao_social=razao_social or "Não informado",
        fantasia=fantasia,
        cpf_cnpj=documento_limpo,
        ativo=True,
    )

    return pessoa, existia


def obter_ou_criar_classificacao(descricao):
    """
    Consulta a classificação da despesa.
    Se não existir, cria como tipo DESPESA.
    """

    descricao = limpar_texto(descricao).upper()

    if not descricao:
        descricao = "NÃO CLASSIFICADO"

    classificacao = Classificacao.objects.filter(
        tipo="DESPESA",
        descricao__iexact=descricao,
    ).first()

    existia = False

    if classificacao:
        existia = True

        if not classificacao.ativo:
            classificacao.ativo = True
            classificacao.save(update_fields=["ativo", "atualizado_em"])

        return classificacao, existia

    classificacao = Classificacao.objects.create(
        tipo="DESPESA",
        descricao=descricao,
        ativo=True,
    )

    return classificacao, existia


@transaction.atomic
def analisar_e_lancar_movimento(dados_extraidos):
    """
    Função principal da Etapa 2.

    Recebe os dados extraídos pelo Agent1, consulta/cria:
    - Fornecedor
    - Faturado
    - Classificação de despesa

    Depois cria:
    - MovimentoContas
    - ParcelaContas
    """

    fornecedor_dados = dados_extraidos.get("Fornecedor", {})
    faturado_dados = dados_extraidos.get("Faturado", {})

    classificacoes_extraidas = dados_extraidos.get("Classificação da DESPESA", [])
    parcelas_extraidas = dados_extraidos.get("Parcelas", [])

    fornecedor_nome = fornecedor_dados.get("Razão Social", "")
    fornecedor_fantasia = fornecedor_dados.get("Fantasia", "")
    fornecedor_cnpj = fornecedor_dados.get("CNPJ", "")

    faturado_nome = faturado_dados.get("Nome Completo", "")
    faturado_documento = faturado_dados.get("CPF") or faturado_dados.get("CNPJ") or ""

    fornecedor, fornecedor_existia = obter_ou_criar_pessoa(
        tipo="CLIENTE-FORNECEDOR",
        razao_social=fornecedor_nome,
        cpf_cnpj=fornecedor_cnpj,
        fantasia=fornecedor_fantasia,
    )

    faturado, faturado_existia = obter_ou_criar_pessoa(
        tipo="FATURADO",
        razao_social=faturado_nome,
        cpf_cnpj=faturado_documento,
    )

    primeira_classificacao = "NÃO CLASSIFICADO"

    if classificacoes_extraidas and isinstance(classificacoes_extraidas, list):
        primeira = classificacoes_extraidas[0]

        if isinstance(primeira, dict):
            primeira_classificacao = primeira.get("categoria", "NÃO CLASSIFICADO")
        else:
            primeira_classificacao = str(primeira)

    classificacao, classificacao_existia = obter_ou_criar_classificacao(
        primeira_classificacao
    )

    numero_nota = limpar_texto(dados_extraidos.get("Número da Nota Fiscal"))
    data_emissao = converter_data(dados_extraidos.get("Data de Emissão"))
    descricao = limpar_texto(dados_extraidos.get("Descrição dos produtos"))
    valor_total = converter_valor_brasileiro(dados_extraidos.get("ValorTotal"))

    movimento = MovimentoContas.objects.create(
        tipo="APAGAR",
        fornecedor=fornecedor,
        faturado=faturado,
        numero_nota_fiscal=numero_nota,
        data_emissao=data_emissao,
        descricao=descricao,
        valor_total=valor_total,
        ativo=True,
    )

    movimento.classificacoes.add(classificacao)

    parcelas_criadas = []

    if parcelas_extraidas and isinstance(parcelas_extraidas, list):
        for index, parcela in enumerate(parcelas_extraidas, start=1):
            numero = int(parcela.get("numero", index)) if isinstance(parcela, dict) else index
            valor = converter_valor_brasileiro(parcela.get("valor", valor_total)) if isinstance(parcela, dict) else valor_total
            vencimento = converter_data(parcela.get("vencimento")) if isinstance(parcela, dict) else converter_data(
                dados_extraidos.get("Data de Vencimento")
            )

            identificacao = f"MOV-{movimento.id}-NF-{numero_nota or 'SEM-NF'}-PARCELA-{numero}"

            parcela_obj = ParcelaContas.objects.create(
                movimento=movimento,
                identificacao=identificacao,
                numero=numero,
                data_vencimento=vencimento,
                valor=valor,
                status="ABERTA",
            )

            parcelas_criadas.append(parcela_obj)

    else:
        vencimento = converter_data(dados_extraidos.get("Data de Vencimento"))
        identificacao = f"MOV-{movimento.id}-NF-{numero_nota or 'SEM-NF'}-PARCELA-1"

        parcela_obj = ParcelaContas.objects.create(
            movimento=movimento,
            identificacao=identificacao,
            numero=1,
            data_vencimento=vencimento,
            valor=valor_total,
            status="ABERTA",
        )

        parcelas_criadas.append(parcela_obj)

    resultado = {
        "fornecedor": {
            "nome": fornecedor.razao_social,
            "documento": fornecedor.cpf_cnpj,
            "existe": fornecedor_existia,
            "id": fornecedor.id,
        },
        "faturado": {
            "nome": faturado.razao_social,
            "documento": faturado.cpf_cnpj,
            "existe": faturado_existia,
            "id": faturado.id,
        },
        "despesa": {
            "descricao": classificacao.descricao,
            "existe": classificacao_existia,
            "id": classificacao.id,
        },
        "movimento": {
            "id": movimento.id,
            "tipo": movimento.tipo,
            "numero_nota_fiscal": movimento.numero_nota_fiscal,
            "valor_total": movimento.valor_total,
        },
        "parcelas": parcelas_criadas,
        "mensagem": "Registro lançado com sucesso.",
    }

    return resultado