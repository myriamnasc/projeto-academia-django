from django.db import models


class Aluno(models.Model):
    class Plano(models.TextChoices):
        MENSAL = "mensal", "Mensal"
        TRIMESTRAL = "trimestral", "Trimestral"
        ANUAL = "anual", "Anual"

    nome = models.CharField("nome", max_length=100)
    cpf = models.CharField("CPF", max_length=11, unique=True)
    data_nascimento = models.DateField("data de nascimento")
    plano = models.CharField(
        "plano",
        max_length=10,
        choices=Plano.choices,
        default=Plano.MENSAL,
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
        return f"{self.nome} ({self.get_plano_display()})"
