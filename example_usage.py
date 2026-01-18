"""
DeepSeek PM Agent - 使用示例
展示如何使用后端核心功能
"""

import json
from agent import PMAgent
from data_processor import DataProcessor, load_feedback_data
from pdf_generator import PDFGenerator
from models import InputData, ProductInfo, FeedbackItem


def example_1_basic_usage():
    """示例1：基础使用流程"""
    print("=" * 60)
    print("示例1：基础使用流程")
    print("=" * 60)
    
    # 1. 创建Agent实例
    agent = PMAgent(
        api_key="pdxXUm96myFliZVcz8ererLh8tip6Fa8BAMtGCWUGv2IGmYdy9Ymb-AwauDmNyn6CC1mGot6e0-NzQ",  # 你的API Key
        base_url="https://router.shengsuanyun.com/api/v1",
        model="deepseek/deepseek-v3.2-think"
    )
    
    # 2. 准备输入数据
    input_data = InputData(
        product_info=ProductInfo(
            name="HealthTrack Pro",
            description="跑步和饮食记录App",
            mode="ToC"
        ),
        feedback_data=[
            FeedbackItem(
                id="F001",
                source="AppStore",
                user_level="VIP",
                content="每次跑完步想分享到朋友圈，生成的长图都要加载半天，体验太差了"
            ),
            FeedbackItem(
                id="F002",
                source="客服反馈",
                user_level="普通用户",
                content="数据同步经常失败，丢失了好几次跑步记录，很崩溃"
            ),
            FeedbackItem(
                id="F003",
                source="用户社群",
                user_level="VIP",
                content="希望能看到朋友的跑步轨迹，增加社交互动性"
            )
        ]
    )
    
    # 3. 处理数据
    print("\n🚀 开始处理...")
    result = agent.process(input_data)
    
    # 4. 查看思考过程
    print("\n💭 Agent思考过程：")
    for step in result.thinking_process:
        print(f"  {step}")
    
    # 5. 查看痛点分析
    print("\n🔍 痛点分析结果：")
    for i, analysis in enumerate(result.analysis_summary, 1):
        print(f"\n  {i}. [{analysis.priority}] {analysis.pain_point}")
        print(f"     根因: {analysis.root_cause}")
        print(f"     场景: {analysis.scenario}")
    
    # 6. 查看PRD
    print(f"\n📝 生成的PRD：")
    print(f"  标题: {result.generated_prd.title}")
    print(f"  背景: {result.generated_prd.background}")
    print(f"  功能需求数量: {len(result.generated_prd.functional_requirements)}")
    
    # 7. 保存JSON结果
    output_file = "prd_result.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(result.dict(), f, ensure_ascii=False, indent=2)
    print(f"\n✅ JSON结果已保存到: {output_file}")
    
    # 8. 生成PDF
    pdf_gen = PDFGenerator()
    pdf_file = pdf_gen.save_to_file(
        result, 
        filename="prd_report.pdf",
        feedback_count=len(input_data.feedback_data)
    )
    print(f"✅ PDF报告已生成: {pdf_file}")
    
    return result


def example_2_load_from_file():
    """示例2：从文件加载数据"""
    print("\n" + "=" * 60)
    print("示例2：从文件加载数据")
    print("=" * 60)
    
    # 创建示例JSON文件
    sample_data = {
        "product_info": {
            "name": "智能客服系统",
            "description": "企业级SaaS客服平台",
            "mode": "ToB"
        },
        "feedback_data": [
            {
                "id": "F001",
                "source": "企业客户反馈",
                "user_level": "企业管理员",
                "content": "工单分配逻辑不合理，导致客服工作量分配不均，影响响应效率"
            },
            {
                "id": "F002",
                "source": "客服人员反馈",
                "user_level": "客服专员",
                "content": "多个系统来回切换，查询客户信息太麻烦，希望能整合在一个界面"
            }
        ]
    }
    
    # 保存示例文件
    with open('sample_input.json', 'w', encoding='utf-8') as f:
        json.dump(sample_data, f, ensure_ascii=False, indent=2)
    
    # 使用DataProcessor加载
    input_data = load_feedback_data('sample_input.json')
    print(f"\n✅ 成功加载数据：")
    print(f"  产品名称: {input_data.product_info.name}")
    print(f"  产品模式: {input_data.product_info.mode}")
    print(f"  反馈数量: {len(input_data.feedback_data)}")
    
    return input_data


def example_3_tob_mode():
    """示例3：ToB模式分析"""
    print("\n" + "=" * 60)
    print("示例3：ToB模式分析")
    print("=" * 60)
    
    agent = PMAgent(
        api_key="pdxXUm96myFliZVcz8ererLh8tip6Fa8BAMtGCWUGv2IGmYdy9Ymb-AwauDmNyn6CC1mGot6e0-NzQ",
        base_url="https://router.shengsuanyun.com/api/v1",
        model="deepseek/deepseek-v3.2-think"  # 选择胜算云的模型
    )
    
    input_data = InputData(
        product_info=ProductInfo(
            name="ERP财务模块",
            description="企业资源计划系统的财务管理模块",
            mode="ToB"  # 使用ToB模式
        ),
        feedback_data=[
            FeedbackItem(
                id="F001",
                source="财务部门",
                user_level="财务经理",
                content="月末结账流程太复杂，需要手动核对多个报表，容易出错且耗时"
            ),
            FeedbackItem(
                id="F002",
                source="审计部门",
                user_level="审计专员",
                content="审计追踪不完整，很多操作没有详细日志，影响合规性检查"
            )
        ]
    )
    
    print("\n🚀 使用ToB模式分析...")
    result = agent.process(input_data)
    
    print(f"\n📊 分析模式: {result.product_mode}")
    print(f"识别痛点: {len(result.analysis_summary)}个")
    
    # 生成PDF
    pdf_gen = PDFGenerator()
    pdf_gen.save_to_file(result, "tob_prd_report.pdf", len(input_data.feedback_data))
    print("✅ ToB模式PRD已生成")
    
    return result


def example_4_excel_processing():
    """示例4：处理Excel文件"""
    print("\n" + "=" * 60)
    print("示例4：处理Excel文件")
    print("=" * 60)
    
    # 创建示例Excel数据
    import pandas as pd
    
    df = pd.DataFrame([
        {
            "id": "F001",
            "source": "App Store",
            "user_level": "VIP",
            "content": "启动速度太慢，每次打开要等5秒",
            "timestamp": "2024-05-20 10:00:00"
        },
        {
            "id": "F002",
            "source": "用户调研",
            "user_level": "普通用户",
            "content": "界面太复杂，找不到想要的功能",
            "timestamp": "2024-05-20 11:00:00"
        }
    ])
    
    df.to_excel('sample_feedback.xlsx', index=False)
    print("✅ 创建示例Excel文件: sample_feedback.xlsx")
    
    # 加载Excel
    input_data = DataProcessor.load_excel('sample_feedback.xlsx')
    print(f"\n📊 从Excel加载数据：")
    print(f"  反馈数量: {len(input_data.feedback_data)}")
    
    for item in input_data.feedback_data:
        print(f"  - [{item.source}] {item.content[:30]}...")
    
    return input_data


def example_5_data_preprocessing():
    """示例5：数据预处理"""
    print("\n" + "=" * 60)
    print("示例5：数据预处理")
    print("=" * 60)
    
    # 创建包含噪音数据的样本
    raw_feedback = [
        FeedbackItem(id="F001", source="App", user_level="VIP", 
                    content="这个功能很好用"),  # 太短
        FeedbackItem(id="F002", source="Web", user_level="普通", 
                    content="加载速度慢，体验不好，希望优化"),
        FeedbackItem(id="F003", source="App", user_level="VIP", 
                    content="加载速度慢，体验不好，希望优化"),  # 重复
        FeedbackItem(id="F004", source="客服", user_level="VIP", 
                    content="数据同步经常失败，建议增加重试机制和错误提示"),
    ]
    
    print(f"原始反馈数量: {len(raw_feedback)}")
    
    # 预处理
    cleaned = DataProcessor.preprocess_feedback(
        raw_feedback,
        min_length=15,
        remove_duplicates=True
    )
    
    print(f"清洗后数量: {len(cleaned)}")
    print("\n清洗后的反馈：")
    for item in cleaned:
        print(f"  - {item.content}")
    
    return cleaned


if __name__ == "__main__":
    print("DeepSeek PM Agent - 后端核心功能演示\n")
    
    # 注意：运行前请设置你的DeepSeek API Key
    # 可以通过环境变量设置：export DEEPSEEK_API_KEY="your-key"
    # 或直接在代码中替换 YOUR_DEEPSEEK_API_KEY
    
    print("请选择要运行的示例：")
    print("1. 基础使用流程")
    print("2. 从JSON文件加载")
    print("3. ToB模式分析")
    print("4. Excel文件处理")
    print("5. 数据预处理")
    print("\n提示：示例1和3需要有效的DeepSeek API Key")
    
    # 运行示例2（不需要API Key）
    try:
        example_2_load_from_file()
        print("\n✨ 示例2运行成功！")
    except Exception as e:
        print(f"\n❌ 示例2运行失败: {e}")
    
    # 运行示例4（不需要API Key）
    try:
        example_4_excel_processing()
        print("\n✨ 示例4运行成功！")
    except Exception as e:
        print(f"\n❌ 示例4运行失败: {e}")
    
    # 运行示例5（不需要API Key）
    try:
        example_5_data_preprocessing()
        print("\n✨ 示例5运行成功！")
    except Exception as e:
        print(f"\n❌ 示例5运行失败: {e}")
    
    print("\n" + "=" * 60)
    print("演示完成！")
    print("=" * 60)
    print("\n💡 提示：")
    print("  - 设置API Key后可以运行示例1和3")
    print("  - 所有文件都已生成在当前目录")
    print("  - 查看生成的JSON和PDF文件以了解输出格式")
