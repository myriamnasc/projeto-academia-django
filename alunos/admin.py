from django.contrib import admin

from .models import Aluno


@admin.register(Aluno)
class AlunoAdmin(admin.ModelAdmin):
    list_display = (
        "id", "nome", "cpf", "plano", "valor_mensalidade", "ativo", "data_matricula"
    )
    list_filter = ("plano", "ativo")
    search_fields = ("nome", "cpf")
    readonly_fields = ("data_matricula",)
