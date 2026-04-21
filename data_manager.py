"""
ControlFinc - Gerenciador de Dados com JSON
Persiste dados em arquivos JSON sem necessidade de banco de dados
"""

import json
import os
from datetime import datetime
from models import Usuario, Gasto

class GerenciadorDados:
    """
    Gerenciador de dados usando armazenamento em JSON
    Simples, seguro e sem dependências de banco de dados
    """
    
    def __init__(self, pasta_dados='dados'):
        self.pasta_dados = pasta_dados
        self.arquivo_usuarios = os.path.join(pasta_dados, 'usuarios.json')
        self.arquivo_gastos = os.path.join(pasta_dados, 'gastos.json')
        self.arquivo_sessoes = os.path.join(pasta_dados, 'sessoes.json')
        
        # Criar pasta se não existir
        if not os.path.exists(pasta_dados):
            os.makedirs(pasta_dados)
        
        # Inicializar arquivos se não existirem
        self._inicializar_arquivos()
    
    def _inicializar_arquivos(self):
        """Cria arquivos JSON vazios se não existirem"""
        if not os.path.exists(self.arquivo_usuarios):
            self._salvar_json(self.arquivo_usuarios, [])
        
        if not os.path.exists(self.arquivo_gastos):
            self._salvar_json(self.arquivo_gastos, [])
        
        if not os.path.exists(self.arquivo_sessoes):
            self._salvar_json(self.arquivo_sessoes, [])
    
    def _salvar_json(self, caminho, dados):
        """Salva dados em arquivo JSON"""
        try:
            with open(caminho, 'w', encoding='utf-8') as f:
                json.dump(dados, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Erro ao salvar JSON: {e}")
            return False
    
    def _carregar_json(self, caminho):
        """Carrega dados de arquivo JSON"""
        try:
            with open(caminho, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Erro ao carregar JSON: {e}")
            return []
    
    # ========== USUÁRIOS ==========
    
    def registrar_usuario(self, nome, email, senha, orcamento=0):
        """Registra um novo usuário"""
        usuarios = self._carregar_json(self.arquivo_usuarios)
        
        # Verificar se email já existe
        if any(u['email'] == email for u in usuarios):
            return {'sucesso': False, 'erro': 'Email já cadastrado'}
        
        # Criar novo usuário
        usuario = Usuario(nome, email, senha, orcamento)
        usuarios.append(usuario.to_dict())
        usuarios[-1]['senha'] = usuario.senha  # Incluir senha hash
        
        if self._salvar_json(self.arquivo_usuarios, usuarios):
            return {
                'sucesso': True,
                'mensagem': 'Usuário registrado com sucesso',
                'usuario_id': usuario.id
            }
        
        return {'sucesso': False, 'erro': 'Erro ao registrar usuário'}
    
    def autenticar_usuario(self, email, senha):
        """Autentica um usuário"""
        usuarios = self._carregar_json(self.arquivo_usuarios)
        
        for u in usuarios:
            if u['email'] == email:
                # Verificar senha
                usuario_temp = Usuario(u['nome'], u['email'], '', u['orcamento'])
                usuario_temp.senha = u['senha']
                
                if usuario_temp.verificar_senha(senha):
                    return {
                        'sucesso': True,
                        'usuario': {
                            'id': u['id'],
                            'nome': u['nome'],
                            'email': u['email'],
                            'orcamento': u['orcamento']
                        }
                    }
        
        return {'sucesso': False, 'erro': 'Email ou senha incorretos'}
    
    def obter_usuario(self, usuario_id):
        """Obtém dados de um usuário"""
        usuarios = self._carregar_json(self.arquivo_usuarios)
        
        for u in usuarios:
            if u['id'] == usuario_id:
                return u
        
        return None
    
    def listar_usuarios(self):
        """Lista todos os usuários"""
        usuarios = self._carregar_json(self.arquivo_usuarios)
        # Remover senhas antes de retornar
        for u in usuarios:
            u.pop('senha', None)
        return usuarios
    
    def atualizar_orcamento(self, usuario_id, novo_orcamento):
        """Atualiza o orçamento de um usuário"""
        usuarios = self._carregar_json(self.arquivo_usuarios)
        
        for u in usuarios:
            if u['id'] == usuario_id:
                u['orcamento'] = float(novo_orcamento)
                self._salvar_json(self.arquivo_usuarios, usuarios)
                return {'sucesso': True, 'mensagem': 'Orçamento atualizado'}
        
        return {'sucesso': False, 'erro': 'Usuário não encontrado'}
    
    # ========== GASTOS ==========
    
    def adicionar_gasto(self, usuario_id, descricao, valor, categoria, data):
        """Adiciona um novo gasto"""
        gastos = self._carregar_json(self.arquivo_gastos)
        
        try:
            gasto = Gasto(usuario_id, descricao, valor, categoria, data)
            gastos.append(gasto.to_dict())
            
            if self._salvar_json(self.arquivo_gastos, gastos):
                return {
                    'sucesso': True,
                    'mensagem': 'Gasto adicionado com sucesso',
                    'gasto_id': gasto.id
                }
        except ValueError as e:
            return {'sucesso': False, 'erro': str(e)}
        
        return {'sucesso': False, 'erro': 'Erro ao adicionar gasto'}
    
    def obter_gastos_usuario(self, usuario_id):
        """Obtém todos os gastos de um usuário"""
        gastos = self._carregar_json(self.arquivo_gastos)
        return [g for g in gastos if g['usuario_id'] == usuario_id]
    
    def obter_gastos_mes_atual(self, usuario_id):
        """Obtém gastos do mês atual de um usuário"""
        gastos = self.obter_gastos_usuario(usuario_id)
        hoje = datetime.now()
        mes_atual = hoje.month
        ano_atual = hoje.year
        
        gastos_filtrados = []
        for g in gastos:
            data = datetime.fromisoformat(g['data'])
            if data.month == mes_atual and data.year == ano_atual:
                gastos_filtrados.append(g)
        
        return gastos_filtrados
    
    def deletar_gasto(self, usuario_id, gasto_id):
        """Deleta um gasto"""
        gastos = self._carregar_json(self.arquivo_gastos)
        
        gastos_filtrados = [
            g for g in gastos 
            if not (g['id'] == gasto_id and g['usuario_id'] == usuario_id)
        ]
        
        if len(gastos_filtrados) < len(gastos):
            self._salvar_json(self.arquivo_gastos, gastos_filtrados)
            return {'sucesso': True, 'mensagem': 'Gasto deletado'}
        
        return {'sucesso': False, 'erro': 'Gasto não encontrado'}
    
    def deletar_todos_gastos_usuario(self, usuario_id):
        """Deleta todos os gastos de um usuário"""
        gastos = self._carregar_json(self.arquivo_gastos)
        
        gastos_filtrados = [g for g in gastos if g['usuario_id'] != usuario_id]
        
        self._salvar_json(self.arquivo_gastos, gastos_filtrados)
        return {'sucesso': True, 'mensagem': 'Todos os gastos foram deletados'}
    
    def atualizar_gasto(self, usuario_id, gasto_id, descricao=None, valor=None, categoria=None, data=None):
        """Atualiza um gasto"""
        gastos = self._carregar_json(self.arquivo_gastos)
        
        for g in gastos:
            if g['id'] == gasto_id and g['usuario_id'] == usuario_id:
                if descricao:
                    g['descricao'] = descricao
                if valor:
                    g['valor'] = float(valor)
                if categoria:
                    g['categoria'] = categoria
                if data:
                    g['data'] = data
                
                if self._salvar_json(self.arquivo_gastos, gastos):
                    return {'sucesso': True, 'mensagem': 'Gasto atualizado'}
        
        return {'sucesso': False, 'erro': 'Gasto não encontrado'}
    
    # ========== RELATÓRIOS ==========
    
    def obter_resumo_gastos(self, usuario_id):
        """Retorna um resumo dos gastos do mês"""
        gastos = self.obter_gastos_mes_atual(usuario_id)
        usuario = self.obter_usuario(usuario_id)
        
        if not usuario:
            return None
        
        total = sum(g['valor'] for g in gastos)
        orcamento = usuario['orcamento']
        
        # Agrupar por categoria
        por_categoria = {}
        for g in gastos:
            cat = g['categoria']
            por_categoria[cat] = por_categoria.get(cat, 0) + g['valor']
        
        return {
            'total_gastos': total,
            'orcamento': orcamento,
            'disponivel': max(0, orcamento - total),
            'percentual_gasto': (total / orcamento * 100) if orcamento > 0 else 0,
            'gastos_por_categoria': por_categoria,
            'quantidade_gastos': len(gastos)
        }
    
    # ========== BACKUP E UTILITÁRIOS ==========
    
    def fazer_backup(self, caminho_backup):
        """Faz backup dos dados"""
        try:
            usuarios = self._carregar_json(self.arquivo_usuarios)
            gastos = self._carregar_json(self.arquivo_gastos)
            
            backup = {
                'usuarios': usuarios,
                'gastos': gastos,
                'data_backup': datetime.now().isoformat()
            }
            
            with open(caminho_backup, 'w', encoding='utf-8') as f:
                json.dump(backup, f, indent=2, ensure_ascii=False)
            
            return {'sucesso': True, 'mensagem': f'Backup criado em {caminho_backup}'}
        except Exception as e:
            return {'sucesso': False, 'erro': str(e)}
    
    def restaurar_backup(self, caminho_backup):
        """Restaura dados de um backup"""
        try:
            with open(caminho_backup, 'r', encoding='utf-8') as f:
                backup = json.load(f)
            
            self._salvar_json(self.arquivo_usuarios, backup['usuarios'])
            self._salvar_json(self.arquivo_gastos, backup['gastos'])
            
            return {'sucesso': True, 'mensagem': 'Backup restaurado com sucesso'}
        except Exception as e:
            return {'sucesso': False, 'erro': str(e)}
    
    def limpar_dados(self):
        """Limpa todos os dados (cuidado!)"""
        self._salvar_json(self.arquivo_usuarios, [])
        self._salvar_json(self.arquivo_gastos, [])
        return {'sucesso': True, 'mensagem': 'Todos os dados foram deletados'}
    
    def obter_estatisticas(self, usuario_id):
        """Gera estatísticas de gasto"""
        gastos = self.obter_gastos_usuario(usuario_id)
        
        if not gastos:
            return None
        
        valores = [g['valor'] for g in gastos]
        
        return {
            'total_geral': sum(valores),
            'media': sum(valores) / len(valores),
            'maximo': max(valores),
            'minimo': min(valores),
            'quantidade_total': len(valores),
            'quantidade_mes_atual': len(self.obter_gastos_mes_atual(usuario_id))
        }


# Instância global do gerenciador
gerenciador = GerenciadorDados()
