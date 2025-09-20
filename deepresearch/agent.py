import asyncio
import json
import requests
from typing import List, Dict, Any, Optional
import logging
from datetime import datetime

from config import Config
from .web_search import WebSearchEngine
from .analyzer import RealEstateAnalyzer

logger = logging.getLogger(__name__)

class DeepResearchAgent:
    """深度研究智能体"""
    
    def __init__(self):
        self.config = Config()
        self.search_engine = WebSearchEngine()
        self.analyzer = RealEstateAnalyzer()
        self.ollama_url = f"{self.config.OLLAMA_API}/api/generate"
        
    async def call_ollama(self, prompt: str, system_prompt: str = "") -> str:
        """调用 Ollama API"""
        try:
            payload = {
                "model": self.config.DEFAULT_MODEL,
                "prompt": prompt,
                "system": system_prompt,
                "stream": False,
                "options": {
                    "temperature": 0.7,
                    "top_p": 0.9,
                    "max_tokens": 2048
                }
            }
            
            response = requests.post(self.ollama_url, json=payload, timeout=120)
            if response.status_code == 200:
                result = response.json()
                return result.get('response', '')
            else:
                logger.error(f"Ollama API error: {response.status_code}")
                return f"API调用失败: {response.status_code}"
        except Exception as e:
            logger.error(f"Ollama调用错误: {e}")
            return f"模型调用失败: {str(e)}"
    
    async def generate_research_queries(self, topic: str) -> List[str]:
        """生成研究查询"""
        system_prompt = """你是一个专业的房地产市场研究专家。根据给定的研究主题，生成5-7个具体的、有针对性的搜索查询，用于深入研究该主题。

查询应该涵盖：
1. 当前市场状况
2. 历史趋势分析
3. 政策影响
4. 未来预测
5. 区域差异
6. 专家观点

请以JSON格式返回查询列表：{"queries": ["查询1", "查询2", ...]}"""
        
        prompt = f"研究主题：{topic}\n\n请生成相关的搜索查询："
        
        response = await self.call_ollama(prompt, system_prompt)
        
        try:
            # 尝试解析JSON响应
            queries_data = json.loads(response)
            if isinstance(queries_data, dict) and 'queries' in queries_data:
                return queries_data['queries']
        except json.JSONDecodeError:
            pass
        
        # 如果JSON解析失败，提供默认查询
        default_queries = [
            f"{topic} 现状分析",
            f"{topic} 历史趋势",
            f"{topic} 政策影响",
            f"{topic} 未来预测",
            f"{topic} 专家观点",
            f"{topic} 区域分析",
            f"{topic} 市场数据"
        ]
        
        return default_queries
    
    async def conduct_research_iteration(self, queries: List[str], iteration: int) -> Dict[str, Any]:
        """执行单次研究迭代"""
        logger.info(f"开始第 {iteration} 次研究迭代，查询数量: {len(queries)}")
        
        # 批量搜索
        search_results = await self.search_engine.batch_search(
            queries, 
            max_results=self.config.MAX_SOURCES_PER_QUERY
        )
        
        # 汇总所有搜索结果
        all_results = []
        for query, results in search_results.items():
            for result in results:
                result['query'] = query
                all_results.append(result)
        
        # 数据分析
        price_analysis = self.analyzer.extract_price_data(all_results)
        market_trends = self.analyzer.analyze_market_trends(price_analysis)
        district_analysis = self.analyzer.generate_district_analysis(all_results)
        
        return {
            'iteration': iteration,
            'queries': queries,
            'search_results': all_results,
            'price_analysis': price_analysis,
            'market_trends': market_trends,
            'district_analysis': district_analysis,
            'timestamp': datetime.now().isoformat()
        }
    
    async def synthesize_findings(self, research_data: List[Dict[str, Any]], topic: str) -> str:
        """综合研究发现，生成最终分析"""
        system_prompt = """你是一位资深的房地产市场分析师，具有深厚的市场洞察力和数据分析能力。
        
请根据提供的研究数据，生成一份详细、专业的房地产市场分析报告。报告应该包括：

1. 执行摘要
2. 当前市场概况
3. 历史趋势分析
4. 影响因素分析
5. 区域市场差异
6. 2026年市场预测
7. 投资建议
8. 风险提示

报告应该客观、平衡，基于数据驱动的分析，避免过度乐观或悲观的表述。"""
        
        # 准备研究数据摘要
        data_summary = ""
        for data in research_data:
            data_summary += f"\n第{data['iteration']}次研究迭代:\n"
            data_summary += f"- 搜索结果: {len(data['search_results'])} 条\n"
            
            if data['market_trends'].get('price_summary'):
                ps = data['market_trends']['price_summary']
                data_summary += f"- 平均价格: {ps.get('average_price', 'N/A'):.1f}万元/平方米\n"
                data_summary += f"- 价格范围: {ps.get('price_range', 'N/A')}\n"
            
            if data['market_trends'].get('trend_analysis'):
                ta = data['market_trends']['trend_analysis']
                data_summary += f"- 市场情绪: {ta.get('overall_sentiment', 'neutral')}\n"
            
            data_summary += f"- 涉及区域: {len(data['district_analysis'])} 个\n"
        
        prompt = f"""研究主题: {topic}

研究数据摘要:
{data_summary}

请生成一份专业、详细的房地产市场分析报告。"""
        
        response = await self.call_ollama(prompt, system_prompt)
        return response
    
    async def deep_research(self, topic: str, progress_callback=None) -> Dict[str, Any]:
        """执行深度研究"""
        logger.info(f"开始深度研究: {topic}")
        
        if progress_callback:
            progress_callback("正在生成研究查询...")
        
        # 生成初始查询
        initial_queries = await self.generate_research_queries(topic)
        
        research_iterations = []
        current_queries = initial_queries
        
        for i in range(self.config.MAX_RESEARCH_ITERATIONS):
            if progress_callback:
                progress_callback(f"执行第 {i+1}/{self.config.MAX_RESEARCH_ITERATIONS} 次研究迭代...")
            
            iteration_data = await self.conduct_research_iteration(current_queries, i + 1)
            research_iterations.append(iteration_data)
            
            # 基于当前发现生成新的查询（可选的深度挖掘）
            if i < self.config.MAX_RESEARCH_ITERATIONS - 1:
                # 这里可以添加基于当前发现生成新查询的逻辑
                pass
        
        if progress_callback:
            progress_callback("正在生成最终分析报告...")
        
        # 综合分析
        final_analysis = await self.synthesize_findings(research_iterations, topic)
        
        if progress_callback:
            progress_callback("研究完成！")
        
        return {
            'topic': topic,
            'research_iterations': research_iterations,
            'final_analysis': final_analysis,
            'total_sources': sum(len(data['search_results']) for data in research_iterations),
            'timestamp': datetime.now().isoformat()
        }
