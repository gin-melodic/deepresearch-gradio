import os
import json
from typing import Dict, Any, Optional
from datetime import datetime
import markdown
from config import Config

class ReportGenerator:
    """报告生成器"""
    
    def __init__(self):
        self.config = Config()
        os.makedirs(self.config.REPORT_OUTPUT_DIR, exist_ok=True)
    
    def generate_markdown_report(self, research_results: Dict[str, Any]) -> str:
        """生成Markdown格式报告"""
        report = f"""# {research_results['topic']}

**生成时间**: {datetime.now().strftime('%Y年%m月%d日 %H:%M:%S')}  
**数据来源**: {research_results['total_sources']} 个网络来源  
**研究迭代**: {len(research_results['research_iterations'])} 次  

---

## 📊 研究概要

本报告通过深度网络研究和数据分析，对{research_results['topic']}进行了全面分析。
研究过程包括{len(research_results['research_iterations'])}次迭代，
收集了来自{research_results['total_sources']}个不同来源的数据和信息。

---

## 🏢 详细分析报告

{research_results['final_analysis']}

---

## 📈 数据统计

"""
        
        # 添加每次迭代的统计信息
        for i, iteration in enumerate(research_results['research_iterations'], 1):
            report += f"### 第{i}次研究迭代\n\n"
            report += f"- **搜索查询**: {len(iteration['queries'])} 个\n"
            report += f"- **获取结果**: {len(iteration['search_results'])} 条\n"
            
            if iteration['market_trends'].get('price_summary'):
                ps = iteration['market_trends']['price_summary']
                report += f"- **价格数据**: 平均 {ps.get('average_price', 0):.1f} 万元/平方米\n"
            
            if iteration['district_analysis']:
                report += f"- **涉及区域**: {len(iteration['district_analysis'])} 个\n"
            
            report += "\n"
        
        # 添加数据来源
        report += "## 🔗 主要数据来源\n\n"
        all_sources = set()
        for iteration in research_results['research_iterations']:
            for result in iteration['search_results']:
                if result.get('url'):
                    all_sources.add(result['url'])
        
        for i, source in enumerate(sorted(list(all_sources))[:20], 1):  # 最多显示20个源
            report += f"{i}. {source}\n"
        
        if len(all_sources) > 20:
            report += f"\n... 以及其他 {len(all_sources) - 20} 个数据源\n"
        
        report += f"\n---\n\n*报告由 DeepResearch AI 自动生成*"
        
        return report
    
    def save_report(self, research_results: Dict[str, Any], filename: Optional[str] = None) -> str:
        """保存报告到文件"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            safe_topic = "".join(c for c in research_results['topic'] if c.isalnum() or c in (' ', '-', '_')).rstrip()
            filename = f"{safe_topic}_{timestamp}.md"
        
        markdown_content = self.generate_markdown_report(research_results)
        
        filepath = os.path.join(self.config.REPORT_OUTPUT_DIR, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(markdown_content)
        
        # 同时保存JSON格式的原始数据
        json_filename = filename.replace('.md', '_data.json')
        json_filepath = os.path.join(self.config.REPORT_OUTPUT_DIR, json_filename)
        with open(json_filepath, 'w', encoding='utf-8') as f:
            json.dump(research_results, f, ensure_ascii=False, indent=2)
        
        return filepath
