# 💰 ControlFinc - Monitor de Gastos com IA

Uma aplicação web Python + Flask para monitorar seus gastos pessoais com um sistema de IA simples que fornece sugestões inteligentes e personalizadas.

## 🎯 Características

- ✅ **Autenticação Completa**: Login e cadastro com validação
- ✅ **Backend Python**: Desenvolvido com Flask
- ✅ **Dashboard Intuitivo**: Visualizar gastos, resumos e gráficos
- ✅ **IA Simples**: Sistema de sugestões baseado em análise inteligente de gastos
- ✅ **Armazenamento JSON**: Dados salvos em arquivos JSON (sem banco de dados)
- ✅ **Design Responsivo**: Funciona perfeitamente em desktop, tablet e mobile
- ✅ **Categorias de Gastos**: Alimentação, Transporte, Saúde, Educação, Lazer, etc.
- ✅ **Gráficos Interativos**: Visualização dos gastos por categoria
- ✅ **Sem JavaScript**: Interface totalmente funcional sem dependências JavaScript

## 📁 Estrutura de Arquivos

```
ControlFinc/
├── app.py                      # Aplicação Flask principal
├── models.py                   # Modelos de dados (Usuário, Gasto, Sugestão)
├── data_manager.py             # Gerenciador de dados com JSON
├── ia_engine.py                # Engine de IA para análise e sugestões
├── requirements.txt            # Dependências Python
├── static/
│   └── style.css              # Estilos CSS compartilhados
├── templates/
│   ├── index.html             # Dashboard principal
│   ├── login.html             # Página de login
│   └── cadastro.html          # Página de cadastro
├── dados/
│   ├── usuarios.json          # Dados dos usuários
│   └── gastos.json            # Dados dos gastos
└── README.md                   # Este arquivo
```

## 🚀 Como Usar

### 1. Instalar Dependências
```bash
pip install -r requirements.txt
```

### 2. Executar a Aplicação
```bash
python app.py
```

A aplicação estará disponível em: **http://localhost:5000**

### 3. Criar uma Conta
1. Acesse http://localhost:5000
2. Você será redirecionado para o login
3. Clique em "Cadastre-se aqui"
4. Preencha os dados:
   - **Nome**: Mínimo 3 caracteres
   - **Email**: Deve conter @
   - **Senha**: Mínimo 6 caracteres
   - **Orçamento** (opcional): Seu limite mensal
5. Clique em "Cadastrar"

### 4. Fazer Login
1. Use o email e senha cadastrados
2. Clique em "Entrar"

### 5. Usar o Dashboard
1. **Adicionar Gasto**: Preencha descrição, valor, categoria e data
2. **Visualizar Resumo**: Veja total gasto, orçamento e saldo disponível
3. **Ver Gráficos**: Observe a distribuição de gastos por categoria
4. **Receber Sugestões da IA**: O sistema analisa automaticamente seus gastos
5. **Filtrar Gastos**: Procure gastos por categoria
6. **Fazer Logout**: Clique no botão "Logout" no canto superior direito

## 🤖 Sistema de Sugestões da IA

O engine de IA (`ia_engine.py`) analisa seus padrões de gastos e fornece sugestões automáticas:

1. **Gastos Elevados em Alimentação**: Alerta quando ultrapassar 30% do total
2. **Orçamento Ultrapassado**: Notificação quando gastos excederem o limite
3. **Lazer Elevado**: Aviso quando lazer represente mais de 25% do total
4. **Parabéns por Controle**: Elogio quando dentro de 50-70% do orçamento
5. **Saúde Elevada**: Alerta para gastos em saúde acima de 15%
6. **Detectar Anomalias**: Identifica gastos anormalmente altos
7. **Análise de Tendências**: Monitora crescimento de gastos semana a semana
8. **Diversificação**: Sugere variar categorias de gasto
9. **Final do Mês**: Alerta para controlar gastos no final do mês

## 💾 Armazenamento de Dados

Os dados são salvos em arquivos **JSON** na pasta `dados/` por padrão:
- `usuarios.json`: Lista de usuários cadastrados
- `gastos.json`: Todos os gastos registrados

**Vantagens:**
- ✅ Sem dependência de banco de dados
- ✅ Fácil de exportar e fazer backup
- ✅ Portável entre máquinas
- ✅ Seguro (dados locais)

### 🔌 Conectando com MySQL Workbench

Agora o projeto também pode usar MySQL como backend.

1. Instale o MySQL Server no seu Windows.
2. Crie um banco de dados chamado `controlfinc` ou defina outro valor em `.env`.
3. Crie um arquivo `.env` com estas variáveis:

```env
DB_TYPE=mysql
MYSQL_HOST=127.0.0.1
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=senha_do_mysql
MYSQL_DATABASE=controlfinc
```

4. Instale as dependências:

```bash
pip install -r requirements.txt
```

5. Execute o aplicativo:

```bash
python app.py
```

6. No MySQL Workbench, conecte-se ao servidor MySQL e abra o banco de dados `controlfinc`.

> O projeto cria as tabelas `usuarios` e `gastos` automaticamente ao iniciar.

Se quiser continuar usando o backend JSON local, deixe `DB_TYPE=json` ou remova o `.env`.

## 🔒 Segurança

- Senhas são codificadas em Base64 (hash simples para simulação)
- Não há integração com servidores externos
- Validação básica de inputs
- Autenticação local

## 📱 Responsividade

O aplicativo é totalmente responsivo e funciona bem em:
- 💻 Desktop (1200px+)
- 📱 Tablet (768px - 1199px)
- 📱 Mobile (até 480px)

## 🎨 Design

- **Cores Modernas**: Gradientes azuis e roxos
- **Tipografia Clara**: Fonte Segoe UI sem dependência externa
- **Animações Suaves**: Transições elegantes
- **Interface Intuitiva**: Fácil navegação

## 🧪 Teste Rápido

Para testar o aplicativo rapidamente:

1. Instale as dependências: `pip install -r requirements.txt`
2. Execute: `python app.py`
3. Acesse: `http://localhost:5000`
4. Cadastre uma conta (ex: `teste@email.com`, `senha123`)
5. Defina um orçamento mensal (ex: R$ 2000.00)
6. Adicione alguns gastos em categorias diferentes
7. Veja as sugestões da IA aparecerem automaticamente

## ⚙️ Funcionalidades Técnicas

### Validação
- Email: Deve conter @
- Senha: Mínimo 6 caracteres
- Nome: Mínimo 3 caracteres
- Valores: Positivos e válidos

### Cálculos Automáticos
- Total mensal
- Disponível (orçamento - gasto)
- Percentual por categoria
- Análise de tendências

### Gráficos
- Barras horizontais de gastos por categoria
- Atualização automática
- Escala proporcional ao maior valor

## 📋 Funcionalidades Futuras

- [ ] Exportar relatórios em PDF
- [ ] Sincronizar com nuvem
- [ ] Integração com API real de IA (OpenAI, Gemini)
- [ ] Múltiplas contas/compartilhado
- [ ] Histórico de gastos por período
- [ ] Notificações por email
- [ ] App mobile (Flutter)
- [ ] Suporte a múltiplas moedas

## 🐛 Limitações

- Hash de senha é simples (usar bcrypt em produção)
- Sugestões baseadas em regras (não é IA com ML)
- Sem backup automático na nuvem
- Sem sincronização entre dispositivos

## 📞 Suporte

Para dúvidas ou problemas:
1. Verifique se Python 3.7+ está instalado
2. Certifique-se de que Flask está instalado: `pip install -r requirements.txt`
3. Verifique se a porta 5000 não está em uso
4. Tente reiniciar a aplicação

## 📄 Licença

Este projeto é fornecido como está, sem garantias. Use livremente!

---

**Desenvolvido com ❤️ para ajudar no controle de gastos pessoais.**
