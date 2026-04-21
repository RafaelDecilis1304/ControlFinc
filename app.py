"""
ControlFinc - Aplicação Flask
Backend para Monitor de Gastos com IA Simples
"""

from flask import Flask, render_template, request, session, redirect, url_for
from flask_cors import CORS
from functools import wraps
from data_manager import gerenciador
from ia_engine import gerar_sugestoes
from models import Gasto
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'controlfinc_secret_key_2024'
CORS(app)

# ========== MIDDLEWARES E DECORADORES ==========

def login_requerido(f):
    """Decorador para proteger rotas que requerem login"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'usuario_id' not in session:
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

# ========== ROTAS DE AUTENTICAÇÃO ==========

@app.route('/')
def index():
    """Página inicial"""
    if 'usuario_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login de usuário"""
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        senha = request.form.get('password', '')
        
        resultado = gerenciador.autenticar_usuario(email, senha)
        
        if resultado['sucesso']:
            session['usuario_id'] = resultado['usuario']['id']
            session['usuario_nome'] = resultado['usuario']['nome']
            session['usuario_email'] = resultado['usuario']['email']
            return redirect(url_for('dashboard'))
        else:
            return render_template('login.html', erro=resultado['erro']), 401
    
    return render_template('login.html')

@app.route('/cadastro', methods=['GET', 'POST'])
def cadastro():
    """Cadastro de novo usuário"""
    if request.method == 'POST':
        nome = request.form.get('nome', '').strip()
        email = request.form.get('email', '').strip()
        senha = request.form.get('password', '')
        confirmar_senha = request.form.get('confirmPassword', '')
        orcamento = request.form.get('orcamento', 0)
        
        # Validações
        erros = []
        
        if len(nome) < 3:
            erros.append('Nome deve ter mínimo 3 caracteres')
        if '@' not in email:
            erros.append('Email inválido')
        if len(senha) < 6:
            erros.append('Senha deve ter mínimo 6 caracteres')
        if senha != confirmar_senha:
            erros.append('Senhas não coincidem')
        
        if erros:
            return render_template('cadastro.html', erros=erros), 400
        
        resultado = gerenciador.registrar_usuario(nome, email, senha, orcamento)
        
        if resultado['sucesso']:
            return render_template('cadastro.html', 
                                 sucesso='Cadastro realizado com sucesso! Redirecionando para login...'), 201
        else:
            return render_template('cadastro.html', 
                                 erros=[resultado['erro']]), 400
    
    return render_template('cadastro.html')

@app.route('/logout')
def logout():
    """Logout do usuário"""
    session.clear()
    return redirect(url_for('login'))

# ========== ROTAS DO DASHBOARD ==========

@app.route('/dashboard')
@login_requerido
def dashboard():
    """Dashboard principal"""
    usuario_id = session.get('usuario_id')
    usuario = gerenciador.obter_usuario(usuario_id)
    resumo = gerenciador.obter_resumo_gastos(usuario_id)
    
    # Obter gastos para renderizar no template
    gastos = gerenciador.obter_gastos_usuario(usuario_id)
    gastos.sort(key=lambda x: x['data'], reverse=True)
    
    # Gerar sugestões
    from models import Gasto
    gastos_mes = gerenciador.obter_gastos_mes_atual(usuario_id)
    gastos_objetos = []
    for g in gastos_mes:
        try:
            gasto = Gasto(g['usuario_id'], g['descricao'], g['valor'], g['categoria'], g['data'])
            gastos_objetos.append(gasto)
        except:
            pass
    
    sugestoes = gerar_sugestoes(usuario['nome'], gastos_objetos, usuario['orcamento'])
    
    return render_template('index.html', 
                         usuario=usuario,
                         resumo=resumo,
                         gastos=gastos,
                         sugestoes=sugestoes)

@app.route('/adicionar-gasto', methods=['POST'])
@login_requerido
def adicionar_gasto_form():
    """Adiciona um gasto via formulário"""
    usuario_id = session.get('usuario_id')
    
    descricao = request.form.get('descricao', '').strip()
    valor = request.form.get('valor', '')
    categoria = request.form.get('categoria', '')
    data = request.form.get('data', '')
    
    # Validações
    erros = []
    if not descricao:
        erros.append('Descrição obrigatória')
    if not valor or float(valor) <= 0:
        erros.append('Valor deve ser maior que zero')
    if not categoria:
        erros.append('Categoria obrigatória')
    if not data:
        erros.append('Data obrigatória')
    
    if erros:
        session['erros'] = erros
        return redirect(url_for('dashboard'))
    
    # Adicionar gasto
    resultado = gerenciador.adicionar_gasto(usuario_id, descricao, float(valor), categoria, data)
    
    if resultado['sucesso']:
        session['sucesso'] = 'Gasto adicionado com sucesso!'
    else:
        session['erros'] = [resultado.get('erro', 'Erro ao adicionar gasto')]
    
    return redirect(url_for('dashboard'))

@app.route('/deletar-gasto/<int:gasto_id>', methods=['POST'])
@login_requerido
def deletar_gasto_form(gasto_id):
    """Deleta um gasto via formulário"""
    usuario_id = session.get('usuario_id')
    
    resultado = gerenciador.deletar_gasto(usuario_id, gasto_id)
    
    if resultado['sucesso']:
        session['sucesso'] = 'Gasto deletado!'
    else:
        session['erros'] = [resultado.get('erro', 'Erro ao deletar gasto')]
    
    return redirect(url_for('dashboard'))

@app.route('/filtrar-gastos', methods=['GET'])
@login_requerido
def filtrar_gastos():
    """Filtra gastos por categoria"""
    usuario_id = session.get('usuario_id')
    filtro = request.args.get('categoria', '').strip().lower()
    
    usuario = gerenciador.obter_usuario(usuario_id)
    resumo = gerenciador.obter_resumo_gastos(usuario_id)
    
    # Obter gastos filtrados
    gastos = gerenciador.obter_gastos_usuario(usuario_id)
    if filtro:
        gastos = [g for g in gastos if filtro in g['categoria'].lower()]
    gastos.sort(key=lambda x: x['data'], reverse=True)
    
    # Gerar sugestões
    from models import Gasto
    gastos_mes = gerenciador.obter_gastos_mes_atual(usuario_id)
    gastos_objetos = []
    for g in gastos_mes:
        try:
            gasto = Gasto(g['usuario_id'], g['descricao'], g['valor'], g['categoria'], g['data'])
            gastos_objetos.append(gasto)
        except:
            pass
    
    sugestoes = gerar_sugestoes(usuario['nome'], gastos_objetos, usuario['orcamento'])
    
    return render_template('index.html', 
                         usuario=usuario,
                         resumo=resumo,
                         gastos=gastos,
                         sugestoes=sugestoes,
                         filtro_ativo=filtro)

# ========== ROTAS DA API - REMOVIDAS ==========
# Todas as rotas agora usam formulários POST tradicionais
# As APIs JSON foram removidas para simplificar

# ========== TRATAMENTO DE ERROS ==========

@app.errorhandler(404)
def nao_encontrado(error):
    """Tratamento 404"""
    return render_template('404.html'), 404

@app.errorhandler(500)
def erro_interno(error):
    """Tratamento 500"""
    return render_template('500.html'), 500

# ========== CONTEXTO DE TEMPLATE ==========

@app.context_processor
def inject_user():
    """Injeta usuário e mensagens em todos os templates"""
    erros = session.pop('erros', None)
    sucesso = session.pop('sucesso', None)
    
    return {
        'usuario': session.get('usuario_nome'),
        'usuario_id': session.get('usuario_id'),
        'erros': erros,
        'sucesso': sucesso,
        'now': datetime.now()
    }

if __name__ == '__main__':
    app.run(debug=True, port=5000)
