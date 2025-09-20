import asyncio
import aiohttp
import requests
from typing import List, Dict, Any
from duckduckgo_search import DDGS
import logging
from config import Config

logger = logging.getLogger(__name__)

class WebSearchEngine:
    """网络搜索引擎"""
    
    def __init__(self):
        self.config = Config()
        self.search_api = self.config.SEARCH_API
        
    async def search_duckduckgo(self, query: str, max_results: int = 5) -> List[Dict[str, Any]]:
        """使用 DuckDuckGo 进行搜索"""
        try:
            with DDGS() as ddgs:
                results = []
                for result in ddgs.text(query, max_results=max_results):
                    results.append({
                        'title': result.get('title', ''),
                        'url': result.get('href', ''),
                        'snippet': result.get('body', ''),
                        'source': 'duckduckgo'
                    })
                return results
        except Exception as e:
            logger.error(f"DuckDuckGo search error: {e}")
            return []
    
    async def search_tavily(self, query: str, max_results: int = 5) -> List[Dict[str, Any]]:
        """使用 Tavily 进行搜索 (需要API密钥)"""
        if not self.config.TAVILY_API_KEY:
            logger.warning("Tavily API key not found, falling back to DuckDuckGo")
            return await self.search_duckduckgo(query, max_results)
        
        try:
            async with aiohttp.ClientSession() as session:
                payload = {
                    "api_key": self.config.TAVILY_API_KEY,
                    "query": query,
                    "search_depth": "advanced",
                    "max_results": max_results
                }
                async with session.post("https://api.tavily.com/search", json=payload) as response:
                    if response.status == 200:
                        data = await response.json()
                        results = []
                        for result in data.get('results', []):
                            results.append({
                                'title': result.get('title', ''),
                                'url': result.get('url', ''),
                                'snippet': result.get('content', ''),
                                'source': 'tavily'
                            })
                        return results
                    else:
                        logger.error(f"Tavily API error: {response.status}")
                        return await self.search_duckduckgo(query, max_results)
        except Exception as e:
            logger.error(f"Tavily search error: {e}")
            return await self.search_duckduckgo(query, max_results)
    
    async def search(self, query: str, max_results: int = 5) -> List[Dict[str, Any]]:
        """通用搜索接口"""
        if self.search_api == "tavily":
            return await self.search_tavily(query, max_results)
        else:
            return await self.search_duckduckgo(query, max_results)
    
    async def batch_search(self, queries: List[str], max_results: int = 5) -> Dict[str, List[Dict[str, Any]]]:
        """批量搜索"""
        tasks = []
        for query in queries:
            tasks.append(self.search(query, max_results))
        
        results = await asyncio.gather(*tasks)
        return {query: result for query, result in zip(queries, results)}
