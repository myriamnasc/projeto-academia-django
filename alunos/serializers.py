import re

from django.utils import timezone
from rest_framework import serializers

from .models import Aluno

FORMATO_CPF = re.compile(r"\d{11}|\d{3}\.\d{3}\.\d{3}-\d{2}")
IDADE_MINIMA = 14


def calcular_idade(nascimento, hoje):
    """Idade em anos completos na data 'hoje'."""
    fez_aniversario = (hoje.month, hoje.day) >= (nascimento.month, nascimento.day)
    return hoje.year - nascimento.year - (0 if fez_aniversario else 1)


def cpf_valido(cpf: str) -> bool:
    """Valida um CPF (apenas dígitos) conferindo os dois dígitos verificadores."""
    if len(cpf) != 11 or not cpf.isdigit():
        return False
    # CPFs com todos os dígitos iguais (ex.: 111.111.111-11) são inválidos.
    if cpf == cpf[0] * 11:
        return False
    for posicao in (9, 10):
        soma = sum(int(cpf[i]) * (posicao + 1 - i) for i in range(posicao))
        digito = (soma * 10) % 11
        if digito == 10:
            digito = 0
        if digito != int(cpf[posicao]):
            return False
    return True


class AlunoSerializer(serializers.ModelSerializer):
    plano_display = serializers.CharField(source="get_plano_display", read_only=True)

    class Meta:
        model = Aluno
        fields = [
            "id",
            "nome",
            "cpf",
            "data_nascimento",
            "plano",
            "plano_display",
            "valor_mensalidade",
            "ativo",
            "data_matricula",
        ]
        # plano_display já é declarado acima com read_only=True.
        read_only_fields = ["id", "data_matricula"]
        extra_kwargs = {
            # A unicidade do CPF é verificada em validate_cpf, com mensagem própria.
            "cpf": {
                "validators": [],
                "max_length": 14,  # aceita CPF formatado (000.000.000-00)
                "error_messages": {
                    "required": "O CPF é obrigatório.",
                    "blank": "O CPF não pode ficar em branco.",
                    "max_length": "O CPF deve ter no máximo 14 caracteres.",
                },
            },
            "nome": {
                "error_messages": {
                    "required": "O nome é obrigatório.",
                    "blank": "O nome não pode ficar em branco.",
                    "max_length": "O nome deve ter no máximo 100 caracteres.",
                }
            },
            "data_nascimento": {
                "error_messages": {
                    "required": "A data de nascimento é obrigatória.",
                    "invalid": "Data de nascimento inválida. Use o formato AAAA-MM-DD.",
                }
            },
            "plano": {
                "error_messages": {
                    "invalid_choice": "Plano inválido. Opções: mensal, trimestral ou anual.",
                }
            },
            "valor_mensalidade": {
                # Opcional: pode ser omitido ou enviado como null; se informado, é validado.
                "required": False,
                "allow_null": True,
                "error_messages": {
                    "invalid": "Informe um número válido para o valor da mensalidade.",
                    "max_digits": "O valor da mensalidade deve ter no máximo 8 dígitos.",
                    "max_decimal_places": "O valor da mensalidade deve ter no máximo 2 casas decimais.",
                    "max_whole_digits": "O valor da mensalidade deve ter no máximo 6 dígitos antes da vírgula.",
                }
            },
        }

    def validate_nome(self, value):
        nome = value.strip()
        if len(nome) < 3:
            raise serializers.ValidationError("O nome deve ter pelo menos 3 caracteres.")
        return nome

    def validate_cpf(self, value):
        # Aceita apenas "00000000000" ou "000.000.000-00" (sem letras ou outros símbolos).
        if not FORMATO_CPF.fullmatch(value.strip()):
            raise serializers.ValidationError(
                "CPF em formato inválido. Use 11 dígitos ou o formato 000.000.000-00."
            )
        cpf = re.sub(r"\D", "", value)
        if not cpf_valido(cpf):
            raise serializers.ValidationError("CPF inválido. Verifique os dígitos informados.")

        duplicados = Aluno.objects.filter(cpf=cpf)
        if self.instance is not None:
            duplicados = duplicados.exclude(pk=self.instance.pk)
        if duplicados.exists():
            raise serializers.ValidationError("Já existe um aluno cadastrado com este CPF.")
        return cpf

    def validate_valor_mensalidade(self, value):
        if value is None:
            return value
        if value <= 0:
            raise serializers.ValidationError(
                "O valor da mensalidade deve ser maior que zero."
            )
        return value

    def validate_data_nascimento(self, value):
        hoje = timezone.localdate()
        if value > hoje:
            raise serializers.ValidationError("A data de nascimento não pode estar no futuro.")
        if calcular_idade(value, hoje) < IDADE_MINIMA:
            raise serializers.ValidationError(
                f"O aluno deve ter pelo menos {IDADE_MINIMA} anos."
            )
        return value
