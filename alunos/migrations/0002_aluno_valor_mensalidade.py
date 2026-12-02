from decimal import Decimal

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('alunos', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='aluno',
            name='valor_mensalidade',
            # Valor provisório apenas para linhas já existentes; o campo continua obrigatório.
            field=models.DecimalField(decimal_places=2, default=Decimal('0.00'), max_digits=8, verbose_name='valor da mensalidade'),
            preserve_default=False,
        ),
    ]
