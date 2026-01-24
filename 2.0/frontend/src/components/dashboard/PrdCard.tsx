import { FileText, Calendar, Target, AlertCircle } from "lucide-react";
import { cn } from "@/lib/utils";
import { AnalysisResult } from "@/data/mockData";

interface PrdCardProps {
  analysisData: AnalysisResult;
  createdAt: number;
  onClick?: () => void;
}

export function PrdCard({ analysisData, createdAt, onClick }: PrdCardProps) {
  const painPointsCount = analysisData.analysis_summary?.length || 0;
  const requirementsCount = analysisData.generated_prd?.functional_requirements?.length || 0;
  const prdTitle = analysisData.generated_prd?.title || "未命名PRD";
  const overview = analysisData.generated_prd?.background || "暂无概述";
  
  // 从analysisData中获取元数据，严禁使用默认值
  const llmModel = analysisData.model; // 大模型
  const mode = analysisData.mode; // 模式（ToC/ToB）
  const priorityModel = analysisData.priorityModel; // 分析模型（RICE/ICE）
  const systemContext = analysisData.systemContext; // 高级配置

  // 高级配置标签映射
  const userScaleLabels: Record<string, string> = {
    "<1k": "<1k (种子期)",
    "1k-10k": "1k-10k (初期)",
    "10k-100k": "10k-100k (成长期)",
    "100k+": "100k+ (成熟期)"
  };

  const devResourcesLabels: Record<string, string> = {
    "个人/兼职": "个人/兼职",
    "小团队": "小团队 (2-5人)",
    "完备团队": "完备团队"
  };

  const strategicFocusLabels: Record<string, string> = {
    "快速验证": "快速验证(MVP)",
    "用户增长": "用户增长",
    "系统稳定": "系统稳定",
    "商业变现": "商业变现"
  };

  const hasSystemContext = systemContext && (
    systemContext.userScale || 
    systemContext.devResources || 
    systemContext.strategicFocus
  );

  return (
    <div
      onClick={onClick}
      className={cn(
        "rounded-lg border border-border bg-card p-4 cursor-pointer",
        "hover:border-primary/50 hover:shadow-md transition-all",
        "space-y-3"
      )}
    >
      {/* 头部 */}
      <div className="flex items-start justify-between gap-2">
        <div className="flex items-center gap-2 flex-1 min-w-0">
          <div className="w-10 h-10 rounded-lg bg-primary/10 flex items-center justify-center flex-shrink-0">
            <FileText className="w-5 h-5 text-primary" />
          </div>
          <div className="flex-1 min-w-0">
            <h3 className="text-sm font-semibold truncate">{prdTitle}</h3>
            <div className="flex items-center gap-2 mt-0.5 flex-wrap">
              <p className="text-xs text-muted-foreground">版本 1.0</p>
              {/* 大模型标签 - 灰蓝色 */}
              {llmModel && (
                <span className="text-xs px-1.5 py-0.5 rounded bg-slate-200 text-slate-700 font-medium">
                  {llmModel}
                </span>
              )}
              {/* 模式标签 - 浅蓝色 */}
              {mode && (
                <span className="text-xs px-1.5 py-0.5 rounded bg-blue-100 text-blue-700 font-medium">
                  {mode}
                </span>
              )}
              {/* 分析模型标签 - 浅绿色 */}
              {priorityModel && (
                <span className="text-xs px-1.5 py-0.5 rounded bg-green-100 text-green-700 font-medium">
                  {priorityModel}
                </span>
              )}
            </div>
            {/* 高级配置（如果存在） */}
            {hasSystemContext && (
              <div className="mt-2 pt-2 border-t border-border/50 space-y-1">
                <div className="text-xs font-semibold text-muted-foreground">高级配置</div>
                <div className="flex flex-wrap gap-1.5">
                  {systemContext.userScale && (
                    <span className="text-xs px-1.5 py-0.5 rounded bg-slate-100 text-slate-600">
                      用户规模: {userScaleLabels[systemContext.userScale] || systemContext.userScale}
                    </span>
                  )}
                  {systemContext.devResources && (
                    <span className="text-xs px-1.5 py-0.5 rounded bg-slate-100 text-slate-600">
                      开发资源: {devResourcesLabels[systemContext.devResources] || systemContext.devResources}
                    </span>
                  )}
                  {systemContext.strategicFocus && (
                    <span className="text-xs px-1.5 py-0.5 rounded bg-slate-100 text-slate-600">
                      战略重点: {strategicFocusLabels[systemContext.strategicFocus] || systemContext.strategicFocus}
                    </span>
                  )}
                </div>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* 概述 */}
      <p className="text-xs text-muted-foreground line-clamp-2">{overview}</p>

      {/* 统计信息 */}
      <div className="flex items-center gap-4 pt-2 border-t border-border">
        <div className="flex items-center gap-1.5">
          <Calendar className="w-3.5 h-3.5 text-muted-foreground" />
          <span className="text-xs text-muted-foreground">
            {new Date(createdAt).toLocaleString("zh-CN", {
              month: "short",
              day: "numeric",
              hour: "2-digit",
              minute: "2-digit",
            })}
          </span>
        </div>
        <div className="flex items-center gap-1.5">
          <Target className="w-3.5 h-3.5 text-muted-foreground" />
          <span className="text-xs text-muted-foreground">
            {requirementsCount} 个需求
          </span>
        </div>
        <div className="flex items-center gap-1.5">
          <AlertCircle className="w-3.5 h-3.5 text-muted-foreground" />
          <span className="text-xs text-muted-foreground">
            {painPointsCount} 个痛点
          </span>
        </div>
      </div>
    </div>
  );
}
