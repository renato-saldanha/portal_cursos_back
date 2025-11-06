from django.contrib import admin
from .models import Treinamento, Turma, Aluno, Matricula, Recurso, CodigoVerificacao

@admin.register(Treinamento)
class TreinamentoAdmin(admin.ModelAdmin):
    list_display = ['nome', 'data_criacao']
    search_fields = ['nome', 'descricao']
    list_filter = ['data_criacao']
    
@admin.register(Turma)
class TurmaAdmin(admin.ModelAdmin):
    list_display = ['nome', 'treinamento', 'data_inicio', 'data_conclusao', 'is_ativo']
    list_filter = ['treinamento', 'data_inicio']
    search_fields = ['nome', 'treinamento__nome']
    
@admin.register(Aluno)
class AlunoAdmin(admin.ModelAdmin):
    list_display = ['nome', 'usuario', 'telefone']
    search_fields = ['nome', 'usuario__email']
    
@admin.register(Matricula)
class MatriculaAdmin(admin.ModelAdmin):
    list_display = ['aluno', 'turma', 'status', 'data_matricula']
    list_filter = ['status', 'data_matricula']
    search_fields = ['aluno__nome', 'turma__nome']
    
@admin.register(Recurso)
class RecursoAdmin(admin.ModelAdmin):
    list_display = ['nome', 'turma', 'tipo_recurso', 'acesso_previo', 'rascunho']
    list_filter = ['tipo_recurso', 'acesso_previo', 'rascunho', 'turma']
    search_fields = ['nome', 'descricao']

@admin.register(CodigoVerificacao)
class CodigoVerificacaoAdmin(admin.ModelAdmin):
    list_display = ['email', 'codigo', 'usado', 'tentativas', 'criado_em', 'expira_em']
    list_filter = ['usado', 'criado_em', 'expira_em']
    search_fields = ['email', 'codigo']
    readonly_fields = ['criado_em', 'usado_em']
    ordering = ['-criado_em']
    
    def has_add_permission(self, request):
        # Não permitir adicionar códigos manualmente (são gerados automaticamente)
        return False