from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import views, views_validacao

router = DefaultRouter()
router.register(r'treinamentos', views.TreinamentoViewSet)
router.register(r'turmas', views.TurmaViewSet)
router.register(r'alunos', views.AlunoViewSet)
router.register(r'matriculas', views.MatriculaViewSet)
router.register(r'recursos', views.RecursoViewSet)

urlpatterns = [
    path('', include(router.urls)),
    
    path('auth/enviar-codigo/', views_validacao.enviar_codigo_verificacao, name='enviar_codigo'),
    path('auth/verificar-codigo/', views_validacao.verificar_codigo, name='verificar_codigo'),
    path('auth/reenviar-codigo/', views_validacao.reenviar_codigo, name='reenviar_codigo'),
    
    path('auth/validar-email/', views_validacao.validar_email, name='validar_email'),
    
    path('auth/admin/<str:email>/', views_validacao.is_administrador, name='is_administrador'),
    
    path('auth/usuario/<str:email>/', views_validacao.get_usuario_logado, name='get_usuario_logado'),
    
    path('upload/', views.upload_arquivo, name='upload_arquivo'),
    
    path('aluno/treinamentos/', views.treinamentos_aluno, name='treinamentos_aluno'),
    
    path('recursos/<int:recurso_id>/download/', views.download_recurso, name='download_recurso'),
]