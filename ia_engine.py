"""
ControlFinc - Engine de IA Simples
Sistema inteligente de análise de gastos e geração de sugestões
"""

from models import Sugestao
from datetime import datetime, timedelta
import statistics

class IASimples:
    """
    Engine de IA que analisa padrões de gastos e gera sugestões inteligentes
    Utiliza regras baseadas em dados estatísticos e análise de tendências
    """
    
    def __init__(self):
        self.sugestoes = []
        self.confianca_base = 0.8
    
    def analisar_gastos(self, usuario_nome, gastos, orcamento):
        """
        Método principal que analisa gastos e retorna sugestões
        
        Args:
            usuario_nome (str): Nome do usuário
            gastos (list): Lista de objetos Gasto
            orcamento (float): Orçamento mensal
            
        Returns:
            list: Lista de objetos Sugestao
        """
        self.sugestoes = []
        
        if not gastos:
            sugestao = Sugestao(
                tipo='info',
                titulo='👋 Bem-vindo!',
                mensagem=f'Olá {usuario_nome}! Comece adicionando seus gastos para receber análises personalizadas.',
                confianca=1.0
            )
            self.sugestoes.append(sugestao)
            return [s.to_dict() for s in self.sugestoes]
        
        # Análises
        self._analisar_orcamento(gastos, orcamento)
        self._analisar_alimentacao(gastos)
        self._analisar_lazer(gastos)
        self._analisar_saude(gastos)
        self._analisar_transporte(gastos)
        self._detectar_anomalias(gastos)
        self._analisar_tendencias(gastos)
        self._analisar_diversificacao(gastos)
        self._analisar_final_mes(gastos, orcamento)
        self._gerar_elogo(gastos, orcamento)
        
        return [s.to_dict() for s in self.sugestoes]
    
    def _analisar_orcamento(self, gastos, orcamento):
        """Analisa se o usuário ultrapassou o orçamento"""
        if orcamento <= 0:
            return
        
        total = sum(g.valor for g in gastos)
        percentual = (total / orcamento) * 100
        
        if percentual > 100:
            excedente = total - orcamento
            confianca = min(1.0, (percentual - 100) / 50)
            sugestao = Sugestao(
                tipo='perigo',
                titulo='🚨 Orçamento Ultrapassado!',
                mensagem=f'Você gastou R$ {excedente:.2f} acima do orçamento. Total: R$ {total:.2f} | Limite: R$ {orcamento:.2f}',
                confianca=confianca
            )
            self.sugestoes.append(sugestao)
        elif percentual > 90:
            restante = orcamento - total
            sugestao = Sugestao(
                tipo='aviso',
                titulo='⚠️ Orçamento Próximo do Limite',
                mensagem=f'Você utilizou {percentual:.1f}% do orçamento. Restam apenas R$ {restante:.2f}',
                confianca=0.9
            )
            self.sugestoes.append(sugestao)
        elif percentual < 50:
            sugestao = Sugestao(
                tipo='sucesso',
                titulo='✅ Excelente Controle!',
                mensagem=f'Você está utilizando apenas {percentual:.1f}% do orçamento. Excelente trabalho!',
                confianca=0.85
            )
            self.sugestoes.append(sugestao)
    
    def _analisar_alimentacao(self, gastos):
        """Analisa padrões de gastos com alimentação"""
        total = sum(g.valor for g in gastos)
        alimentacao = sum(g.valor for g in gastos if g.categoria == 'Alimentação')
        
        if total == 0 or alimentacao == 0:
            return
        
        percentual = (alimentacao / total) * 100
        
        if percentual > 40:
            economia = (percentual - 30) / 100 * total
            sugestao = Sugestao(
                tipo='aviso',
                titulo='🍔 Gastos Elevados com Alimentação',
                mensagem=f'Alimentação representa {percentual:.1f}% dos seus gastos. Economizando R$ {economia:.2f}/mês, você poderia poupar R$ {economia * 12:.2f} por ano!',
                confianca=0.88
            )
            self.sugestoes.append(sugestao)
        elif percentual > 30:
            sugestao = Sugestao(
                tipo='info',
                titulo='💡 Dica: Reduza Alimentação',
                mensagem=f'Alimentação está em {percentual:.1f}% dos gastos. Tente reduzir pedidos delivery e cozinhar em casa.',
                confianca=0.75
            )
            self.sugestoes.append(sugestao)
    
    def _analisar_lazer(self, gastos):
        """Analisa padrões de gastos com lazer"""
        total = sum(g.valor for g in gastos)
        lazer = sum(g.valor for g in gastos if g.categoria == 'Lazer')
        
        if total == 0 or lazer == 0:
            return
        
        percentual = (lazer / total) * 100
        
        if percentual > 35:
            sugestao = Sugestao(
                tipo='aviso',
                titulo='🎬 Lazer Muito Elevado',
                mensagem=f'Você investe {percentual:.1f}% em lazer. Considere reduzir gastos para aproveitar melhor seu dinheiro.',
                confianca=0.82
            )
            self.sugestoes.append(sugestao)
        elif percentual > 20:
            sugestao = Sugestao(
                tipo='info',
                titulo='🎮 Moderando Lazer',
                mensagem=f'Lazer está em {percentual:.1f}% dos gastos. Continue assim, mas fique atento!',
                confianca=0.70
            )
            self.sugestoes.append(sugestao)
    
    def _analisar_saude(self, gastos):
        """Analisa padrões de gastos com saúde"""
        saude = sum(g.valor for g in gastos if g.categoria == 'Saúde')
        
        if saude > 500:
            sugestao = Sugestao(
                tipo='aviso',
                titulo='💊 Gastos com Saúde Elevados',
                mensagem=f'Você gastou R$ {saude:.2f} com saúde. Verifique se é possível otimizar (genéricos, convênios).',
                confianca=0.80
            )
            self.sugestoes.append(sugestao)
    
    def _analisar_transporte(self, gastos):
        """Analisa padrões de gastos com transporte"""
        total = sum(g.valor for g in gastos)
        transporte = sum(g.valor for g in gastos if g.categoria == 'Transporte')
        
        if total == 0 or transporte == 0:
            return
        
        percentual = (transporte / total) * 100
        
        if percentual > 30:
            sugestao = Sugestao(
                tipo='info',
                titulo='🚗 Transporte Elevado',
                mensagem=f'Transporte consome {percentual:.1f}% do orçamento. Considere carona solidária ou transporte público.',
                confianca=0.78
            )
            self.sugestoes.append(sugestao)
    
    def _detectar_anomalias(self, gastos):
        """Detecta gastos anormalmente altos"""
        if len(gastos) < 3:
            return
        
        valores = [g.valor for g in gastos]
        media = sum(valores) / len(valores)
        desvio_padrao = statistics.stdev(valores) if len(valores) > 1 else 0
        
        if desvio_padrao > 0:
            for gasto in gastos:
                z_score = (gasto.valor - media) / desvio_padrao
                
                if z_score > 2.5:  # Anomalia significativa
                    sugestao = Sugestao(
                        tipo='aviso',
                        titulo='⚡ Gasto Anormal Detectado',
                        mensagem=f'"{gasto.descricao}" por R$ {gasto.valor:.2f} foi {z_score:.1f}x o valor médio. É realmente necessário?',
                        confianca=0.85
                    )
                    self.sugestoes.append(sugestao)
                    break
    
    def _analisar_tendencias(self, gastos):
        """Analisa tendências ao longo do tempo"""
        if len(gastos) < 5:
            return
        
        # Agrupar por semana
        hoje = datetime.now()
        semana_atual = sum(g.valor for g in gastos if (hoje - datetime.fromisoformat(g.data)).days <= 7)
        semana_passada = sum(g.valor for g in gastos if 7 < (hoje - datetime.fromisoformat(g.data)).days <= 14)
        
        if semana_passada > 0 and semana_atual > semana_passada * 1.3:
            crescimento = ((semana_atual - semana_passada) / semana_passada) * 100
            sugestao = Sugestao(
                tipo='aviso',
                titulo='📈 Gastos em Crescimento',
                mensagem=f'Seus gastos cresceram {crescimento:.1f}% esta semana. Verifique se é tendência ou gastos pontuais.',
                confianca=0.75
            )
            self.sugestoes.append(sugestao)
    
    def _analisar_diversificacao(self, gastos):
        """Analisa a diversidade de categorias"""
        categorias = set(g.categoria for g in gastos)
        
        if len(categorias) <= 2:
            sugestao = Sugestao(
                tipo='info',
                titulo='🎯 Diversifique Seus Gastos',
                mensagem=f'Você está gastando em apenas {len(categorias)} categorias. Experimente diversificar.',
                confianca=0.60
            )
            self.sugestoes.append(sugestao)
    
    def _analisar_final_mes(self, gastos, orcamento):
        """Alerta para final do mês"""
        hoje = datetime.now()
        dias_do_mes = (datetime(hoje.year, hoje.month % 12 + 1, 1) - timedelta(days=1)).day
        percentual_mes = (hoje.day / dias_do_mes) * 100
        
        if percentual_mes > 75 and orcamento > 0:
            total = sum(g.valor for g in gastos)
            percentual_gasto = (total / orcamento) * 100
            
            if percentual_gasto > percentual_mes:
                sugestao = Sugestao(
                    tipo='aviso',
                    titulo='📅 Atenção: Final do Mês',
                    mensagem=f'Faltam poucos dias no mês e você já gastou {percentual_gasto:.1f}% do orçamento. Tenha cuidado!',
                    confianca=0.83
                )
                self.sugestoes.append(sugestao)
    
    def _gerar_elogo(self, gastos, orcamento):
        """Gera elogios quando o usuário está indo bem"""
        if orcamento <= 0 or not gastos:
            return
        
        total = sum(g.valor for g in gastos)
        percentual = (total / orcamento) * 100
        
        if 50 < percentual < 70:
            sugestao = Sugestao(
                tipo='sucesso',
                titulo='🌟 Continue Assim!',
                mensagem=f'Você está em {percentual:.1f}% do orçamento. Excelente equilíbrio entre viver bem e poupar!',
                confianca=0.90
            )
            self.sugestoes.append(sugestao)


def gerar_sugestoes(usuario_nome, gastos, orcamento):
    """
    Função auxiliar para gerar sugestões
    
    Args:
        usuario_nome (str): Nome do usuário
        gastos (list): Lista de gastos
        orcamento (float): Orçamento mensal
        
    Returns:
        list: Lista de sugestões em formato dicionário
    """
    ia = IASimples()
    return ia.analisar_gastos(usuario_nome, gastos, orcamento)
