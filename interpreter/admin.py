from django.contrib import admin
from .models import Pessoa, Classificacao, MovimentoContas, ParcelaContas


@admin.register(Pessoa)
class PessoaAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "tipo",
        "razao_social",
        "fantasia",
        "cpf_cnpj",
        "ativo",
        "criado_em",
    )
    list_filter = ("tipo", "ativo")
    search_fields = ("razao_social", "fantasia", "cpf_cnpj")
    ordering = ("razao_social",)


@admin.register(Classificacao)
class ClassificacaoAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "tipo",
        "descricao",
        "ativo",
        "criado_em",
    )
    list_filter = ("tipo", "ativo")
    search_fields = ("descricao",)
    ordering = ("descricao",)


class ParcelaContasInline(admin.TabularInline):
    model = ParcelaContas
    extra = 0


@admin.register(MovimentoContas)
class MovimentoContasAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "tipo",
        "numero_nota_fiscal",
        "fornecedor",
        "faturado",
        "valor_total",
        "ativo",
        "criado_em",
    )
    list_filter = ("tipo", "ativo", "criado_em")
    search_fields = (
        "numero_nota_fiscal",
        "fornecedor__razao_social",
        "faturado__razao_social",
    )
    filter_horizontal = ("classificacoes",)
    inlines = [ParcelaContasInline]
    ordering = ("-criado_em",)


@admin.register(ParcelaContas)
class ParcelaContasAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "identificacao",
        "movimento",
        "numero",
        "data_vencimento",
        "valor",
        "status",
        "criado_em",
    )
    list_filter = ("status", "data_vencimento")
    search_fields = ("identificacao", "movimento__numero_nota_fiscal")
    ordering = ("data_vencimento",)