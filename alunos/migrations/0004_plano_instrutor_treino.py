import django.core.validators
import django.db.models.deletion
from decimal import Decimal
from django.db import migrations, models


class Migration(migrations.Migration):
    """Cria as 3 novas tabelas e prepara a troca do campo Aluno.plano."""

    dependencies = [
        ('alunos', '0003_alter_aluno_valor_mensalidade'),
    ]

    operations = [
        migrations.CreateModel(
            name='Plano',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('nome', models.CharField(max_length=50, unique=True, verbose_name='nome')),
                ('duracao_meses', models.PositiveSmallIntegerField(validators=[django.core.validators.MinValueValidator(1)], verbose_name='duração em meses')),
                ('valor_mensal', models.DecimalField(decimal_places=2, max_digits=8, validators=[django.core.validators.MinValueValidator(Decimal('0.01'))], verbose_name='valor mensal')),
                ('ativo', models.BooleanField(default=True, verbose_name='ativo')),
            ],
            options={
                'verbose_name': 'plano',
                'verbose_name_plural': 'planos',
                'ordering': ['nome'],
            },
        ),
        migrations.CreateModel(
            name='Instrutor',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('nome', models.CharField(max_length=100, verbose_name='nome')),
                ('cref', models.CharField(max_length=20, unique=True, verbose_name='CREF')),
                ('especialidade', models.CharField(max_length=100, verbose_name='especialidade')),
                ('ativo', models.BooleanField(default=True, verbose_name='ativo')),
            ],
            options={
                'verbose_name': 'instrutor',
                'verbose_name_plural': 'instrutores',
                'ordering': ['nome'],
            },
        ),
        # O texto antigo é guardado com outro nome para ser convertido na 0005.
        migrations.RenameField(
            model_name='aluno',
            old_name='plano',
            new_name='plano_antigo',
        ),
        # Começa aceitando NULL porque os alunos existentes ainda não têm FK.
        migrations.AddField(
            model_name='aluno',
            name='plano',
            field=models.ForeignKey(null=True, on_delete=django.db.models.deletion.PROTECT, related_name='alunos', to='alunos.plano', verbose_name='plano'),
        ),
        migrations.CreateModel(
            name='Treino',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('nome', models.CharField(max_length=100, verbose_name='nome')),
                ('objetivo', models.CharField(max_length=200, verbose_name='objetivo')),
                ('dias_semana', models.CharField(max_length=100, verbose_name='dias da semana')),
                ('criado_em', models.DateTimeField(auto_now_add=True, verbose_name='criado em')),
                ('aluno', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='treinos', to='alunos.aluno', verbose_name='aluno')),
                ('instrutor', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='treinos', to='alunos.instrutor', verbose_name='instrutor')),
            ],
            options={
                'verbose_name': 'treino',
                'verbose_name_plural': 'treinos',
                'ordering': ['-criado_em'],
            },
        ),
    ]
