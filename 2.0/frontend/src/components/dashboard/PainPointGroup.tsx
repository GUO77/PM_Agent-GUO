import { useState, useMemo } from "react";
import { GripVertical, ArrowRight, CheckCircle2 } from "lucide-react";
import { PainPoint, FunctionalRequirement } from "@/data/mockData";
import { cn } from "@/lib/utils";
import { Checkbox } from "@/components/ui/checkbox";
import { parseIPO } from "@/utils/ipoParser";
// 移除验收标准分类验证（后端已保证数据完整性）

interface PainPointGroupProps {
  painPoint: PainPoint;
  functionalRequirements: FunctionalRequirement[];
  index: number;
  onPainPointCheckChange: (painPointId: string, checked: boolean) => void;
  onRequirementCheckChange: (requirementId: string, checked: boolean) => void;
  onDragStart?: (painPointId: string) => void;
  onDragEnd?: () => void;
  isDragging?: boolean;
  // 拖拽属性（从useSortable传递）
  attributes?: any;
  listeners?: any;
}

export function PainPointGroup({
  painPoint,
  functionalRequirements,
  index,
  onPainPointCheckChange,
  onRequirementCheckChange,
  onDragStart,
  onDragEnd,
  isDragging = false,
  attributes,
  listeners,
}: PainPointGroupProps) {
  // 计算痛点的勾选状态（全选/半选/未选）
  const painPointCheckState = useMemo(() => {
    const relatedReqs = functionalRequirements.filter(
      (req) => req.related_pain_point_id === painPoint.id
    );
    if (relatedReqs.length === 0) {
      return painPoint.checked !== false ? "checked" : "unchecked";
    }
    const checkedCount = relatedReqs.filter((req) => req.checked !== false).length;
    if (checkedCount === 0) return "unchecked";
    if (checkedCount === relatedReqs.length) return "checked";
    return "indeterminate"; // 半选
  }, [functionalRequirements, painPoint.id, painPoint.checked]);

  // 处理痛点勾选
  const handlePainPointCheck = (checked: boolean) => {
    onPainPointCheckChange(painPoint.id, checked);
  };

  // 处理需求勾选
  const handleRequirementCheck = (requirementId: string, checked: boolean) => {
    onRequirementCheckChange(requirementId, checked);
  };

  const priorityColors = {
    P0: { bg: "bg-red-50", border: "border-red-200", badge: "bg-red-500 text-white" },
    P1: { bg: "bg-orange-50", border: "border-orange-200", badge: "bg-orange-500 text-white" },
    P2: { bg: "bg-green-50", border: "border-green-200", badge: "bg-green-500 text-white" },
  };
  const colors = priorityColors[painPoint.priority] || priorityColors.P2;

  // 获取该痛点下的功能需求，按score降序排列
  const relatedRequirements = useMemo(() => {
    return functionalRequirements
      .filter((req) => req.related_pain_point_id === painPoint.id)
      .sort((a, b) => {
        // 按score降序排列（如果有score）
        const scoreA = a.score ?? 0;
        const scoreB = b.score ?? 0;
        return scoreB - scoreA;
      });
  }, [functionalRequirements, painPoint.id]);

  return (
    <div
      className={cn(
        "rounded-lg border transition-all",
        colors.bg,
        colors.border,
        isDragging && "opacity-50"
      )}
    >
      {/* 痛点卡片头部 */}
      <div className="p-3 border-b border-border/50">
        <div className="flex items-center gap-2">
          {/* 拖拽手柄 */}
          {listeners && attributes && (
            <div
              {...listeners}
              {...attributes}
              className="cursor-move text-muted-foreground hover:text-foreground"
            >
              <GripVertical className="w-4 h-4" />
            </div>
          )}

          {/* 勾选框（支持半选状态） */}
          <Checkbox
            checked={painPointCheckState === "checked"}
            onCheckedChange={handlePainPointCheck}
            indeterminate={painPointCheckState === "indeterminate"}
            className={cn(
              painPointCheckState === "indeterminate" && "bg-primary border-primary"
            )}
          />

          {/* 优先级标签 */}
          <span className={cn("px-2 py-0.5 rounded text-xs font-bold", colors.badge)}>
            {painPoint.priority}
          </span>

          {/* 痛点ID */}
          <span className="text-xs text-muted-foreground font-mono">{painPoint.id}</span>

          {/* 痛点描述 */}
          <span className="text-sm font-medium text-foreground flex-1">{painPoint.pain_point}</span>
          
          {/* 评分显示（如果有） */}
          {painPoint.ice_score && (
            <span className="text-xs text-muted-foreground">
              评分: {((painPoint.ice_score.impact || 0) * (painPoint.ice_score.confidence || 0) * (painPoint.ice_score.ease || 0)).toFixed(0)}
            </span>
          )}
          {painPoint.rice_score && (
            <span className="text-xs text-muted-foreground">
              评分: {painPoint.rice_score.reach && painPoint.rice_score.impact && painPoint.rice_score.confidence && painPoint.rice_score.effort
                ? ((painPoint.rice_score.reach * painPoint.rice_score.impact * (painPoint.rice_score.confidence / 100)) / painPoint.rice_score.effort).toFixed(1)
                : 'N/A'}
            </span>
          )}
        </div>
      </div>

      {/* 功能需求列表（按score降序） */}
      {relatedRequirements.length > 0 && (
        <div className="p-3 space-y-2 bg-background/50">
          <div className="text-xs font-semibold text-muted-foreground mb-2">
            关联功能需求 ({relatedRequirements.length}个)
          </div>
          {relatedRequirements.map((req) => {
            const reqPriorityColors = {
              P0: { badge: "bg-red-500 text-white" },
              P1: { badge: "bg-orange-500 text-white" },
              P2: { badge: "bg-green-500 text-white" },
            };
            const reqColors = reqPriorityColors[req.priority] || reqPriorityColors.P2;

            // 解析IPO结构
            const ipoParts = parseIPO(req.description);
            const reqType = req.type || "功能性";
            const typeColor = reqType === "功能性" ? "bg-blue-100 text-blue-700 border-blue-200" : "bg-purple-100 text-purple-700 border-purple-200";

            return (
              <div
                key={req.id}
                className="flex items-start gap-2 p-3 rounded border border-border/50 bg-card space-y-2"
              >
                {/* 需求勾选框 */}
                <Checkbox
                  checked={req.checked !== false}
                  onCheckedChange={(checked) => handleRequirementCheck(req.id, checked as boolean)}
                  className="mt-0.5"
                />

                <div className="flex-1 min-w-0 space-y-2">
                  {/* 需求头部：ID、名称、标签 */}
                  <div className="flex items-center gap-2 flex-wrap">
                    <span className="text-xs font-mono text-primary">{req.id}</span>
                    <span className="text-sm font-medium text-foreground">{req.name}</span>
                    <span className={cn("px-1.5 py-0.5 rounded text-xs font-bold", reqColors.badge)}>
                      {req.priority}
                    </span>
                    {/* 需求类型标签 */}
                    <span className={cn("px-1.5 py-0.5 rounded text-xs font-medium border", typeColor)}>
                      {reqType}
                    </span>
                    {req.score !== undefined && (
                      <span className="text-xs text-muted-foreground">
                        评分: {req.score.toFixed(2)}
                      </span>
                    )}
                  </div>

                  {/* IPO结构展示 */}
                  {ipoParts.input || ipoParts.process || ipoParts.output ? (
                    <div className="space-y-2 text-xs">
                      {ipoParts.input && (
                        <div>
                          <div className="flex items-center gap-1.5 mb-1">
                            <span className="font-semibold" style={{ color: '#0F1729' }}>输入</span>
                            <ArrowRight className="w-3 h-3" style={{ color: '#0F1729' }} />
                          </div>
                          <p style={{ color: '#0F1729' }}>{ipoParts.input}</p>
                        </div>
                      )}
                      {ipoParts.process && (
                        <div>
                          <div className="flex items-center gap-1.5 mb-1">
                            <span className="font-semibold" style={{ color: '#0F1729' }}>处理</span>
                            <ArrowRight className="w-3 h-3" style={{ color: '#0F1729' }} />
                          </div>
                          <p style={{ color: '#0F1729' }}>{ipoParts.process}</p>
                        </div>
                      )}
                      {ipoParts.output && (
                        <div>
                          <div className="flex items-center gap-1.5 mb-1">
                            <span className="font-semibold" style={{ color: '#0F1729' }}>输出</span>
                          </div>
                          <p style={{ color: '#0F1729' }}>{ipoParts.output}</p>
                        </div>
                      )}
                    </div>
                  ) : (
                    // 如果无法解析IPO，显示原始描述
                    <p className="text-xs text-muted-foreground">{req.description}</p>
                  )}

                  {/* 验收标准（纯文本列表，后端已保证包含成功和异常场景） */}
                  {req.acceptance_criteria && req.acceptance_criteria.length > 0 && (
                    <div className="mt-2 pt-2 border-t border-border/50 space-y-1.5">
                      <div className="text-xs font-semibold text-muted-foreground mb-1">验收标准</div>
                      {req.acceptance_criteria.map((criteria, idx) => (
                        <div key={idx} className="flex items-start gap-2 text-xs p-1.5 rounded border border-border bg-muted/30">
                          <CheckCircle2 className="w-3 h-3 text-muted-foreground flex-shrink-0 mt-0.5" />
                          <span className="whitespace-pre-wrap flex-1" style={{ color: '#0F1729' }}>
                            {criteria}
                          </span>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
