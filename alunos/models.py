from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models


class Plano(models.Model):
    nome = models.CharField("nome", max_length=50, unique=True)
    duracao_meses = models.PositiveSmallIntegerField(
        "duração em meses", validators=[MinValueValidator(1)]
    )
    valor_mensal = models.DecimalField(
        "valor mensal",
        max_digits=8,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    ativo = models.BooleanField("ativo", default=True)

    class Meta:
        verbose_name = "plano"
        verbose_name_plural = "planos"
        ordering = ["nome"]

    def __str__(self):
        return self.nome


class Instrutor(models.Model):
    nome = models.CharField("nome", max_length=100)
    cref = models.CharField("CREF", max_length=20, unique=True)
    especialidade = models.CharField("especialidade", max_length=100)
    ativo = models.BooleanField("ativo", default=True)

    class Meta:
        verbose_name = "instrutor"
        verbose_name_plural = "instrutores"
        ordering = ["nome"]

    def __str__(self):
        return f"{self.nome} (CREF {self.cref})"


class Aluno(models.Model):
    nome = models.CharField("nome", max_length=100)
    cpf = models.CharField("CPF", max_length=11, unique=True)
    data_nascimento = models.DateField("data de nascimento")
    plano = models.ForeignKey(
        Plano,
        on_delete=models.PROTECT,
        related_name="alunos",
        verbose_name="plano",
    )
    # Opcional: não faz parte dos campos exigidos no enunciado do Grupo 04.
    valor_mensalidade = models.DecimalField(
        "valor da mensalidade", max_digits=8, decimal_places=2, null=True, blank=True
    )
    ativo = models.BooleanField("ativo", default=True)
    data_matricula = models.DateTimeField("data da matrícula", auto_now_add=True)

    class Meta:
        verbose_name = "aluno"
        verbose_name_plural = "alunos"
        ordering = ["nome"]

    def __str__(self):
        return f"{self.nome} ({self.plano})"


class Treino(models.Model):
    aluno = models.ForeignKey(
        Aluno,
        on_delete=models.CASCADE,
        related_name="treinos",
        verbose_name="aluno",
    )
    instrutor = models.ForeignKey(
        Instrutor,
        on_delete=models.PROTECT,
        related_name="treinos",
        verbose_name="instrutor",
    )
    nome = models.CharField("nome", max_length=100)
    objetivo = models.CharField("objetivo", max_length=200)
    dias_semana = models.CharField("dias da semana", max_length=100)
    criado_em = models.DateTimeField("criado em", auto_now_add=True)

    class Meta:
        verbose_name = "treino"
        verbose_name_plural = "treinos"
        ordering = ["-criado_em"]

    def __str__(self):
        return f"{self.nome} - {self.aluno.nome}"
