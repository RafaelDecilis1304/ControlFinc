"""
ControlFinc - Modelos de Dados
Define as estruturas de dados para usuários e gastos
"""

from datetime import datetime
import json

class Usuario:
    """Modelo de usuário com validações e métodos de autenticação"""
    
    _id_counter = 1000
    
    def __init__(self, nome, email, senha, orcamento=0):
        self.id = Usuario._id_counter
        Usuario._id_counter += 1
        self.nome = nome
        self.email = email
        self.senha = self._hash_senha(senha)
        self.orcamento = float(orcamento) if orcamento else 0
        self.data_cadastro = datetime.now()
        self.ativo = True
    
    @staticmethod
    def _hash_senha(senha):
        """Hash simples de senha usando base64"""
        import base64
        return base64.b64encode(senha.encode()).decode()
    
    def verificar_senha(self, senha):
        """Verifica se a senha fornecida é correta"""
        return self.senha == self._hash_senha(senha)
    
    def atualizar_orcamento(self, novo_orcamento):
        """Atualiza o orçamento mensal"""
        self.orcamento = float(novo_orcamento)
    
    def to_dict(self):
        """Converte usuário para dicionário (sem senha)"""
        return {
            'id': self.id,
            'nome': self.nome,
            'email': self.email,
            'orcamento': self.orcamento,
            'data_cadastro': self.data_cadastro.isoformat()
        }
    
    def __repr__(self):
        return f"<Usuario: {self.email}>"


class Gasto:
    """Modelo de gasto com validações"""
    
    CATEGORIAS_VALIDAS = [
        'Alimentação',
        'Transporte',
        'Saúde',
        'Educação',
        'Lazer',
        'Utilidades',
        'Outros'
    ]
    
    _id_counter = 2000
    
    def __init__(self, usuario_id, descricao, valor, categoria, data):
        self.id = Gasto._id_counter
        Gasto._id_counter += 1
        self.usuario_id = usuario_id
        self.descricao = descricao
        self.valor = float(valor)
        self.categoria = categoria
        self.data = data
        self.data_criacao = datetime.now()
        
        # Validações
        if categoria not in self.CATEGORIAS_VALIDAS:
            raise ValueError(f"Categoria inválida: {categoria}")
        if valor <= 0:
            raise ValueError("Valor deve ser maior que zero")
        if not descricao.strip():
            raise ValueError("Descrição não pode estar vazia")
    
    def atualizar(self, descricao=None, valor=None, categoria=None, data=None):
        """Atualiza informações do gasto"""
        if descricao:
            self.descricao = descricao
        if valor:
            self.valor = float(valor)
        if categoria:
            if categoria not in self.CATEGORIAS_VALIDAS:
                raise ValueError(f"Categoria inválida: {categoria}")
            self.categoria = categoria
        if data:
            self.data = data
    
    def to_dict(self):
        """Converte gasto para dicionário"""
        return {
            'id': self.id,
            'usuario_id': self.usuario_id,
            'descricao': self.descricao,
            'valor': self.valor,
            'categoria': self.categoria,
            'data': self.data,
            'data_criacao': self.data_criacao.isoformat()
        }
    
    def __repr__(self):
        return f"<Gasto: {self.descricao} - R${self.valor}>"


class Sugestao:
    """Modelo de sugestão gerada pela IA"""
    
    TIPOS = ['sucesso', 'info', 'aviso', 'perigo']
    
    def __init__(self, tipo, titulo, mensagem, confianca=0.8):
        self.tipo = tipo
        self.titulo = titulo
        self.mensagem = mensagem
        self.confianca = confianca  # 0.0 a 1.0
        self.data_geracao = datetime.now()
    
    def to_dict(self):
        """Converte sugestão para dicionário"""
        return {
            'tipo': self.tipo,
            'titulo': self.titulo,
            'mensagem': self.mensagem,
            'confianca': self.confianca,
            'data_geracao': self.data_geracao.isoformat()
        }
    
    def __repr__(self):
        return f"<Sugestao: {self.titulo}>"


class Relatorio:
    """Modelo para relatórios de análise de gastos"""
    
    def __init__(self, usuario_id, gastos, orcamento):
        self.usuario_id = usuario_id
        self.gastos = gastos
        self.orcamento = orcamento
        self.data_geracao = datetime.now()
    
    def calcular_total(self):
        """Calcula o total de gastos"""
        return sum(g.valor for g in self.gastos)
    
    def calcular_por_categoria(self):
        """Agrupa gastos por categoria"""
        resultado = {}
        for gasto in self.gastos:
            if gasto.categoria not in resultado:
                resultado[gasto.categoria] = 0
            resultado[gasto.categoria] += gasto.valor
        return resultado
    
    def to_dict(self):
        """Converte relatório para dicionário"""
        return {
            'usuario_id': self.usuario_id,
            'total_gastos': self.calcular_total(),
            'gastos_por_categoria': self.calcular_por_categoria(),
            'orcamento': self.orcamento,
            'data_geracao': self.data_geracao.isoformat()
        }
    
    def __repr__(self):
        return f"<Relatorio: Usuario {self.usuario_id}>"
