from datetime import timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from core.models import Aluno, Matricula, Recurso, Treinamento, Turma

DOMINIO = 'demo.stratasec.example'

ADMIN = ('admin', 'Administrador Demo', '(11) 90000-0000')

ALUNOS = [
    ('ana.souza', 'Ana Souza', '(11) 91111-1111'),
    ('bruno.lima', 'Bruno Lima', '(21) 92222-2222'),
    ('carla.menezes', 'Carla Menezes', '(31) 93333-3333'),
]

TREINAMENTOS = {
    'fundamentos': (
        'Fundamentos de Segurança da Informação',
        'Conceitos essenciais de segurança: princípios, ameaças comuns e boas práticas.',
    ),
    'pentest': (
        'Introdução a Testes de Invasão',
        'Visão geral de metodologia, reconhecimento e relatórios de testes de invasão.',
    ),
    'incidentes': (
        'Resposta a Incidentes',
        'Preparação, detecção, contenção e recuperação em incidentes de segurança.',
    ),
}

# chave, treinamento, nome, inicio (dias a partir de hoje), conclusao (dias)
TURMAS = [
    ('fund_andamento', 'fundamentos', 'Turma 01 - Em andamento', -15, 30),
    ('fund_aguardando', 'fundamentos', 'Turma 02 - Aguardando', 20, 50),
    ('fund_finalizada', 'fundamentos', 'Turma 00 - Finalizada', -90, -30),
    ('pentest_andamento', 'pentest', 'Turma 01 - Em andamento', -7, 45),
    ('incidentes_aguardando', 'incidentes', 'Turma 01 - Aguardando', 10, 40),
]

VIDEO = 'demo/aula-demo.mp4'
GUIA = 'demo/guia-demo.pdf'
CHECKLIST = 'demo/checklist-demo.pdf'
ZIP = 'demo/material-demo.zip'

# turma, tipo, nome, descricao, arquivo, acesso_previo, rascunho
RECURSOS = [
    ('fund_andamento', 'video', 'Aula 1 - Introdução', 'Vídeo de exemplo da primeira aula.', VIDEO, False, False),
    ('fund_andamento', 'pdf', 'Guia de Estudos', 'Resumo dos principais conceitos do curso.', GUIA, False, False),
    ('fund_andamento', 'zip', 'Material Complementar', 'Arquivos de apoio para o laboratório.', ZIP, False, False),
    ('fund_andamento', 'pdf', 'Checklist de Hardening (rascunho)', 'Ainda não publicado para os alunos.', CHECKLIST, False, True),
    ('fund_aguardando', 'pdf', 'Guia de Estudos (acesso prévio)', 'Disponível antes do início da turma.', GUIA, True, False),
    ('fund_aguardando', 'video', 'Aula 1 - Introdução', 'Só libera quando a turma começar.', VIDEO, False, False),
    ('fund_finalizada', 'pdf', 'Guia de Estudos', 'Material da turma encerrada.', GUIA, False, False),
    ('pentest_andamento', 'video', 'Aula 1 - Metodologia', 'Vídeo de exemplo sobre metodologia.', VIDEO, False, False),
    ('pentest_andamento', 'pdf', 'Checklist de Hardening', 'Lista de verificação básica.', CHECKLIST, False, False),
    ('incidentes_aguardando', 'pdf', 'Guia de Estudos (acesso prévio)', 'Leitura inicial recomendada.', GUIA, True, False),
]

# aluno, turma, status
MATRICULAS = [
    ('ana.souza', 'fund_andamento', 'ativa'),
    ('ana.souza', 'fund_finalizada', 'ativa'),
    ('ana.souza', 'pentest_andamento', 'ativa'),
    ('bruno.lima', 'fund_aguardando', 'ativa'),
    ('bruno.lima', 'pentest_andamento', 'ativa'),
    ('bruno.lima', 'incidentes_aguardando', 'inativa'),
    ('carla.menezes', 'incidentes_aguardando', 'ativa'),
    ('carla.menezes', 'fund_andamento', 'ativa'),
]


class Command(BaseCommand):
    help = 'Cria (ou atualiza) os dados fictícios da demonstração. Pode ser executado várias vezes.'

    @transaction.atomic
    def handle(self, *args, **options):
        agora = timezone.now()

        def criar_usuario(login, nome, telefone, admin=False):
            email = f'{login}@{DOMINIO}'
            usuario, _ = User.objects.get_or_create(
                username=email,
                defaults={'email': email, 'is_staff': admin, 'is_superuser': admin},
            )
            usuario.email = email
            usuario.is_staff = admin
            usuario.is_superuser = admin
            usuario.set_unusable_password()
            usuario.save()
            aluno, _ = Aluno.objects.update_or_create(
                usuario=usuario, defaults={'nome': nome, 'telefone': telefone}
            )
            return aluno

        criar_usuario(*ADMIN, admin=True)
        alunos = {login: criar_usuario(login, nome, tel) for login, nome, tel in ALUNOS}

        treinamentos = {}
        for chave, (nome, descricao) in TREINAMENTOS.items():
            treinamentos[chave], _ = Treinamento.objects.update_or_create(
                nome=nome, defaults={'descricao': descricao}
            )

        turmas = {}
        for chave, treinamento, nome, inicio, fim in TURMAS:
            turmas[chave], _ = Turma.objects.update_or_create(
                treinamento=treinamentos[treinamento],
                nome=nome,
                defaults={
                    'data_inicio': agora + timedelta(days=inicio),
                    'data_conclusao': agora + timedelta(days=fim),
                    'link_acesso': 'https://example.com/sala-virtual',
                },
            )

        for turma, tipo, nome, descricao, arquivo, previo, rascunho in RECURSOS:
            Recurso.objects.update_or_create(
                turma=turmas[turma],
                nome=nome,
                defaults={
                    'tipo_recurso': tipo,
                    'descricao': descricao,
                    'arquivo': arquivo,
                    'acesso_previo': previo,
                    'rascunho': rascunho,
                },
            )

        for aluno, turma, status in MATRICULAS:
            Matricula.objects.update_or_create(
                aluno=alunos[aluno], turma=turmas[turma], defaults={'status': status}
            )

        self.stdout.write(self.style.SUCCESS('Dados de demonstração prontos.'))
        self.stdout.write(f'Administrador: admin@{DOMINIO}')
        for login, _, _ in ALUNOS:
            self.stdout.write(f'Aluno: {login}@{DOMINIO}')
