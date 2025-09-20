import os
import logging
import asyncio
import gradio as gr
from datetime import datetime
from typing import Optional

# 显式导入themes模块
from gradio import themes

from config import Config
from deepresearch.agent import DeepResearchAgent
from deepresearch.report_generator import ReportGenerator

# -----------------------------------------------------------------------------
# Logging setup
# -----------------------------------------------------------------------------
LOG_LEVEL = os.environ.get("DEEPRESEARCH_LOGLEVEL", "INFO").upper()
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL, logging.INFO),
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)
logger = logging.getLogger("deepresearch_app")

# -----------------------------------------------------------------------------
# Global instances
# -----------------------------------------------------------------------------
config = Config()
agent = DeepResearchAgent()
report_generator = ReportGenerator()

# -----------------------------------------------------------------------------
# Gradio Interface Functions
# -----------------------------------------------------------------------------

def check_model_availability():
    """检查模型可用性"""
    try:
        import requests
        response = requests.get(f"{config.OLLAMA_API}/api/tags", timeout=10)
        if response.status_code == 200:
            models = response.json().get('models', [])
            available_models = [model['name'] for model in models]
            if config.DEFAULT_MODEL in available_models:
                return True, f"✅ 模型 {config.DEFAULT_MODEL} 可用"
            else:
                return False, f"❌ 模型 {config.DEFAULT_MODEL} 不可用。可用模型: {', '.join(available_models)}"
        else:
            return False, f"❌ Ollama服务不可用 (状态码: {response.status_code})"
    except Exception as e:
        return False, f"❌ 连接失败: {str(e)}"

async def async_generate_report(topic: str, progress_callback=None):
    """异步生成报告"""
    try:
        # 执行深度研究
        research_results = await agent.deep_research(topic, progress_callback)
        
        # 生成报告
        report_content = report_generator.generate_markdown_report(research_results)
        report_path = report_generator.save_report(research_results)
        
        return True, report_content, report_path, f"研究完成！共收集了 {research_results['total_sources']} 个数据源"
    
    except Exception as e:
        logger.error(f"报告生成失败: {e}")
        return False, f"报告生成失败: {str(e)}", None, f"错误: {str(e)}"

def generate_report(topic: str, progress=gr.Progress()):
    """生成报告的主函数"""
    if not topic.strip():
        return "❌ 请输入研究主题", "", "请输入有效的研究主题"
    
    # 检查模型可用性
    model_available, model_status = check_model_availability()
    if not model_available:
        return model_status, "", model_status
    
    logger.info(f"开始生成报告: {topic}")
    
    def update_progress(message):
        progress(0.1, desc=message)
    
    # 运行异步任务
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    
    try:
        success, content, file_path, status = loop.run_until_complete(
            async_generate_report(topic, update_progress)
        )
        
        if success:
            return content, content, status
        else:
            return content, "", status
            
    except Exception as e:
        logger.error(f"报告生成异常: {e}")
        return f"❌ 报告生成失败: {str(e)}", "", f"错误: {str(e)}"
    finally:
        loop.close()

def get_sample_topics():
    """获取示例研究主题"""
    return [
        "中国上海2026年房价研究报告",
        "上海房地产市场政策影响分析",
        "上海各区域房价趋势对比研究",
        "上海二手房市场2025-2026年预测",
        "上海租房市场发展趋势分析"
    ]

# -----------------------------------------------------------------------------
# Gradio UI Construction
# -----------------------------------------------------------------------------

def build_ui():
    """构建Gradio界面"""
    
    # 自定义CSS
    custom_css = """
    .gradio-container {
        max-width: 1200px !important;
        margin: auto !important;
    }
    .main-header {
        text-align: center;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 2rem;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .status-box {
        background: #f8f9fa;
        border-left: 4px solid #28a745;
        padding: 1rem;
        border-radius: 5px;
    }
    """
    
    # 创建主题实例
    theme = themes.Soft()
    
    with gr.Blocks(css=custom_css, title="DeepResearch AI - 深度房地产研究", theme=theme) as demo:
        
        # 标题和介绍
        gr.HTML("""
        <div class="main-header">
            <h1>🏠 DeepResearch AI 房地产深度研究平台</h1>
            <p>基于 Tongyi DeepResearch 30B 模型的智能房地产市场分析系统</p>
            <p>深度挖掘 · 智能分析 · 专业报告</p>
        </div>
        """)
        
        # 检查系统状态
        model_available, model_status = check_model_availability()
        status_color = "#28a745" if model_available else "#dc3545"
        
        gr.HTML(f"""
        <div style="background: #f8f9fa; border-left: 4px solid {status_color}; padding: 1rem; border-radius: 5px; margin-bottom: 1rem;color: black;">
            <strong style="color: {status_color};">系统状态:</strong> {model_status}
        </div>
        """)
        
        with gr.Row():
            with gr.Column(scale=1):
                gr.Markdown("## 🔍 研究配置")
                
                # 研究主题输入
                topic_input = gr.Textbox(
                    label="研究主题",
                    placeholder="输入您想要深度研究的房地产相关主题...",
                    value="中国上海2026年房价研究报告",
                    lines=2
                )
                
                # 示例主题
                gr.Markdown("### 📋 示例主题")
                sample_topics = get_sample_topics()
                for topic in sample_topics:
                    gr.Markdown(f"• {topic}")
                
                # 配置信息
                gr.Markdown("### ⚙️ 当前配置")
                config_info = f"""
                - **模型**: {config.DEFAULT_MODEL}
                - **搜索引擎**: {config.SEARCH_API.upper()}
                - **最大迭代次数**: {config.MAX_RESEARCH_ITERATIONS}
                - **每次搜索结果数**: {config.MAX_SOURCES_PER_QUERY}
                """
                gr.Markdown(config_info)
                
                # 生成按钮
                generate_btn = gr.Button(
                    "🚀 开始深度研究", 
                    variant="primary", 
                    size="lg",
                    scale=1
                )
        
            with gr.Column(scale=2):
                gr.Markdown("## 📊 研究报告")
                
                # 状态显示
                status_display = gr.Textbox(
                    label="研究状态",
                    value="等待开始研究...",
                    interactive=False
                )
                
                # 报告显示区域
                report_display = gr.Markdown(
                    value="研究报告将在此显示...",
                    label="研究报告"
                )
                
                # 原始报告内容（用于下载）
                raw_report = gr.Textbox(
                    label="原始报告内容（Markdown格式）",
                    visible=False,
                    max_lines=50
                )
        
        # 示例和说明
        with gr.Row():
            with gr.Column():
                gr.Markdown("""
                ## 📖 使用说明
                
                ### 🎯 功能特点
                - **深度研究**: 多轮迭代搜索，全面收集信息
                - **智能分析**: AI驱动的数据分析和趋势预测
                - **专业报告**: 结构化、可视化的研究报告
                - **实时更新**: 基于最新网络数据的分析
                
                ### 🚀 使用步骤
                1. 输入您的研究主题
                2. 点击"开始深度研究"按钮
                3. 等待AI完成多轮信息收集和分析
                4. 查看生成的详细研究报告
                
                ### 💡 研究主题建议
                - 具体的地区和时间范围
                - 明确的研究目标
                - 相关的政策或市场因素
                """)
            
            with gr.Column():
                gr.Markdown("""
                ## 🔧 技术架构
                
                ### 🧠 AI模型
                - **Tongyi DeepResearch 30B**: 专业的信息搜寻模型
                - **参数规模**: 305亿总参数，33亿激活参数
                - **专门优化**: 长周期深度信息搜寻任务
                
                ### 🔍 搜索引擎
                - **DuckDuckGo**: 默认搜索引擎
                - **Tavily**: 高级搜索API（可选）
                - **多源整合**: 综合多个数据源的信息
                
                ### 📊 分析能力
                - **价格趋势分析**: 历史和预测数据
                - **区域对比**: 不同区域市场差异
                - **政策影响**: 政策变化对市场的影响
                - **风险评估**: 投资风险和机会分析
                """)
        
        # 事件绑定
        generate_btn.click(
            fn=generate_report,
            inputs=[topic_input],
            outputs=[report_display, raw_report, status_display],
            show_progress="full"
        )
        
        # 页脚信息
        gr.HTML("""
        <div style="text-align: center; margin-top: 2rem; padding: 1rem; border-top: 1px solid #eee; color: #666;">
            <p>Powered by <strong>Tongyi DeepResearch 30B</strong> | Built with ❤️ using <strong>Gradio</strong></p>
            <p>⚡ 本地部署 • 🔒 数据安全 • 🚀 高效分析</p>
        </div>
        """)
    
    return demo

# -----------------------------------------------------------------------------
# Main
# -----------------------------------------------------------------------------
if __name__ == "__main__":
    logger.info("启动 DeepResearch Gradio 应用")
    
    # 创建必要的目录
    os.makedirs(config.REPORT_OUTPUT_DIR, exist_ok=True)
    os.makedirs(config.CACHE_DIR, exist_ok=True)
    
    logger.info(f"报告输出目录: {config.REPORT_OUTPUT_DIR}")
    logger.info(f"缓存目录: {config.CACHE_DIR}")
    logger.info(f"Ollama API: {config.OLLAMA_API}")
    logger.info(f"默认模型: {config.DEFAULT_MODEL}")
    
    demo = build_ui()
    demo.launch(
        server_name="0.0.0.0", 
        server_port=7860, 
        show_error=True,
        share=False,  # 设置为 True 可以生成公共链接
        debug=LOG_LEVEL == "DEBUG"
    )