from decimal import Decimal

from django.db import migrations

# texto antigo -> (nome do plano, duração em meses)
PLANOS_ANTIGOS = {
    "mensal": ("Mensal", 1),
    "trimestral": ("Trimestral", 3),
    "anual": ("Anual", 12),
}


def texto_para_fk(apps, schema_editor):
    """Cria só os planos já usados e liga cada aluno ao seu plano."""
    Aluno = apps.get_model("alunos", "Aluno")
    Plano = apps.get_model("alunos", "Plano")

    for antigo, (nome, meses) in PLANOS_ANTIGOS.items():
        alunos = Aluno.objects.filter(plano_antigo=antigo)
        if not alunos.exists():
            continue  # banco vazio: nada é criado
        plano, _ = Plano.objects.get_or_create(
            nome=nome,
            # O valor não existia no modelo antigo: ajuste depois no Admin.
            defaults={"duracao_meses": meses, "valor_mensal": Decimal("0.00")},
        )
        alunos.update(plano=plano)


def fk_para_texto(apps, schema_editor):
    """Caminho de volta, caso a migration seja desfeita."""
    Aluno = apps.get_model("alunos", "Aluno")
    for antigo, (nome, _) in PLANOS_ANTIGOS.items():
        Aluno.objects.filter(plano__nome=nome).update(plano_antigo=antigo)


class Migration(migrations.Migration):

    dependencies = [
        ("alunos", "0004_plano_instrutor_treino"),
    ]

    operations = [
        migrations.RunPython(texto_para_fk, fk_para_texto),
    ]
