import pandas as pd
import numpy as np
from typing import List, Dict, Any, Tuple
import re
import json
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class RealEstateAnalyzer:
    """房地产数据分析器"""
    
    def __init__(self):
        self.shanghai_districts = [
            "黄浦区", "徐汇区", "长宁区", "静安区", "普陀区", "虹口区", "杨浦区",
            "浦东新区", "闵行区", "宝山区", "嘉定区", "金山区", "松江区", 
            "青浦区", "奉贤区", "崇明区"
        ]
    
    def extract_price_data(self, search_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """从搜索结果中提取房价数据"""
        price_data = {
            'current_prices': [],
            'historical_trends': [],
            'predictions': [],
            'policy_impacts': [],
            'market_indicators': []
        }
        
        for result in search_results:
            content = result.get('snippet', '') + ' ' + result.get('title', '')
            
            # 提取价格信息
            price_patterns = [
                r'(\d+\.?\d*)\s*万元?/?平方?米?',
                r'房价.*?(\d+\.?\d*)\s*万',
                r'均价.*?(\d+\.?\d*)',
                r'(\d+)\s*元/?m²',
            ]
            
            for pattern in price_patterns:
                matches = re.findall(pattern, content)
                if matches:
                    price_data['current_prices'].extend([float(m) for m in matches if self._is_valid_price(float(m))])
            
            # 提取趋势信息
            if any(keyword in content for keyword in ['上涨', '增长', '回升', '企稳']):
                price_data['historical_trends'].append({
                    'source': result.get('url', ''),
                    'trend': 'positive',
                    'content': content[:200]
                })
            elif any(keyword in content for keyword in ['下跌', '下降', '回调', '调整']):
                price_data['historical_trends'].append({
                    'source': result.get('url', ''),
                    'trend': 'negative',
                    'content': content[:200]
                })
            
            # 提取2026年预测
            if '2026' in content:
                price_data['predictions'].append({
                    'source': result.get('url', ''),
                    'content': content[:300]
                })
        
        return price_data
    
    def _is_valid_price(self, price: float) -> bool:
        """验证价格数据的合理性"""
        return 1.0 <= price <= 50.0  # 上海房价合理范围：1-50万/平方米
    
    def analyze_market_trends(self, price_data: Dict[str, Any]) -> Dict[str, Any]:
        """分析市场趋势"""
        analysis = {
            'price_summary': {},
            'trend_analysis': {},
            'prediction_summary': {},
            'confidence_level': 'medium'
        }
        
        # 价格统计分析
        if price_data['current_prices']:
            prices = price_data['current_prices']
            analysis['price_summary'] = {
                'average_price': np.mean(prices),
                'median_price': np.median(prices),
                'price_range': f"{min(prices):.1f} - {max(prices):.1f}万元/平方米",
                'sample_size': len(prices)
            }
        
        # 趋势分析
        trends = price_data['historical_trends']
        if trends:
            positive_count = sum(1 for t in trends if t['trend'] == 'positive')
            negative_count = sum(1 for t in trends if t['trend'] == 'negative')
            
            analysis['trend_analysis'] = {
                'positive_signals': positive_count,
                'negative_signals': negative_count,
                'overall_sentiment': 'positive' if positive_count > negative_count else 'negative' if negative_count > positive_count else 'neutral'
            }
        
        return analysis
    
    def generate_district_analysis(self, search_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """生成区域分析"""
        district_data = {}
        
        for district in self.shanghai_districts:
            district_info = {
                'mentions': 0,
                'price_indicators': [],
                'development_projects': [],
                'transportation': []
            }
            
            for result in search_results:
                content = result.get('snippet', '') + ' ' + result.get('title', '')
                if district in content:
                    district_info['mentions'] += 1
                    
                    # 提取该区域的价格信息
                    if any(keyword in content for keyword in ['价格', '房价', '均价']):
                        district_info['price_indicators'].append(content[:150])
                    
                    # 提取开发项目信息
                    if any(keyword in content for keyword in ['项目', '开发', '建设', '规划']):
                        district_info['development_projects'].append(content[:150])
            
            if district_info['mentions'] > 0:
                district_data[district] = district_info
        
        return district_data
