# 🚀 Portal de Cursos - Backend - API Django

Sistema de gerenciamento de treinamentos com autenticação em duas etapas (2FA) via email e regras de negócio completas para gestão de sala de aula.

## 📋 Índice

- [Funcionalidades](#-funcionalidades)
- [Tecnologias](#-tecnologias)
- [Pré-requisitos](#-pré-requisitos)
- [Instalação](#-instalação)
- [Configuração](#-configuração)
- [Executando o Projeto](#-executando-o-projeto)
- [Regras de Negócio](#-regras-de-negócio)
- [Segurança](#-segurança)
- [API Endpoints](#-api-endpoints)
- [Estrutura do Projeto](#-estrutura-do-projeto)
- [Testes](#-testes)
- [Deploy](#-deploy)

## 🎯 Funcionalidades

### Autenticação e Segurança
- ✅ **Autenticação 2FA** via código de verificação por email
- ✅ **JWT Authentication** com refresh tokens
- ✅ **Validação de permissões** por usuário
- ✅ **Proteção de arquivos** com validação de acesso
- ✅ **CORS configurado** para frontend

### Gestão de Dados
- ✅ **CRUD completo** para Treinamentos, Turmas, Alunos, Matrículas e Recursos
- ✅ **Upload de arquivos** (vídeos, PDFs, ZIPs) com validação
- ✅ **Painel administrativo** Django
- ✅ **API REST** com Django REST Framework

### Regras de Negócio
- ✅ **Listagem de treinamentos/turmas** do aluno matriculado
- ✅ **Controle de acesso prévio** antes da data de início
- ✅ **Controle de rascunhos** após data de início
- ✅ **Validação de matrículas** ativas
- ✅ **Cálculo automático de acessibilidade** de recursos

## 🛠 Tecnologias

- **Python 3.10+**
- **Django 5.2.7**
- **Django REST Framework 3.16.1**
- **JWT Authentication** (djangorestframework-simplejwt)
- **SQLite** (desenvolvimento)
- **PostgreSQL** (produção recomendado)
- **python-dotenv** (variáveis de ambiente)
- **Pillow** (processamento de imagens)
- **django-cors-headers** (CORS)
- **django-filter** (filtros avançados)

## 📦 Pré-requisitos

- Python 3.10 ou superior
- pip (gerenciador de pacotes Python)
- Git
- Conta Gmail (para envio de emails 2FA)

## 🚀 Instalação

### 1. Clone o repositório
```bash
git clone <url-do-repositorio>
cd sec_back
```

### 2. Crie um ambiente virtual
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 3. Instale as dependências
```bash
pip install -r requirements.txt
```

### 4. Configure as variáveis de ambiente
```bash
# Crie um arquivo .env na raiz do projeto sec_back
# Copie o exemplo abaixo e preencha com suas configurações
```

## ⚙️ Configuração

### Arquivo .env
Crie um arquivo `.env` na raiz do projeto `sec_back` com o seguinte conteúdo:

```env
# Configurações de Segurança
SECRET_KEY=sua-chave-secreta-aqui-gerada-aleatoriamente

# Configurações de Email (Gmail)
EMAIL_HOST_USER=seu-email@gmail.com
EMAIL_HOST_PASSWORD=sua-senha-de-app-do-gmail
DEFAULT_FROM_EMAIL=seu-email@gmail.com

# Configurações de Banco (opcional)
# Para desenvolvimento, SQLite é usado por padrão
# Para produção, configure PostgreSQL:
# DATABASE_URL=postgresql://usuario:senha@localhost:5432/portal_cursos_db

# Configurações de Debug
DEBUG=True

# Configurações de CORS (opcional)
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://localhost:3001
```

### Configuração do Gmail
1. Ative a verificação em 2 etapas na sua conta Google
2. Gere uma senha de app: https://myaccount.google.com/apppasswords
3. Use a senha de 16 caracteres no `EMAIL_HOST_PASSWORD`

## 🏃 Executando o Projeto

### Desenvolvimento
```bash
# Aplicar migrações do banco de dados
python manage.py migrate

# Criar superusuário (opcional, para acesso ao admin)
python manage.py createsuperuser

# Executar servidor de desenvolvimento
python manage.py runserver
```

O servidor estará disponível em: `http://localhost:8000`

### Painel Administrativo
- URL: `http://localhost:8000/admin`
- Use o superusuário criado para acessar
- Permite gerenciar Treinamentos, Turmas, Alunos, Matrículas e Recursos

## 📋 Regras de Negócio

### 1. Listagem de Treinamentos e Turmas
- ✅ O aluno visualiza apenas treinamentos e turmas das quais está matriculado
- ✅ Apenas matrículas com status `ativa` são consideradas
- ✅ Endpoint: `GET /api/aluno/treinamentos/`

### 2. Controle de Acesso a Recursos

#### Antes da Data de Início da Turma
- ✅ Alunos **só podem acessar** recursos marcados como `acesso_previo = True`
- ✅ Recursos sem acesso prévio ficam invisíveis/bloqueados

#### Após a Data de Início da Turma
- ✅ Alunos **só podem acessar** recursos que **NÃO** estão marcados como `rascunho = True`
- ✅ Recursos em rascunho ficam invisíveis/bloqueados

#### Implementação
- A propriedade `is_acessivel` no model `Recurso` calcula automaticamente a acessibilidade
- O endpoint `treinamentos_aluno` já retorna apenas recursos acessíveis
- O endpoint `download_recurso` valida permissões antes de servir arquivos

```python
# Lógica implementada no model Recurso
@property
def is_acessivel(self):
    now = timezone.now()
    if now < self.turma.data_inicio:
        return self.acesso_previo  # Só recursos com acesso prévio
    return not self.rascunho  # Só recursos que não são rascunho
```

### 3. Validação de Permissões para Download
- ✅ Verifica se o aluno está matriculado na turma do recurso
- ✅ Verifica se a matrícula está ativa
- ✅ Aplica as regras de acesso prévio/rascunho
- ✅ Endpoint: `GET /api/recursos/{id}/download/`

## 🔒 Segurança

### Autenticação
- ✅ **JWT Tokens** com expiração configurável
- ✅ **Refresh Tokens** para renovação automática
- ✅ **2FA** via código de verificação por email
- ✅ **Rate limiting** nos endpoints de autenticação

### Autorização
- ✅ **IsAuthenticated** em todos os endpoints protegidos
- ✅ **Validação de permissões** antes de servir arquivos
- ✅ **Validação de matrícula** para acesso a recursos
- ✅ **Separação admin/aluno** implementada

### Proteção de Arquivos
- ✅ Arquivos **não são expostos diretamente**
- ✅ Acesso através de endpoint autenticado `/api/recursos/{id}/download/`
- ✅ Validação de permissões antes de servir cada arquivo
- ✅ Validação de tipo de arquivo

## 📡 API Endpoints

### Autenticação 2FA
| Método | Endpoint | Descrição | Autenticação |
|--------|----------|-----------|--------------|
| `POST` | `/api/auth/enviar-codigo/` | Envia código de verificação por email | Não |
| `POST` | `/api/auth/verificar-codigo/` | Verifica código e retorna JWT tokens | Não |
| `POST` | `/api/auth/reenviar-codigo/` | Reenvia código de verificação | Não |
| `GET` | `/api/auth/validar-email/` | Valida se email existe no sistema | Não |
| `GET` | `/api/auth/admin/<email>/` | Verifica se email é administrador | JWT |
| `GET` | `/api/auth/usuario/<email>/` | Retorna dados do usuário logado | JWT |

### JWT Tokens
| Método | Endpoint | Descrição | Autenticação |
|--------|----------|-----------|--------------|
| `POST` | `/api/token/` | Obtém access token e refresh token | Credenciais |
| `POST` | `/api/token/refresh/` | Renova access token | Refresh Token |

### CRUD Endpoints (ViewSets)
Todos os endpoints abaixo seguem o padrão REST do Django REST Framework:

| Recurso | Endpoint Base | Métodos Disponíveis |
|---------|---------------|---------------------|
| **Treinamentos** | `/api/treinamentos/` | `GET`, `POST`, `PUT`, `PATCH`, `DELETE` |
| **Turmas** | `/api/turmas/` | `GET`, `POST`, `PUT`, `PATCH`, `DELETE` |
| **Alunos** | `/api/alunos/` | `GET`, `POST`, `PUT`, `PATCH`, `DELETE` |
| **Matrículas** | `/api/matriculas/` | `GET`, `POST`, `PUT`, `PATCH`, `DELETE` |
| **Recursos** | `/api/recursos/` | `GET`, `POST`, `PUT`, `PATCH`, `DELETE` |

**Exemplos:**
- `GET /api/treinamentos/` - Lista todos os treinamentos
- `POST /api/treinamentos/` - Cria um novo treinamento
- `GET /api/treinamentos/{id}/` - Detalhes de um treinamento
- `PUT /api/treinamentos/{id}/` - Atualiza um treinamento
- `DELETE /api/treinamentos/{id}/` - Deleta um treinamento

### Endpoints Especiais

#### Treinamentos do Aluno
- `GET /api/aluno/treinamentos/` - Retorna treinamentos e turmas do aluno autenticado
  - **Autenticação:** JWT obrigatória
  - **Retorna:** Lista de treinamentos com suas turmas e recursos (já filtrados por `is_acessivel`)
  - **Resposta:** JSON com estrutura hierárquica (Treinamento → Turmas → Recursos)

#### Upload de Arquivos
- `POST /api/upload/` - Faz upload de arquivo para criar recurso
  - **Autenticação:** JWT obrigatória
  - **Content-Type:** `multipart/form-data`
  - **Campos obrigatórios:**
    - `arquivo`: File (vídeo, PDF ou ZIP)
    - `turma_id`: Integer
    - `nome`: String
    - `descricao`: String (opcional)
    - `tipo_recurso`: String (`video`, `pdf`, `zip`)
    - `acesso_previo`: Boolean (opcional, default: `false`)
    - `rascunho`: Boolean (opcional, default: `false`)

#### Download de Recursos
- `GET /api/recursos/{recurso_id}/download/` - Faz download de recurso
  - **Autenticação:** JWT obrigatória
  - **Validações:**
    1. Aluno deve estar matriculado na turma do recurso
    2. Matrícula deve estar ativa
    3. Regras de acesso prévio/rascunho são aplicadas
  - **Retorna:** Arquivo (FileResponse)

### Endpoints Especiais de Turmas
- `GET /api/turmas/{id}/recursos/` - Lista recursos de uma turma específica

## 📁 Estrutura do Projeto

```
sec_back/
├── core/                      # App principal
│   ├── models.py              # Modelos de dados (Treinamento, Turma, Aluno, Matricula, Recurso)
│   ├── serializers.py         # Serializers da API
│   ├── admin.py               # Configuração do admin Django
│   ├── email_service.py       # Serviço de envio de emails
│   ├── views/
│   │   ├── views.py           # Views CRUD e endpoints especiais
│   │   └── views_validacao.py # Views de autenticação 2FA
│   ├── urls.py                # URLs do app core
│   └── migrations/            # Migrações do banco de dados
├── media/                     # Arquivos enviados (vídeos, PDFs, ZIPs)
│   └── recursos/              # Recursos organizados por data
├── static/                     # Arquivos estáticos
├── .env                        # Variáveis de ambiente (NÃO COMMITAR)
├── .gitignore                  # Arquivos ignorados pelo Git
├── requirements.txt            # Dependências Python
├── settings.py                 # Configurações Django
├── urls.py                     # URLs principais
├── wsgi.py                     # WSGI para deploy
└── manage.py                   # Script de gerenciamento Django
```

## 🧪 Testes

### Testes Automatizados
```bash
# Executar todos os testes
python manage.py test

# Testes específicos de um app
python manage.py test core

# Testes com verbosidade
python manage.py test --verbosity=2

# Testes com cobertura (requer instalar coverage)
pip install coverage
coverage run --source='.' manage.py test
coverage report
coverage html  # Gera relatório HTML em htmlcov/
```

### Testes Manuais da API

#### 1. Enviar Código de Verificação
```bash
curl -X POST http://localhost:8000/api/auth/enviar-codigo/ \
  -H "Content-Type: application/json" \
  -d '{"email": "teste@email.com"}'
```

#### 2. Verificar Código (Login)
```bash
curl -X POST http://localhost:8000/api/auth/verificar-codigo/ \
  -H "Content-Type: application/json" \
  -d '{"email": "teste@email.com", "codigo": "123456"}'
```

**Resposta esperada:**
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "usuario": {
    "email": "teste@email.com",
    "nome": "Nome do Usuário"
  }
}
```

#### 3. Obter Treinamentos do Aluno
```bash
curl -X GET http://localhost:8000/api/aluno/treinamentos/ \
  -H "Authorization: Bearer SEU_ACCESS_TOKEN"
```

#### 4. Upload de Arquivo
```bash
curl -X POST http://localhost:8000/api/upload/ \
  -H "Authorization: Bearer SEU_ACCESS_TOKEN" \
  -F "arquivo=@/caminho/para/arquivo.mp4" \
  -F "turma_id=1" \
  -F "nome=Meu Vídeo" \
  -F "descricao=Descrição do vídeo" \
  -F "tipo_recurso=video" \
  -F "acesso_previo=false" \
  -F "rascunho=false"
```

#### 5. Download de Recurso
```bash
curl -X GET http://localhost:8000/api/recursos/1/download/ \
  -H "Authorization: Bearer SEU_ACCESS_TOKEN" \
  --output arquivo.mp4
```

## 🚀 Deploy

### Demo na Vercel

O backend roda na Vercel como função Python (Django/WSGI) com banco Postgres (Neon, plano gratuito). O front fica em outro projeto e acessa a API pelo mesmo domínio (rewrite de `/api`).

- API: https://portal-cursos-api.vercel.app/api/
- Front: https://portal-cursos-ashen.vercel.app

Variáveis de ambiente do projeto Vercel:

| Variável | Uso |
|----------|-----|
| `SECRET_KEY` | Chave do Django e dos JWT |
| `DEBUG` | `0` em produção (padrão local: `1`) |
| `DATABASE_URL` | Postgres (injetada pela integração Neon); sem ela usa SQLite |
| `ALLOWED_HOSTS` | Hosts permitidos, separados por vírgula |
| `CSRF_TRUSTED_ORIGINS` / `CORS_ALLOWED_ORIGINS` | Origens do front, separadas por vírgula |
| `DEMO_MODE` | `1` ativa o modo demonstração (padrão desligado) |
| `EMAIL_HOST_USER` / `EMAIL_HOST_PASSWORD` | SMTP real; se definidos, o código 2FA é enviado por e-mail mesmo em modo demo |

Modo demonstração (`DEMO_MODE=1`):

- Sem SMTP configurado, `enviar-codigo` e `reenviar-codigo` não enviam e-mail e devolvem o código no campo `codigo_demo`, para o front exibi-lo.
- Uploads (`/api/upload/` e criação/troca de arquivo em `/api/recursos/`) respondem 403 com "Upload de arquivos desativado na demonstração", pois o disco da Vercel é efêmero e o corpo da requisição é limitado a cerca de 4,5 MB.
- Os arquivos dos recursos de exemplo ficam em `demo_media/demo/` e são servidos por `/api/recursos/<id>/download/`.

Dados fictícios (migrations e seed, rodados com a `DATABASE_URL` do projeto, por exemplo após `vercel env pull .env.local`):

```bash
python manage.py migrate
python manage.py seed_demo   # pode ser repetido; atualiza as datas das turmas
```

Logins de demonstração (código exibido na própria tela): `admin@demo.example` (administrador) e os alunos `ana.souza@`, `bruno.lima@` e `carla.menezes@demo.example`.

### Deploy Local (Produção)

#### 1. Configurações de Produção
```python
# No settings.py, altere:
DEBUG = False
ALLOWED_HOSTS = ['seu-dominio.com', 'localhost']

# Configure banco de dados PostgreSQL
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'portal_cursos_db',
        'USER': 'seu_usuario',
        'PASSWORD': 'sua_senha',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

#### 2. Coletar Arquivos Estáticos
```bash
python manage.py collectstatic
```

#### 3. Executar com Gunicorn
```bash
pip install gunicorn
gunicorn --bind 0.0.0.0:8000 wsgi:application
```

### Deploy em Servidor (Ubuntu/Debian)

#### 1. Instalar dependências do sistema
```bash
sudo apt update
sudo apt install python3-pip python3-venv nginx postgresql
```

#### 2. Configurar PostgreSQL
```bash
sudo -u postgres psql
CREATE DATABASE portal_cursos_db;
CREATE USER portal_cursos_user WITH PASSWORD 'sua_senha';
GRANT ALL PRIVILEGES ON DATABASE portal_cursos_db TO portal_cursos_user;
\q
```

#### 3. Configurar Nginx
```nginx
server {
    listen 80;
    server_name seu-dominio.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /static/ {
        alias /caminho/para/sec_back/staticfiles/;
    }

    location /media/ {
        alias /caminho/para/sec_back/media/;
    }
}
```

#### 4. Configurar Systemd
```ini
# /etc/systemd/system/portal-cursos.service
[Unit]
Description=Portal de Cursos Django App
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/caminho/para/sec_back
Environment="PATH=/caminho/para/sec_back/venv/bin"
ExecStart=/caminho/para/sec_back/venv/bin/gunicorn --workers 3 --bind unix:/caminho/para/sec_back/portal-cursos.sock wsgi:application

[Install]
WantedBy=multi-user.target
```

#### 5. Ativar serviços
```bash
sudo systemctl start portal-cursos
sudo systemctl enable portal-cursos
sudo systemctl restart nginx
```

### Deploy com Docker

#### Dockerfile
```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["gunicorn", "--bind", "0.0.0.0:8000", "wsgi:application"]
```

#### docker-compose.yml
```yaml
version: '3.8'

services:
  web:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DEBUG=False
      - SECRET_KEY=sua-chave-secreta
      - DATABASE_URL=postgresql://portal_cursos_user:senha@db:5432/portal_cursos_db
    volumes:
      - ./media:/app/media
    depends_on:
      - db

  db:
    image: postgres:15
    environment:
      - POSTGRES_DB=portal_cursos_db
      - POSTGRES_USER=portal_cursos_user
      - POSTGRES_PASSWORD=sua_senha
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  postgres_data:
```

## 🔧 Comandos Úteis

```bash
# Criar migrações
python manage.py makemigrations

# Aplicar migrações
python manage.py migrate

# Criar superusuário
python manage.py createsuperuser

# Coletar arquivos estáticos
python manage.py collectstatic

# Shell interativo do Django
python manage.py shell

# Verificar configurações
python manage.py check

# Limpar sessões antigas
python manage.py clearsessions
```

## 🐛 Troubleshooting

### Problemas Comuns

1. **Erro de migração**: Execute `python manage.py migrate`
2. **Email não enviado**: Verifique configurações do Gmail e senha de app
3. **CORS error**: Verifique `CORS_ALLOWED_ORIGINS` no settings.py
4. **Arquivo .env não encontrado**: Certifique-se de que o arquivo existe na raiz de `sec_back`
5. **Erro de permissão de arquivo**: Verifique permissões da pasta `media/`
6. **Token expirado**: Use o refresh token para obter novo access token

### Logs
```bash
# Ver logs do Django (se configurado)
tail -f logs/django.log

# Logs do sistema (Ubuntu/Debian)
sudo journalctl -u portal-cursos -f

# Verificar status do serviço
sudo systemctl status portal-cursos
```

## 📞 Suporte

Para dúvidas ou problemas:
1. Verifique os logs de erro
2. Consulte a documentação do Django: https://docs.djangoproject.com/
3. Consulte a documentação do DRF: https://www.django-rest-framework.org/
4. Abra uma issue no repositório

---

