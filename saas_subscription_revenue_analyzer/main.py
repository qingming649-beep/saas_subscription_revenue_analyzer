#!/usr/bin/env python3
"""
SaaS 订阅收入分析工具
用于分析订阅数据，生成收入统计报告和异常检测
"""

import sys
import argparse
from datetime import datetime
from sample_data import generate_sample_subscriptions
from report_generator import ReportGenerator


def main():
    parser = argparse.ArgumentParser(
        description="SaaS 订阅收入分析工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例用法:
  python main.py                    # 使用示例数据生成报告
  python main.py --format json      # 以 JSON 格式输出报告
  python main.py --sample-size 50   # 自定义示例数据规模
        """
    )
    
    parser.add_argument(
        "--format", "-f",
        choices=["text", "json", "dict"],
        default="text",
        help="输出报告的格式 (默认: text)"
    )
    
    parser.add_argument(
        "--sample-size", "-s",
        type=int,
        default=None,
        help="自定义示例数据规模 (默认: 使用预设的示例数据)"
    )
    
    parser.add_argument(
        "--output", "-o",
        type=str,
        default=None,
        help="将报告输出到指定文件 (默认: 输出到控制台)"
    )
    
    parser.add_argument(
        "--quiet", "-q",
        action="store_true",
        help="静默模式，仅输出报告内容"
    )
    
    args = parser.parse_args()
    
    if not args.quiet:
        print("=" * 70)
        print("SaaS 订阅收入分析工具")
        print(f"版本: 1.0.0")
        print(f"当前时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 70)
        print()
    
    if not args.quiet:
        print(">>> 加载示例数据...")
    
    subscriptions = generate_sample_subscriptions()
    
    if not args.quiet:
        print(f"    已加载 {len(subscriptions)} 条订阅记录")
        print()
    
    if not args.quiet:
        print(">>> 生成分析报告...")
        print()
    
    generator = ReportGenerator(subscriptions)
    
    if args.format == "text":
        report = generator.generate_text_report()
        
        if args.output:
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(report)
            if not args.quiet:
                print(f"报告已保存到: {args.output}")
        else:
            print(report)
    
    elif args.format == "json":
        import json
        report_dict = generator.generate_dict_report()
        
        if args.output:
            with open(args.output, "w", encoding="utf-8") as f:
                json.dump(report_dict, f, ensure_ascii=False, indent=2)
            if not args.quiet:
                print(f"JSON 报告已保存到: {args.output}")
        else:
            print(json.dumps(report_dict, ensure_ascii=False, indent=2))
    
    elif args.format == "dict":
        report_dict = generator.generate_dict_report()
        print(report_dict)
    
    if not args.quiet and not args.output:
        print()
        print("=" * 70)
        print("分析完成！")
        print()
        print("提示:")
        print("  - 使用 --format json 可以输出 JSON 格式的报告")
        print("  - 使用 --output 文件名.txt 可以将报告保存到文件")
        print("  - 后续版本将支持导入真实数据、测试和导出功能")
        print("=" * 70)


if __name__ == "__main__":
    main()
