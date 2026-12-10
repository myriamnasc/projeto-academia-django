from django.contrib import admin

from .models import Aluno, Instrutor, Plano, Treino


@admin.register(Aluno)
class AlunoAdmin(admin.ModelAdmin):
    list_display = (
        "id", "nome", "cpf", "plano", "valor_mensalidade", "ativo", "data_matricula"
    )
    list_filter = ("plano", "ativo")
    search_fields = ("nome", "cpf")
    readonly_fields = ("data_matricula",)
    list_select_related = ("plano",)


@admin.register(Plano)
class PlanoAdmin(admin.ModelAdmin):
    list_display = ("id", "nome", "duracao_meses", "valor_mensal", "ativo")
    list_filter = ("ativo", "duracao_meses")
    search_fields = ("nome",)


@admin.register(Instrutor)
class InstrutorAdmin(admin.ModelAdmin):
    list_display = ("id", "nome", "cref", "especialidade", "ativo")
    list_filter = ("ativo", "especialidade")
    search_fields = ("nome", "cref", "especialidade")


@admin.register(Treino)
class TreinoAdmin(admin.ModelAdmin):
    list_display = ("id", "nome", "aluno", "instrutor", "dias_semana", "criado_em")
    list_filter = ("instrutor", "criado_em")
    search_fields = ("nome", "objetivo", "aluno__nome", "instrutor__nome")
    readonly_fields = ("criado_em",)
    # Busca aluno, plano do aluno e instrutor na mesma consulta.
    list_select_related = ("aluno__plano", "instrutor")
