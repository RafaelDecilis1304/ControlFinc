"""
ControlFinc - Gerenciador de Dados com JSON
Persiste dados em arquivos JSON sem necessidade de banco de dados
"""

import json
import os
from datetime import datetime
from dotenv import load_dotenv
from models import Usuario, Gasto

load_dotenv()

try:
    import mysql.connector as mysql_connector
    from mysql.connector import Error
except ImportError:
    mysql_connector = None
    Error = Exception

DB_TYPE = os.getenv('DB_TYPE', 'json').lower()
MYSQL_HOST = os.getenv('MYSQL_HOST', '127.0.0.1')
MYSQL_PORT = int(os.getenv('MYSQL_PORT', '3306'))
MYSQL_USER = os.getenv('MYSQL_USER', 'root')
MYSQL_PASSWORD = os.getenv('MYSQL_PASSWORD', 'senac')
MYSQL_DATABASE = os.getenv('MYSQL_DATABASE', 'ControlFinc')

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


class MySQLGerenciadorDados:
    """Gerenciador de dados usando MySQL."""

    def __init__(self,
                 host=MYSQL_HOST,
                 user=MYSQL_USER,
                 password=MYSQL_PASSWORD,
                 database=MYSQL_DATABASE,
                 port=MYSQL_PORT):
        if mysql_connector is None:
            raise ImportError('mysql-connector-python não está instalado. Instale com pip install mysql-connector-python')

        self.host = host
        self.user = user
        self.password = password
        self.database = database
        self.port = port

        self._criar_database()
        self._criar_tabelas()

    def _connect(self, use_db=True):
        config = {
            'host': self.host,
            'user': self.user,
            'password': self.password,
            'port': self.port,
        }
        if use_db:
            config['database'] = self.database

        return mysql_connector.connect(**config)

    def _criar_database(self):
        conn = self._connect(use_db=False)
        cursor = conn.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{self.database}` DEFAULT CHARACTER SET utf8mb4")
        conn.commit()
        cursor.close()
        conn.close()

    def _criar_tabelas(self):
        conn = self._connect()
        cursor = conn.cursor()

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS usuarios (
                id INT PRIMARY KEY AUTO_INCREMENT,
                nome VARCHAR(255) NOT NULL,
                email VARCHAR(255) NOT NULL UNIQUE,
                senha VARCHAR(255) NOT NULL,
                orcamento DOUBLE NOT NULL DEFAULT 0,
                data_cadastro DATETIME NOT NULL,
                ativo BOOLEAN NOT NULL DEFAULT TRUE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS gastos (
                id INT PRIMARY KEY AUTO_INCREMENT,
                usuario_id INT NOT NULL,
                descricao TEXT NOT NULL,
                valor DOUBLE NOT NULL,
                categoria VARCHAR(100) NOT NULL,
                data VARCHAR(50) NOT NULL,
                data_criacao DATETIME NOT NULL,
                FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """
        )

        conn.commit()
        cursor.close()
        conn.close()

    def _executar(self, query, params=None, fetchone=False, fetchall=False, commit=False):
        conn = self._connect()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query, params or ())

        data = None
        if fetchone:
            data = cursor.fetchone()
        elif fetchall:
            data = cursor.fetchall()
        elif commit:
            data = cursor.lastrowid

        if commit:
            conn.commit()

        cursor.close()
        conn.close()
        return data

    def registrar_usuario(self, nome, email, senha, orcamento=0):
        if self._executar('SELECT id FROM usuarios WHERE email = %s', (email,), fetchone=True):
            return {'sucesso': False, 'erro': 'Email já cadastrado'}

        usuario = Usuario(nome, email, senha, orcamento)
        usuario_id = self._executar(
            'INSERT INTO usuarios (nome, email, senha, orcamento, data_cadastro, ativo) VALUES (%s, %s, %s, %s, %s, %s)',
            (
                usuario.nome,
                usuario.email,
                usuario.senha,
                usuario.orcamento,
                usuario.data_cadastro.strftime('%Y-%m-%d %H:%M:%S'),
                usuario.ativo,
            ),
            commit=True
        )

        return {
            'sucesso': True,
            'mensagem': 'Usuário registrado com sucesso',
            'usuario_id': usuario_id
        }

    def autenticar_usuario(self, email, senha):
        u = self._executar('SELECT * FROM usuarios WHERE email = %s', (email,), fetchone=True)
        if u:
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
        return self._executar('SELECT * FROM usuarios WHERE id = %s', (usuario_id,), fetchone=True)

    def listar_usuarios(self):
        usuarios = self._executar('SELECT id, nome, email, orcamento, data_cadastro, ativo FROM usuarios', fetchall=True)
        return usuarios or []

    def atualizar_orcamento(self, usuario_id, novo_orcamento):
        self._executar(
            'UPDATE usuarios SET orcamento = %s WHERE id = %s',
            (float(novo_orcamento), usuario_id),
            commit=True
        )
        return {'sucesso': True, 'mensagem': 'Orçamento atualizado'}

    def adicionar_gasto(self, usuario_id, descricao, valor, categoria, data):
        try:
            gasto = Gasto(usuario_id, descricao, valor, categoria, data)
            self._executar(
                'INSERT INTO gastos (usuario_id, descricao, valor, categoria, data, data_criacao) VALUES (%s, %s, %s, %s, %s, %s)',
                (
                    gasto.usuario_id,
                    gasto.descricao,
                    gasto.valor,
                    gasto.categoria,
                    gasto.data,
                    gasto.data_criacao.strftime('%Y-%m-%d %H:%M:%S'),
                ),
                commit=True
            )
            return {'sucesso': True, 'mensagem': 'Gasto adicionado com sucesso'}
        except ValueError as e:
            return {'sucesso': False, 'erro': str(e)}

    def obter_gastos_usuario(self, usuario_id):
        return self._executar(
            'SELECT * FROM gastos WHERE usuario_id = %s ORDER BY data_criacao DESC',
            (usuario_id,),
            fetchall=True
        ) or []

    def obter_gastos_mes_atual(self, usuario_id):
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
        resultado = self._executar(
            'DELETE FROM gastos WHERE id = %s AND usuario_id = %s',
            (gasto_id, usuario_id),
            commit=True
        )
        if resultado is not None:
            return {'sucesso': True, 'mensagem': 'Gasto deletado'}
        return {'sucesso': False, 'erro': 'Gasto não encontrado'}

    def deletar_todos_gastos_usuario(self, usuario_id):
        self._executar(
            'DELETE FROM gastos WHERE usuario_id = %s',
            (usuario_id,),
            commit=True
        )
        return {'sucesso': True, 'mensagem': 'Todos os gastos foram deletados'}

    def atualizar_gasto(self, usuario_id, gasto_id, descricao=None, valor=None, categoria=None, data=None):
        campos = []
        params = []
        if descricao:
            campos.append('descricao = %s')
            params.append(descricao)
        if valor:
            campos.append('valor = %s')
            params.append(float(valor))
        if categoria:
            campos.append('categoria = %s')
            params.append(categoria)
        if data:
            campos.append('data = %s')
            params.append(data)

        if not campos:
            return {'sucesso': False, 'erro': 'Nenhum campo para atualizar'}

        params.extend([gasto_id, usuario_id])
        self._executar(
            f'UPDATE gastos SET {", ".join(campos)} WHERE id = %s AND usuario_id = %s',
            tuple(params),
            commit=True
        )
        return {'sucesso': True, 'mensagem': 'Gasto atualizado'}

    def obter_resumo_gastos(self, usuario_id):
        gastos = self.obter_gastos_mes_atual(usuario_id)
        usuario = self.obter_usuario(usuario_id)

        if not usuario:
            return None

        total = sum(g['valor'] for g in gastos)
        orcamento = usuario['orcamento']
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

    def fazer_backup(self, caminho_backup):
        try:
            usuarios = self.listar_usuarios()
            gastos = self._executar('SELECT * FROM gastos', fetchall=True) or []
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
        try:
            with open(caminho_backup, 'r', encoding='utf-8') as f:
                backup = json.load(f)
            self._executar('DELETE FROM gastos', commit=True)
            self._executar('DELETE FROM usuarios', commit=True)
            for usuario in backup.get('usuarios', []):
                self._executar(
                    'INSERT INTO usuarios (id, nome, email, senha, orcamento, data_cadastro, ativo) VALUES (%s, %s, %s, %s, %s, %s, %s)',
                    (
                        usuario['id'],
                        usuario['nome'],
                        usuario['email'],
                        usuario.get('senha', ''),
                        usuario['orcamento'],
                        usuario['data_cadastro'],
                        usuario.get('ativo', True),
                    ),
                    commit=True
                )
            for gasto in backup.get('gastos', []):
                self._executar(
                    'INSERT INTO gastos (id, usuario_id, descricao, valor, categoria, data, data_criacao) VALUES (%s, %s, %s, %s, %s, %s, %s)',
                    (
                        gasto['id'],
                        gasto['usuario_id'],
                        gasto['descricao'],
                        gasto['valor'],
                        gasto['categoria'],
                        gasto['data'],
                        gasto['data_criacao'],
                    ),
                    commit=True
                )
            return {'sucesso': True, 'mensagem': 'Backup restaurado com sucesso'}
        except Exception as e:
            return {'sucesso': False, 'erro': str(e)}

    def limpar_dados(self):
        self._executar('DELETE FROM gastos', commit=True)
        self._executar('DELETE FROM usuarios', commit=True)
        return {'sucesso': True, 'mensagem': 'Todos os dados foram deletados'}

    def obter_estatisticas(self, usuario_id):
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


def create_gerenciador():
    if DB_TYPE == 'mysql':
        try:
            return MySQLGerenciadorDados()
        except Exception as e:
            print(f'Não foi possível iniciar o gerenciador MySQL: {e}')
            print('Voltando para o backend JSON local.')
    return GerenciadorDados()


# Instância global do gerenciador
gerenciador = create_gerenciador()
