import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('alunos', '0005_converter_planos'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='aluno',
            name='plano_antigo',
        ),
        migrations.AlterField(
            model_name='aluno',
            name='plano',
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='alunos', to='alunos.plano', verbose_name='plano'),
        ),
    ]
