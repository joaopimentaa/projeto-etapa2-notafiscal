from django.db import models


class Pessoa(models.Model):
    TIPO_CHOICES = [
        ("CLIENTE-FORNECEDOR", "Cliente/Fornecedor"),
        ("FATURADO", "Faturado"),
    ]

    tipo = models.CharField(max_length=30, choices=TIPO_CHOICES)
    razao_social = models.CharField(max_length=255)
    fantasia = models.CharField(max_length=255, blank=True, null=True)
    cpf_cnpj = models.CharField(max_length=20, blank=True, null=True)
    ativo = models.BooleanField(default=True)

    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Pessoa"
        verbose_name_plural = "Pessoas"

    def __str__(self):
        return f"{self.razao_social} ({self.tipo})"


class Classificacao(models.Model):
    TIPO_CHOICES = [
        ("DESPESA", "Despesa"),
        ("RECEITA", "Receita"),
    ]

    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES)
    descricao = models.CharField(max_length=255)
    ativo = models.BooleanField(default=True)

    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Classificação"
        verbose_name_plural = "Classificações"

    def __str__(self):
        return f"{self.descricao} ({self.tipo})"


class MovimentoContas(models.Model):
    TIPO_CHOICES = [
        ("APAGAR", "A pagar"),
        ("ARECEBER", "A receber"),
    ]

    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES)
    fornecedor = models.ForeignKey(
        Pessoa,
        on_delete=models.PROTECT,
        related_name="movimentos_como_fornecedor",
    )
    faturado = models.ForeignKey(
        Pessoa,
        on_delete=models.PROTECT,
        related_name="movimentos_como_faturado",
    )
    classificacoes = models.ManyToManyField(Classificacao)

    numero_nota_fiscal = models.CharField(max_length=80, blank=True, null=True)
    data_emissao = models.DateField(blank=True, null=True)
    descricao = models.TextField(blank=True, null=True)
    valor_total = models.DecimalField(max_digits=12, decimal_places=2)

    ativo = models.BooleanField(default=True)

    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Movimento de Conta"
        verbose_name_plural = "Movimentos de Contas"

    def __str__(self):
        return f"{self.tipo} - NF {self.numero_nota_fiscal or 'Sem NF'} - R$ {self.valor_total}"


class ParcelaContas(models.Model):
    STATUS_CHOICES = [
        ("ABERTA", "Aberta"),
        ("PAGA", "Paga"),
        ("CANCELADA", "Cancelada"),
    ]

    movimento = models.ForeignKey(
        MovimentoContas,
        on_delete=models.CASCADE,
        related_name="parcelas",
    )
    identificacao = models.CharField(max_length=100, unique=True)
    numero = models.PositiveIntegerField(default=1)
    data_vencimento = models.DateField()
    valor = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="ABERTA")

    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Parcela de Conta"
        verbose_name_plural = "Parcelas de Contas"

    def __str__(self):
        return f"{self.identificacao} - R$ {self.valor} - {self.status}"