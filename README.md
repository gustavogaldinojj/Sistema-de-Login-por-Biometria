# 🔐 Sistema de Login com Reconhecimento Facial

Sistema web desenvolvido com **Flask + OpenCV**, que realiza autenticação de usuários utilizando **reconhecimento facial em tempo real**, além de controle de acesso por nível de usuário.

---

## 📌 Sobre o Projeto

Este projeto tem como objetivo implementar um sistema seguro de autenticação, onde o usuário:

* Realiza cadastro com captura facial 📸
* Faz login com usuário + nível de acesso
* Confirma identidade através de reconhecimento facial
* É redirecionado para páginas específicas conforme seu nível

---

## 🧠 Funcionalidades

✅ Cadastro de usuários com captura facial via Base64
✅ Armazenamento de dados em banco SQLite
✅ Extração de características do rosto (encoding)
✅ Autenticação facial em tempo real
✅ Controle de acesso por nível:

* Assistente
* Coordenador
* Diretor

✅ Sistema de sessão (login/logout)
✅ Validação de imagem (iluminação, contraste, detecção de rosto)

---

## 🛠️ Tecnologias Utilizadas

* **Python**
* **Flask**
* **OpenCV**
* **NumPy**
* **SQLite**
* **HTML/CSS/JavaScript**

---

## ⚙️ Como Funciona

### 📸 Cadastro

1. O usuário preenche os dados
2. A imagem é capturada via webcam (Base64)
3. O sistema:

   * Detecta o rosto
   * Normaliza a imagem
   * Gera um vetor de características (encoding)
4. Os dados são salvos no banco

---

### 🔍 Autenticação Facial

1. O usuário faz login com:

   * Usuário
   * Nível

2. Em seguida:

   * A webcam captura uma nova imagem
   * O sistema extrai o encoding facial
   * Compara com o encoding salvo

3. Se corresponder:

   * Acesso liberado ✅
   * Redirecionamento baseado no nível

---

## 🧪 Validações Implementadas

* ❌ Nenhum rosto detectado
* ❌ Imagem muito escura ou sem contraste
* ❌ Usuário não encontrado
* ❌ Nível incorreto
* ❌ Rosto não reconhecido

---

## 🗂️ Estrutura do Projeto

```
📁 projeto/
│
├── app.py
├── usuarios.db
├── faces/
│   └── imagens salvas dos usuários
│
├── templates/
│   ├── login.html
│   ├── register.html
│   ├── face_auth.html
│   ├── assistente.html
│   ├── coordenador.html
│   └── diretor.html
```

---

## ▶️ Como Executar

### 1. Clonar o repositório

```bash
git clone https://github.com/SEU_USUARIO/seu-repo.git
cd seu-repo
```

### 2. Criar ambiente virtual (opcional)

```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Instalar dependências

```bash
pip install flask flask_sqlalchemy numpy opencv-python
```

### 4. Executar o projeto

```bash
python app.py
```

Acesse em:
👉 http://127.0.0.1:5000

---

## 🔒 Segurança

* Autenticação em duas etapas:

  * Credenciais (usuário + nível)
  * Reconhecimento facial
* Proteção de rotas com controle de acesso
* Sessões gerenciadas com Flask

---

## 📊 Possíveis Melhorias

* 🔐 Criptografia de dados sensíveis
* 📸 Melhor algoritmo de reconhecimento facial (ex: deep learning)
* 🌐 Deploy em nuvem (Heroku, Render, AWS)
* 📱 Responsividade mobile
* 📁 Upload de múltiplas imagens para melhorar precisão

---

## 👨‍💻 Autor

**Gustavo Alves Oliveira**
💼 Desenvolvedor Full-Stack em formação

* LinkedIn: https://www.linkedin.com/in/SEU_LINK
* GitHub: https://github.com/SEU_USUARIO

---

## ⭐ Considerações

Este projeto demonstra conhecimentos em:

* Desenvolvimento web com Flask
* Processamento de imagens
* Autenticação segura
* Manipulação de dados e APIs

---

⭐ Se gostou do projeto, deixe uma estrela!
