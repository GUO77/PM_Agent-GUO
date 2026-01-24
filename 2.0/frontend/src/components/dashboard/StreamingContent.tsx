import { cn } from "@/lib/utils";
import { Separator } from "@/components/ui/separator";
import { ThinkingTimeline } from "./ThinkingTimeline";

interface StreamingContentProps {
  thinkingSteps: string[];
  summary: string;
  isAnalyzing: boolean;
  isComplete: boolean;
}

export function StreamingContent({
  thinkingSteps,
  summary,
  isAnalyzing,
  isComplete,
}: StreamingContentProps) {
  if (!isAnalyzing && thinkingSteps.length === 0 && !summary) {
    return (
      <div className="h-full flex items-center justify-center">
        <div className="text-center text-muted-foreground">
          <p className="text-lg mb-2">👋 欢迎使用 PM Agent</p>
          <p className="text-sm">
            输入产品反馈数据或上传文件，开始智能分析
          </p>
        </div>
      </div>
    );
  }

  // 转换思考步骤为时间轴格式（去掉emoji）
  const timelineSteps = thinkingSteps.map((step, index) => {
    // 移除emoji和开头的空格（使用u标志支持Unicode）
    const cleanText = step.replace(/^[\u{1F300}-\u{1F9FF}]+\s*/u, '').trim();
    return {
      id: index + 1,
      text: cleanText || step.trim(), // 如果没有匹配到emoji，使用原文本
      completed: index < thinkingSteps.length - 1 || isComplete,
      inProgress: index === thinkingSteps.length - 1 && isAnalyzing && !isComplete,
    };
  });

  return (
    <div className="space-y-6">
      {/* Thinking Process Section with Timeline */}
      {thinkingSteps.length > 0 && (
        <ThinkingTimeline steps={timelineSteps} isComplete={isComplete} />
      )}

      {/* Separator */}
      {thinkingSteps.length > 0 && summary && (
        <Separator className="my-4" />
      )}

      {/* Summary Section */}
      {summary && (
        <div className="space-y-3">
          <div className="flex items-center gap-2">
            <span className="text-sm font-bold text-success">PRD 结果总结</span>
            {isComplete && (
              <span className="text-xs px-2 py-0.5 rounded-full bg-success/10 text-success">
                已完成
              </span>
            )}
          </div>
          <div
            className={cn(
              "p-4 rounded-[8px] bg-success/5 border border-success/20",
              "opacity-0 animate-fade-in"
            )}
            style={{ animationFillMode: "forwards" }}
          >
            <p className="text-sm text-foreground whitespace-pre-wrap">
              {summary}
            </p>
          </div>
        </div>
      )}
    </div>
  );
}
