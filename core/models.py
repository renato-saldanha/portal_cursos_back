from django.db import models
from django.contrib.auth.models import User
from django.core.validators import FileExtensionValidator
from django.utils import timezone
import random
import string

class Treinamento(models.Model): 
    nome = models.CharField(max_length=200, verbose_name="Nome do Treinamento")
    descricao = models.TextField(verbose_name="Descrição")
    data_criacao = models.DateTimeField(auto_now_add=True, verbose_name="Criado em")
    data_atualizacao = models.DateTimeField(auto_now=True, verbose_name="Atualizado em")    
    
    class Meta:
        verbose_name = "Treinamento"
        verbose_name_plural = "Treinamentos"
        ordering = ["-data_criacao"]
        
    def __str__(self):
        return self.nome
    
class Turma(models.Model): 
    treinamento = models.ForeignKey(
        Treinamento, 
        on_delete=models.CASCADE,
        related_name="turmas",
        verbose_name="Treinamento"
    )    
    nome = models.CharField(max_length=200, verbose_name="Nome da Turma")
    data_inicio = models.DateTimeField(verbose_name="Data de Início")
    data_conclusao = models.DateTimeField(verbose_name="Data de Conclusão")
    link_acesso = models.URLField(
        blank=True,
        null=True,
        verbose_name="Link de Acesso"
    )
    data_criacao = models.DateTimeField(auto_now_add=True, verbose_name="Criado em")
    data_atualizacao = models.DateTimeField(auto_now=True, verbose_name="Atualizado em")    
    
    class Meta:
        verbose_name = "Turma"
        verbose_name_plural = "Turmas"
        ordering = ["-data_criacao"]
        
    def __str__(self):
        return f"{self.treinamento.nome} - {self.nome}"
    
    @property
    def is_ativo(self):
        from django.utils import timezone
        now = timezone.now()
        return self.data_inicio <= now <= self.data_conclusao
    
class Aluno(models.Model):
    usuario = models.OneToOneField(
        User,
        on_delete = models.CASCADE,
        related_name="aluno",
        verbose_name="Usuário"
    )
    nome = models.CharField(max_length=200, verbose_name="Nome Completo")
    telefone = models.CharField(max_length=20, verbose_name="Telefone")
    data_criacao = models.DateTimeField(auto_now_add=True, verbose_name="Criado em")
    data_atualizacao = models.DateTimeField(auto_now=True, verbose_name="Atualizado em")
    
    class Meta: 
        verbose_name = "Aluno"
        verbose_name_plural = "Alunos"
        ordering = ["nome"]
        
    def __str__(self):
        return self.nome
    
class Matricula(models.Model):
    ESCOLHA_STATUS = [
        ("ativa", "Ativa"),
        ("inativa", "Inativa"),
    ]
    
    turma = models.ForeignKey(
        Turma,
        on_delete = models.CASCADE,
        related_name = "matriculas",
        verbose_name = "Turma"
    )
    aluno = models.ForeignKey(
        Aluno,
        on_delete = models.CASCADE,
        related_name = "matriculas",
        verbose_name = "Aluno",
    )
    data_matricula = models.DateTimeField(
        auto_now_add = True, 
        verbose_name = "Data da Matrícula"
    )
    status = models.CharField(
        max_length = 10,
        choices=ESCOLHA_STATUS,
        default="ativa",
        verbose_name="Status",
    )
    
    class Meta:
        verbose_name = "Matrícula"
        verbose_name_plural = "Matrículas"
        unique_together = ["turma", "aluno"]
        ordering = ["-data_matricula"]
        
    def __str__(self):
        return f"{self.aluno.nome} - {self.turma.nome}"
    
class Recurso(models.Model):
    TIPO_ESCOLHA = [
        ("video", "Vídeo"),
        ("pdf", "PDF"),
        ("zip", "ZIP"),    
    ]
    
    turma = models.ForeignKey(
        Turma,
        on_delete=models.CASCADE,
        related_name="recursos",
        verbose_name="Turma"
    )
    tipo_recurso = models.CharField(
        max_length=10,
        choices=TIPO_ESCOLHA,
        verbose_name="Tipo de Recurso"
    )
    acesso_previo = models.BooleanField(
        default=False,
        help_text="Disponível ans da data de início",
        verbose_name="Acesso Prévio"
    )
    rascunho = models.BooleanField(
        default=False,
        help_text="Rascunho não disponível para alunos",
        verbose_name="Rascunho"
    )
    nome = models.CharField(
        max_length=200,
        verbose_name="Nome do Recurso"    
    )
    descricao = models.TextField(verbose_name="Descrição")
    arquivo = models.FileField(
        upload_to="recursos/%Y/%m/%d/",
        validators=[
            FileExtensionValidator(allowed_extensions=["mp4", "avi", "mov", "pdf", "zip", "rar"])
        ],
        verbose_name="Arquivo"
    )
    data_criacao = models.DateTimeField(auto_now_add=True, verbose_name="Criado em")
    data_atualizacao = models.DateTimeField(auto_now=True, verbose_name="Atualizado em")    
    
    class Meta:
        verbose_name = "Recurso"
        verbose_name_plural = "Recursos"
        ordering = ["-data_criacao"]
    
    def __str__(self):
        return self.nome
    
    @property
    def is_acessivel(self):
        from django.utils import timezone
        now = timezone.now()
        
        if now < self.turma.data_inicio :
            return self.acesso_previo
        
        return not self.rascunho

class CodigoVerificacao(models.Model):
    """
    Modelo para gerenciar códigos de verificação de 2FA
    """
    email = models.EmailField(verbose_name="E-mail")
    codigo = models.CharField(max_length=6, verbose_name="Código")
    ip_address = models.GenericIPAddressField(verbose_name="Endereço IP")
    usado = models.BooleanField(default=False, verbose_name="Usado")
    tentativas = models.PositiveIntegerField(default=0, verbose_name="Tentativas")
    criado_em = models.DateTimeField(auto_now_add=True, verbose_name="Criado em")
    expira_em = models.DateTimeField(verbose_name="Expira em")
    usado_em = models.DateTimeField(null=True, blank=True, verbose_name="Usado em")
    
    class Meta:
        verbose_name = "Código de Verificação"
        verbose_name_plural = "Códigos de Verificação"
        ordering = ["-criado_em"]
        indexes = [
            models.Index(fields=['email', 'codigo']),
            models.Index(fields=['expira_em']),
        ]
    
    def __str__(self):
        return f"{self.email} - {self.codigo}"
    
    @classmethod
    def generate_code(cls, email, ip_address):
        """
        Gera um novo código de verificação
        """
        cls.objects.filter(
            email=email,
            expira_em__lt=timezone.now()
        ).delete()
        
        # Gerar código de 6 dígitos
        codigo = ''.join(random.choices(string.digits, k=6))
        
        # Criar novo código (expira em 10 minutos)
        codigo_obj = cls.objects.create(
            email=email,
            codigo=codigo,
            ip_address=ip_address,
            expira_em=timezone.now() + timezone.timedelta(minutes=10)
        )
        
        return codigo_obj
    
    def is_valido(self):
        """
        Verifica se o código ainda é válido
        """
        return (
            not self.usado and 
            timezone.now() <= self.expira_em and
            self.tentativas < 3
        )
    
    def marcar_usado(self):
        """
        Marca o código como usado
        """
        self.usado = True
        self.usado_em = timezone.now()
        self.save()
    
    def incrementar_tentativas(self):
        """
        Incrementa o contador de tentativas
        """
        self.tentativas += 1
        self.save()
    