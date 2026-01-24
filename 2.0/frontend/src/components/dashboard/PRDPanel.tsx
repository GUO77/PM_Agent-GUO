import { Download, X, ChevronDown, FileText, FileJson, FileCode } from "lucide-react";
import { PRDDocument, AnalysisResult, PainPoint, FunctionalRequirement } from "@/data/mockData";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { Button } from "@/components/ui/button";
import { BookOpen, Users, ListChecks, CheckCircle2 } from "lucide-react";
import { cn } from "@/lib/utils";
import { toast } from "@/hooks/use-toast";
import { generatePDF, downloadFile, AnalysisResult as APIAnalysisResult, APIError } from "@/lib/api";
import { useState, useMemo, useCallback, useEffect } from "react";
import { PainPointGroup } from "./PainPointGroup";
import { SortablePainPointGroup } from "./SortablePainPointGroup";
import {
  DndContext,
  closestCenter,
  KeyboardSensor,
  PointerSensor,
  useSensor,
  useSensors,
  DragEndEvent,
} from "@dnd-kit/core";
import {
  arrayMove,
  SortableContext,
  sortableKeyboardCoordinates,
  verticalListSortingStrategy,
} from "@dnd-kit/sortable";

interface PRDPanelProps {
  prd: PRDDocument | null;
  analysisData: AnalysisResult | null;
  isVisible: boolean;
  onClose?: () => void;
}

export function PRDPanel({ prd, analysisData, isVisible, onClose }: PRDPanelProps) {
  const [isGeneratingPDF, setIsGeneratingPDF] = useState(false);
  
  // 🔴 层级视图状态管理：痛点排序和勾选状态
  const [painPointsState, setPainPointsState] = useState<PainPoint[]>([]);
  const [requirementsState, setRequirementsState] = useState<FunctionalRequirement[]>([]);
  
  // 初始化状态：从analysisData加载，设置display_order和checked
  useEffect(() => {
    if (analysisData?.analysis_summary && prd?.functional_requirements) {
      // 初始化痛点：按优先级排序，设置display_order和checked
      const sortedPainPoints = [...analysisData.analysis_summary].sort((a, b) => {
        const priorityOrder = { P0: 0, P1: 1, P2: 2 };
        return (priorityOrder[a.priority] ?? 2) - (priorityOrder[b.priority] ?? 2);
      });
      
      const initializedPainPoints = sortedPainPoints.map((pp, idx) => ({
        ...pp,
        display_order: pp.display_order ?? idx, // 如果已有display_order则保留，否则使用索引
        checked: pp.checked !== false, // 默认true
      }));
      
      // 初始化功能需求：设置checked（默认跟随父级）
      const initializedRequirements = prd.functional_requirements.map((req) => ({
        ...req,
        checked: req.checked !== false, // 默认true
      }));
      
      setPainPointsState(initializedPainPoints);
      setRequirementsState(initializedRequirements);
    }
  }, [analysisData, prd]);
  
  // 拖拽传感器
  const sensors = useSensors(
    useSensor(PointerSensor),
    useSensor(KeyboardSensor, {
      coordinateGetter: sortableKeyboardCoordinates,
    })
  );
  
  // 处理痛点拖拽结束
  const handleDragEnd = useCallback((event: DragEndEvent) => {
    const { active, over } = event;
    if (!over || active.id === over.id) return;
    
    setPainPointsState((items) => {
      const oldIndex = items.findIndex((item) => item.id === active.id);
      const newIndex = items.findIndex((item) => item.id === over.id);
      const newItems = arrayMove(items, oldIndex, newIndex);
      
      // 更新display_order
      return newItems.map((item, idx) => ({
        ...item,
        display_order: idx,
      }));
    });
  }, []);
  
  // 处理痛点勾选变化（父控子）
  const handlePainPointCheckChange = useCallback((painPointId: string, checked: boolean) => {
    setPainPointsState((prev) =>
      prev.map((pp) => (pp.id === painPointId ? { ...pp, checked } : pp))
    );
    
    // 同步更新该痛点下的所有功能需求
    setRequirementsState((prev) =>
      prev.map((req) =>
        req.related_pain_point_id === painPointId ? { ...req, checked } : req
      )
    );
  }, []);
  
  // 处理功能需求勾选变化（子影响父）
  const handleRequirementCheckChange = useCallback((requirementId: string, checked: boolean) => {
    setRequirementsState((prev) => {
      const updated = prev.map((req) => (req.id === requirementId ? { ...req, checked } : req));
      
      // 检查父级痛点的勾选状态（使用更新后的状态）
      const requirement = updated.find((req) => req.id === requirementId);
      if (requirement?.related_pain_point_id) {
        const relatedReqs = updated.filter(
          (req) => req.related_pain_point_id === requirement.related_pain_point_id
        );
        const checkedCount = relatedReqs.filter((req) => req.checked !== false).length;
        const totalCount = relatedReqs.length;
        
        // 更新痛点勾选状态
        setPainPointsState((ppPrev) =>
          ppPrev.map((pp) => {
            if (pp.id === requirement.related_pain_point_id) {
              // 如果所有子需求都勾选，痛点也勾选；如果都没有勾选，痛点也不勾选；否则保持当前状态（半选）
              if (checkedCount === totalCount && totalCount > 0) {
                return { ...pp, checked: true };
              } else if (checkedCount === 0) {
                return { ...pp, checked: false };
              }
              // 半选状态：checked保持原值，但会在UI中显示为indeterminate
            }
            return pp;
          })
        );
      }
      
      return updated;
    });
  }, []);

  // 🔴 所见即所得导出：从前端State读取数据
  const getFilteredAndSortedData = useCallback(() => {
    if (!analysisData || !prd) return null;
    
    // Step 1: 按display_order排序痛点
    const sortedPainPoints = [...painPointsState].sort((a, b) => {
      const orderA = a.display_order ?? 999;
      const orderB = b.display_order ?? 999;
      return orderA - orderB;
    });
    
    // Step 2: 过滤和排序功能需求
    const filteredRequirements: FunctionalRequirement[] = [];
    
    sortedPainPoints.forEach((pp) => {
      // 如果痛点未勾选，跳过整个痛点
      if (pp.checked === false) return;
      
      // 获取该痛点下的功能需求
      const relatedReqs = requirementsState
        .filter((req) => req.related_pain_point_id === pp.id && req.checked !== false)
        .sort((a, b) => {
          // 按score降序排列
          const scoreA = a.score ?? 0;
          const scoreB = b.score ?? 0;
          return scoreB - scoreA;
        });
      
      filteredRequirements.push(...relatedReqs);
    });
    
    // 构建导出数据
    return {
      ...analysisData,
      analysis_summary: sortedPainPoints.filter((pp) => pp.checked !== false),
      generated_prd: {
        ...prd,
        functional_requirements: filteredRequirements,
      },
    };
  }, [analysisData, prd, painPointsState, requirementsState]);
  
  const handleDownloadJSON = () => {
    const filteredData = getFilteredAndSortedData();
    if (!filteredData) return;

    const jsonString = JSON.stringify(filteredData, null, 2);
    const blob = new Blob([jsonString], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = "pm-agent-analysis.json";
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);

    toast({
      title: "下载完成",
      description: "分析数据已导出为 JSON 格式",
    });
  };

  const handleDownloadPDF = async () => {
    // 🔴 所见即所得导出：使用过滤后的数据
    const filteredData = getFilteredAndSortedData();
    if (!filteredData) return;

    setIsGeneratingPDF(true);
    try {
      // 转换前端数据格式到API格式（使用过滤后的数据）
      const apiData: APIAnalysisResult = {
        product_mode: filteredData.product_mode || "ToC",
        analysis_summary: filteredData.analysis_summary.map((pp) => {
          // 处理RICE评分，确保符合后端模型要求
          let riceScoreData: any = null;
          if (pp.rice_score) {
            const rs = pp.rice_score;
            // 确保impact在1-3范围内，如果超出则限制
            const impact = Math.min(Math.max(rs.impact || 1, 1), 3);
            riceScoreData = {
              reach: Math.round(rs.reach || 0),
              impact: Math.round(impact),
              confidence: Math.round(rs.confidence || 0),
              effort: Math.round(rs.effort || 1),
            };
            // 不包含score字段，因为它是计算属性
          }
          
          return {
            pain_point: pp.pain_point,
            root_cause: pp.root_cause,
            scenario: pp.scenario,
            priority: pp.priority,
            rice_score: riceScoreData ? {
              reach: riceScoreData.reach,
              impact: riceScoreData.impact,
              confidence: riceScoreData.confidence,
              effort: riceScoreData.effort,
            } : undefined,
            rice_score_structured: riceScoreData,
          };
        }),
        generated_prd: {
          title: filteredData.generated_prd.title,
          background: filteredData.generated_prd.background,
          background_structured: filteredData.generated_prd.background_structured,
          user_stories: filteredData.generated_prd.user_stories,
          user_stories_structured: filteredData.generated_prd.user_stories_structured,
          functional_requirements: filteredData.generated_prd.functional_requirements.map((req) => ({
            id: req.id,
            name: req.name,
            description: req.description,
            acceptance_criteria: req.acceptance_criteria || [], // 必须是数组
            priority: req.priority,
            type: req.type || "功能性",  // 新增type字段，默认为"功能性"
            related_user_story_id: req.related_user_story_id,
            related_pain_point_id: req.related_pain_point_id,
            dependencies: req.dependencies || [],
          })),
          acceptance_criteria: filteredData.generated_prd.acceptance_criteria,
          acceptance_criteria_structured: filteredData.generated_prd.acceptance_criteria_structured,
          data_metrics: filteredData.generated_prd.data_metrics,
        },
      };

      const blob = await generatePDF(apiData, filteredData.analysis_summary.length);
      downloadFile(blob, `prd_report_${prd.title.replace(/\s+/g, '_')}.pdf`);

      toast({
        title: "✅ PDF生成成功",
        description: "PRD报告已导出为PDF格式",
      });
    } catch (error) {
      console.error("PDF generation error:", error);
    toast({
        title: "❌ PDF生成失败",
        description:
          error instanceof APIError
            ? error.message
            : "生成PDF时出错，请稍后重试",
        variant: "destructive",
      });
    } finally {
      setIsGeneratingPDF(false);
    }
  };

  const formatBackgroundText = (text: string): string => {
    if (!text) return "";
    // 去除HTML标签和Markdown链接
    let cleaned = text.replace(/<[^>]*>/g, '').replace(/\[([^\]]+)\]\([^\)]+\)/g, '$1');
    // 匹配数字+标点（如"1、"、"1."等）并在前面添加换行
    cleaned = cleaned.replace(/(\d+[、。\.])/g, '\n$1');
    // 去除开头的换行
    cleaned = cleaned.replace(/^\n+/, '');
    // 将多个连续换行合并为一个
    cleaned = cleaned.replace(/\n+/g, '\n');
    return cleaned;
  };

  const formatToMarkdown = (): string => {
    // 🔴 所见即所得导出：使用过滤后的数据
    const filteredData = getFilteredAndSortedData();
    if (!filteredData) return "";
    
    const prd = filteredData.generated_prd;
    const analysisData = filteredData;

    let md = `# ${prd.title}\n\n`;
    md += `**产品需求文档 (PRD)**\n\n`;
    md += `生成时间: ${new Date().toLocaleString('zh-CN')}\n\n`;
    md += `---\n\n`;

    // 执行摘要
    md += `## 执行摘要\n\n`;
    md += `本文档基于 ${analysisData.analysis_summary.length} 条用户反馈自动生成。\n\n`;
    const p0Count = analysisData.analysis_summary.filter(pp => pp.priority === 'P0').length;
    const p1Count = analysisData.analysis_summary.filter(pp => pp.priority === 'P1').length;
    const p2Count = analysisData.analysis_summary.filter(pp => pp.priority === 'P2').length;
    md += `识别出 **${analysisData.analysis_summary.length}** 个核心痛点，其中P0级别${p0Count}个，P1级别${p1Count}个，P2级别${p2Count}个。\n\n`;
    md += `---\n\n`;

    // 需求背景
    md += `## 需求背景\n\n`;
    if (prd.background_structured) {
      md += `### 问题描述\n\n`;
      md += `${formatBackgroundText(prd.background_structured.problem)}\n\n`;
      md += `### 业务影响\n\n`;
      md += `${formatBackgroundText(prd.background_structured.impact)}\n\n`;
      md += `### 数据支撑\n\n`;
      md += `${formatBackgroundText(prd.background_structured.data)}\n\n`;
      md += `**数据来源：** ${prd.background_structured.data_source}\n\n`;
    } else {
      md += `${prd.background}\n\n`;
    }
    md += `---\n\n`;

    // 痛点分析（使用过滤后的数据，按display_order排序）
    md += `## 痛点分析\n\n`;
    const sortedPainPoints = [...analysisData.analysis_summary].sort((a, b) => {
      // 优先按display_order排序，如果没有则按优先级排序
      const orderA = a.display_order ?? 999;
      const orderB = b.display_order ?? 999;
      if (orderA !== orderB) {
        return orderA - orderB;
      }
      const priorityOrder = { P0: 0, P1: 1, P2: 2 };
      return (priorityOrder[a.priority] ?? 2) - (priorityOrder[b.priority] ?? 2);
    });

    sortedPainPoints.forEach((pp, idx) => {
      md += `### ${pp.id}: ${pp.pain_point}\n\n`;
      md += `**优先级：** \`${pp.priority}\`\n\n`;
      md += `**根本原因：** ${pp.root_cause}\n\n`;
      md += `**场景描述：** ${pp.scenario}\n\n`;
      
      // 显示评分
      if (pp.ice_score_structured || pp.ice_score) {
        const ice = pp.ice_score_structured || pp.ice_score;
        if (ice && typeof ice === 'object' && 'impact' in ice) {
          md += `**ICE评分：**\n\n`;
          md += `| 指标 | 分值 |\n`;
          md += `|------|------|\n`;
          md += `| 影响力 (Impact) | ${ice.impact}/10 |\n`;
          md += `| 信心指数 (Confidence) | ${ice.confidence}/10 |\n`;
          md += `| 容易程度 (Ease) | ${ice.ease}/10 |\n`;
          if ('score' in ice && ice.score) {
            md += `| 总分 | ${ice.score} |\n`;
          }
          md += `\n`;
        }
      }
      if (pp.rice_score_structured || pp.rice_score) {
        const rice = pp.rice_score_structured || pp.rice_score;
        if (rice && typeof rice === 'object' && 'reach' in rice) {
          md += `**RICE评分：**\n\n`;
          md += `| 指标 | 数值 |\n`;
          md += `|------|------|\n`;
          md += `| 覆盖面 (Reach) | ${rice.reach} |\n`;
          md += `| 影响程度 (Impact) | ${rice.impact} |\n`;
          md += `| 信心指数 (Confidence) | ${rice.confidence}% |\n`;
          md += `| 工作量 (Effort) | ${rice.effort} 人月 |\n`;
          if ('score' in rice && rice.score) {
            md += `| 总分 | ${rice.score.toFixed(2)} |\n`;
          }
          md += `\n`;
        }
      }
      md += `\n`;
    });
    md += `---\n\n`;

    // 用户故事
    md += `## 用户故事\n\n`;
    const userStories = prd.user_stories_structured && prd.user_stories_structured.length > 0
      ? prd.user_stories_structured
      : prd.user_stories.map((story, idx) => ({
          id: idx,
          story,
          priority: "P2" as const,
        }));

    userStories.forEach((storyItem, idx) => {
      const story = typeof storyItem === 'string' ? storyItem : storyItem.story;
      const priority = typeof storyItem === 'string' ? "P2" : storyItem.priority;
      const relatedPainPoint = typeof storyItem === 'string' ? undefined : storyItem.related_pain_point_id;
      
      md += `${idx + 1}. **[\`${priority}\`]** ${story}\n`;
      if (relatedPainPoint) {
        md += `   - 关联痛点: ${relatedPainPoint}\n`;
      }
      md += `\n`;
    });
    md += `---\n\n`;

    // 功能需求（使用过滤后的数据，按痛点分组显示）
    md += `## 功能需求清单\n\n`;
    md += `| ID | 需求名称 | 类型 | 优先级 |\n`;
    md += `|----|---------|------|--------|\n`;
    
    prd.functional_requirements.forEach((req) => {
      md += `| ${req.id} | ${req.name} | ${req.type || '功能性'} | \`${req.priority}\` |\n`;
    });
    md += `\n`;

    // 详细功能需求（按痛点分组，使用过滤后的数据）
    sortedPainPoints.forEach((pp) => {
      const relatedReqs = prd.functional_requirements.filter(
        (req) => req.related_pain_point_id === pp.id
      );
      if (relatedReqs.length > 0) {
        md += `### 痛点 ${pp.id}: ${pp.pain_point}\n\n`;
        relatedReqs
          .sort((a, b) => {
            // 按score降序排列
            const scoreA = a.score ?? 0;
            const scoreB = b.score ?? 0;
            return scoreB - scoreA;
          })
          .forEach((req) => {
            md += `#### ${req.id}: ${req.name}\n\n`;
            md += `**优先级：** \`${req.priority}\` | **类型：** ${req.type || '功能性'}\n\n`;
            
            // 描述：支持输入/处理/输出格式
            if (req.description.includes('输入：') || req.description.includes('处理：') || req.description.includes('输出：')) {
              const parts = req.description.split(/(输入：|处理：|输出：)/);
              parts.forEach((part, idx) => {
                if (part === '输入：' || part === '处理：' || part === '输出：') {
                  md += `**${part}**\n\n`;
                } else if (part.trim()) {
                  md += `${part.trim()}\n\n`;
                }
              });
            } else {
              md += `${req.description}\n\n`;
            }

            // 验收标准
            if (req.acceptance_criteria && req.acceptance_criteria.length > 0) {
              md += `**验收标准：**\n\n`;
              req.acceptance_criteria.forEach((criteria, idx) => {
                const cleaned = criteria.replace(/<[^>]*>/g, '')
                  .replace(/\[([^\]]+)\]\([^\)]+\)/g, '$1')
                  .replace(/^\d+[\.、•·▪▫]\s*/, '')
                  .trim();
                
                // 检查是否是Gherkin格式
                if (/Given|When|Then/i.test(cleaned)) {
                  md += `${idx + 1}. **Gherkin格式：**\n\n`;
                  cleaned.split('\n').forEach((line) => {
                    if (line.trim()) {
                      if (/^Given/i.test(line.trim())) {
                        md += `   - **Given** ${line.replace(/^Given\s+/i, '').trim()}\n`;
                      } else if (/^When/i.test(line.trim())) {
                        md += `   - **When** ${line.replace(/^When\s+/i, '').trim()}\n`;
                      } else if (/^Then/i.test(line.trim())) {
                        md += `   - **Then** ${line.replace(/^Then\s+/i, '').trim()}\n`;
                      } else {
                        md += `   - ${line.trim()}\n`;
                      }
                    }
                  });
                  md += `\n`;
                } else {
                  md += `${idx + 1}. ${cleaned}\n\n`;
                }
              });
            }

            // 关联信息
            if (req.related_user_story_id !== undefined || req.related_pain_point_id || (req.dependencies && req.dependencies.length > 0)) {
              md += `**关联信息：**\n\n`;
              if (req.related_user_story_id !== undefined) {
                md += `- 用户故事: #${req.related_user_story_id + 1}\n`;
              }
              if (req.related_pain_point_id) {
                md += `- 痛点: ${req.related_pain_point_id}\n`;
              }
              if (req.dependencies && req.dependencies.length > 0) {
                md += `- 依赖: ${req.dependencies.join(', ')}\n`;
              }
              md += `\n`;
            }
            md += `\n`;
          });
        md += `---\n\n`;
      }
    });

    // 验收标准
    md += `## 验收标准\n\n`;
    if (prd.acceptance_criteria_structured && prd.acceptance_criteria_structured.length > 0) {
      const globalCriteria = prd.acceptance_criteria_structured.filter(c => c.is_global);
      if (globalCriteria.length > 0) {
        md += `### 总体验收标准\n\n`;
        globalCriteria.forEach((criterion, idx) => {
          md += `${idx + 1}. **[\`${criterion.priority}\`]** ${criterion.criterion.replace(/<[^>]*>/g, '').replace(/\[([^\]]+)\]\([^\)]+\)/g, '$1')}\n`;
        });
        md += `\n`;
      }
      md += `### 功能级验收标准\n\n`;
      md += `功能级验收标准已在功能需求清单中列出，此处不再重复。\n\n`;
    } else if (prd.acceptance_criteria && prd.acceptance_criteria.length > 0) {
      prd.acceptance_criteria.forEach((criteria, idx) => {
        md += `${idx + 1}. ${criteria.replace(/<[^>]*>/g, '').replace(/\[([^\]]+)\]\([^\)]+\)/g, '$1')}\n`;
      });
      md += `\n`;
    }
    md += `---\n\n`;

    // 数据指标
    if (prd.data_metrics && prd.data_metrics.length > 0) {
      md += `## 数据指标\n\n`;
      md += `需要跟踪以下关键指标：\n\n`;
      prd.data_metrics.forEach((metric, idx) => {
        md += `${idx + 1}、${metric}\n`;
      });
      md += `\n`;
    }

    md += `---\n\n`;
    md += `*本文档由 DeepSeek PM Agent 自动生成*\n`;

    return md;
  };

  const handleDownloadMarkdown = () => {
    if (!prd || !analysisData) return;

    const markdown = formatToMarkdown();
    const blob = new Blob([markdown], { type: "text/markdown;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `prd_report_${prd.title.replace(/\s+/g, '_')}.md`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);

    toast({
      title: "下载完成",
      description: "PRD报告已导出为 Markdown 格式",
    });
  };

  if (!isVisible) {
    return null;
  }

  return (
    <aside className="w-[800px] border-l border-border bg-card flex flex-col h-screen sticky top-0">
      {/* Header - 去掉横线 */}
      <header className="h-14 flex items-center justify-between px-4">
        <div className="flex items-center gap-2">
          <div className="w-6 h-6 rounded bg-muted flex items-center justify-center">
            <FileText className="w-3.5 h-3.5 text-muted-foreground" />
          </div>
          <span className="text-sm font-medium text-foreground truncate max-w-[180px]">
            {prd?.title || "PRD 预览"}
          </span>
        </div>
        <div className="flex items-center gap-2">
          {/* Download Dropdown */}
          <DropdownMenu>
            <DropdownMenuTrigger asChild>
              <Button variant="outline" size="sm" className="gap-1.5 h-8">
                <Download className="w-3.5 h-3.5" />
                <span className="text-xs">下载</span>
                <ChevronDown className="w-3 h-3" />
              </Button>
            </DropdownMenuTrigger>
            <DropdownMenuContent align="end">
              <DropdownMenuItem onClick={handleDownloadJSON} disabled={!analysisData}>
                <FileJson className="w-4 h-4 mr-2" />
                导出 JSON
              </DropdownMenuItem>
              <DropdownMenuItem onClick={handleDownloadMarkdown} disabled={!analysisData || !prd}>
                <FileCode className="w-4 h-4 mr-2" />
                导出 Markdown
              </DropdownMenuItem>
              <DropdownMenuItem 
                onClick={handleDownloadPDF} 
                disabled={!analysisData || isGeneratingPDF}
              >
                {isGeneratingPDF ? (
                  <>
                    <span className="w-4 h-4 border-2 border-current border-t-transparent rounded-full animate-spin mr-2" />
                    生成中...
                  </>
                ) : (
                  <>
                <FileText className="w-4 h-4 mr-2" />
                导出 PDF
                  </>
                )}
              </DropdownMenuItem>
            </DropdownMenuContent>
          </DropdownMenu>
          {onClose && (
            <button
              onClick={onClose}
              className="p-1 rounded hover:bg-muted transition-colors"
            >
              <X className="w-4 h-4 text-muted-foreground" />
            </button>
          )}
        </div>
      </header>

      {/* Content */}
      <div className="flex-1 overflow-y-auto p-4">
        {!prd ? (
          <div className="h-full flex items-center justify-center">
            <div className="text-center text-muted-foreground">
              <FileText className="w-12 h-12 mx-auto mb-3 opacity-30" />
              <p className="text-sm">PRD 文档将在分析完成后显示</p>
            </div>
          </div>
        ) : (
          <div className="space-y-4">
            {/* Document Title */}
            <div className="p-3 rounded-[8px] bg-gradient-to-r from-primary/10 to-blue-500/10 border border-primary/20">
              <h3 className="text-base font-bold text-foreground">{prd.title}</h3>
            </div>

            {/* PRD 结果总结区域 */}
            {analysisData && (
              <div className="p-3 rounded-[8px] bg-muted/30 border border-border">
                <h4 className="text-sm font-semibold text-foreground mb-3">PRD 结果总结</h4>
                <div className="grid grid-cols-2 gap-3 text-sm">
                  <div className="flex items-center gap-2">
                    <span className="text-muted-foreground">核心需求数量:</span>
                    <span className="font-medium text-foreground">
                      {analysisData.generated_prd?.functional_requirements?.length || 0}
                    </span>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="text-muted-foreground">用户痛点数量:</span>
                    <span className="font-medium text-foreground">
                      {analysisData.analysis_summary?.length || 0}
                    </span>
                  </div>
                  {analysisData.model && (
                    <div className="flex items-center gap-2">
                      <span className="text-muted-foreground">大模型:</span>
                      <span className="px-2 py-0.5 rounded bg-slate-200 text-slate-700 text-xs font-medium">
                        {analysisData.model}
                      </span>
                    </div>
                  )}
                  {analysisData.mode && (
                    <div className="flex items-center gap-2">
                      <span className="text-muted-foreground">模式:</span>
                      <span className="px-2 py-0.5 rounded bg-blue-100 text-blue-700 text-xs font-medium">
                        {analysisData.mode}
                      </span>
                    </div>
                  )}
                  {analysisData.priorityModel && (
                    <div className="flex items-center gap-2">
                      <span className="text-muted-foreground">分析模型:</span>
                      <span className="px-2 py-0.5 rounded bg-green-100 text-green-700 text-xs font-medium">
                        {analysisData.priorityModel}
                      </span>
                    </div>
                  )}
                </div>
              </div>
            )}

            <Tabs defaultValue="background" className="w-full">
              <TabsList className="grid w-full grid-cols-5 mb-3">
                <TabsTrigger value="background" className="text-xs p-2">
                  <span className="text-xs">背景</span>
                </TabsTrigger>
                <TabsTrigger value="painpoints" className="text-xs p-2">
                  <span className="text-xs">痛点</span>
                </TabsTrigger>
                <TabsTrigger value="stories" className="text-xs p-2">
                  <span className="text-xs">用户故事</span>
                </TabsTrigger>
                <TabsTrigger value="requirements" className="text-xs p-2">
                  <span className="text-xs">功能需求</span>
                </TabsTrigger>
                <TabsTrigger value="criteria" className="text-xs p-2">
                  <span className="text-xs">验收标准</span>
                </TabsTrigger>
              </TabsList>

              <TabsContent value="painpoints" className="mt-0">
                <div className="space-y-2">
                  <h4 className="text-base font-bold mb-2" style={{ color: '#0F1729' }}>痛点分析</h4>
                  {analysisData?.analysis_summary.map((pp, index) => {
                    const priorityColors = {
                      P0: { bg: 'bg-red-50', border: 'border-red-200', badge: 'bg-red-500 text-white' },
                      P1: { bg: 'bg-orange-50', border: 'border-orange-200', badge: 'bg-orange-500 text-white' },
                      P2: { bg: 'bg-green-50', border: 'border-green-200', badge: 'bg-green-500 text-white' },
                    };
                    const colors = priorityColors[pp.priority] || priorityColors.P2;
                    return (
                      <div
                        key={pp.id}
                        className={cn(
                          "p-3 rounded-[8px] border", colors.bg, colors.border,
                          "opacity-0 animate-fade-in"
                        )}
                        style={{ animationDelay: `${index * 100}ms`, animationFillMode: "forwards" }}
                      >
                        <div className="flex items-center gap-2 mb-2">
                          <span className={cn("px-2 py-0.5 rounded text-xs font-bold", colors.badge)}>
                            {pp.priority}
                          </span>
                          <span className="text-xs text-muted-foreground font-mono">pp-{index + 1}</span>
                          <span className="text-sm font-medium text-foreground">{pp.pain_point}</span>
                        </div>
                        <div className="text-xs text-muted-foreground space-y-1">
                          <p><strong>根因：</strong>{pp.root_cause}</p>
                          <p><strong>场景：</strong>{pp.scenario}</p>
                        </div>
                        {/* ICE/RICE评分显示 - 根据实际数据判断 */}
                        {pp.ice_score && (
                          <div className="mt-2 pt-2 border-t border-border">
                            <p className="text-xs font-semibold text-foreground mb-1">ICE评分:</p>
                            <div className="grid grid-cols-3 gap-2 text-xs">
                              <div>
                                <span className="text-muted-foreground">影响力:</span>
                                <span className="ml-1 font-medium">{pp.ice_score.impact}</span>
                              </div>
                              <div>
                                <span className="text-muted-foreground">信心指数:</span>
                                <span className="ml-1 font-medium">{pp.ice_score.confidence}</span>
                              </div>
                              <div>
                                <span className="text-muted-foreground">容易程度:</span>
                                <span className="ml-1 font-medium">{pp.ice_score.ease}</span>
                              </div>
                            </div>
                            {pp.ice_score.score !== undefined && (
                              <div className="mt-1 text-xs">
                                <span className="text-muted-foreground">ICE总分:</span>
                                <span className="ml-1 font-bold" style={{ color: '#007BFF' }}>
                                  {pp.ice_score.score}
                                </span>
                              </div>
                            )}
                          </div>
                        )}
                        {pp.rice_score && (
                          <div className="mt-2 pt-2 border-t border-border">
                            <p className="text-xs font-semibold text-foreground mb-1">RICE评分:</p>
                            <div className="grid grid-cols-4 gap-2 text-xs">
                              <div>
                                <span className="text-muted-foreground">覆盖面:</span>
                                <span className="ml-1 font-medium">{pp.rice_score.reach}</span>
                              </div>
                              <div>
                                <span className="text-muted-foreground">影响度:</span>
                                <span className="ml-1 font-medium">{pp.rice_score.impact}</span>
                              </div>
                              <div>
                                <span className="text-muted-foreground">信心度:</span>
                                <span className="ml-1 font-medium">{pp.rice_score.confidence}%</span>
                              </div>
                              <div>
                                <span className="text-muted-foreground">成本:</span>
                                <span className="ml-1 font-medium">{pp.rice_score.effort}</span>
                              </div>
                            </div>
                            {pp.rice_score.score !== undefined && (
                              <div className="mt-1 text-xs">
                                <span className="text-muted-foreground">RICE总分:</span>
                                <span className="ml-1 font-bold" style={{ color: '#007BFF' }}>
                                  {pp.rice_score.score.toFixed(2)}
                                </span>
                              </div>
                            )}
                          </div>
                        )}
                      </div>
                    );
                  })}
                </div>
              </TabsContent>

              <TabsContent value="background" className="mt-0">
                <div className="space-y-3">
                  <h4 className="text-base font-bold mb-2" style={{ color: '#0F1729' }}>背景</h4>
                  
                  {/* 结构化背景显示 */}
                  {prd.background_structured ? (
                    <>
                      <div className="p-3 rounded-[8px] bg-muted/30 border border-border">
                        <h5 className="text-sm font-semibold text-foreground mb-2">问题描述</h5>
                        <div className="text-sm text-foreground leading-relaxed">
                          {/* 智能分段：按换行分割，使用"数字、"格式标号，颜色#0F1729，400字重，每个新标号前换行 */}
                          {(() => {
                            const text = prd.background_structured.problem.replace(/<[^>]*>/g, '');
                            // 按换行分割
                            const paragraphs = text.split(/\n+/).filter(p => p.trim());
                            
                            if (paragraphs.length > 0) {
                              return paragraphs.map((para, idx) => {
                                // 去除原有的列表标记（数字、符号等），包括"数字、"格式，以及冗余的标点和符号
                                let cleaned = para.trim()
                                  .replace(/^\d+[\.、•·▪▫]\s*/, '')  // 去除开头的数字+标点
                                  .replace(/^[•·▪▫]\s*/, '')  // 去除开头的符号
                                  .replace(/^[、，。]\s*/, '')  // 去除开头的标点
                                  .replace(/\s*[、，。]\s*$/, '')  // 去除结尾的标点
                                  .replace(/\s*\.\s*\./g, '.')  // 去除连续的句号
                                  .replace(/^\.\s*/, '');  // 去除开头的句号
                                // 确保每个段落都有内容
                                if (!cleaned || cleaned.length < 2) return null;
                                
                                return (
                                  <p key={idx} className="mb-2">
                                    <span style={{ color: '#0F1729', fontWeight: 400 }}>{idx + 1}、</span>{' '}
                                    {cleaned}
                                  </p>
                                );
                              }).filter(Boolean);
                            }
                            // 如果没有换行，作为单个段落显示
                            return <p>{text}</p>;
                          })()}
                        </div>
                      </div>
                      
                      <div className="p-3 rounded-[8px] bg-muted/30 border border-border">
                        <h5 className="text-sm font-semibold text-foreground mb-2">业务影响</h5>
                        <div className="text-sm text-foreground leading-relaxed">
                          {/* 智能分段：按换行分割，使用"数字、"格式标号，颜色#0F1729，400字重，每个新标号前换行 */}
                          {(() => {
                            let text = prd.background_structured.impact.replace(/<[^>]*>/g, '');
                            // 清理多余的符号（如开头的点号、多余的句号等）
                            text = text.replace(/^[\d\.、•·▪▫]\s*/, ''); // 去除开头的数字和符号
                            text = text.replace(/\s*\.\s*\./g, '.'); // 去除连续的句号
                            text = text.replace(/^\.\s*/, ''); // 去除开头的句号
                            
                            // 按换行分割
                            const paragraphs = text.split(/\n+/).filter(p => p.trim());
                            
                            if (paragraphs.length > 0) {
                              return paragraphs.map((para, idx) => {
                                // 去除原有的列表标记（数字、符号等），包括"数字、"格式，以及冗余的标点和符号
                                let cleaned = para.trim()
                                  .replace(/^\d+[\.、•·▪▫]\s*/, '')  // 去除开头的数字+标点
                                  .replace(/^[•·▪▫]\s*/, '')  // 去除开头的符号
                                  .replace(/^[、，。]\s*/, '')  // 去除开头的标点
                                  .replace(/\s*[、，。]\s*$/, '')  // 去除结尾的标点
                                  .replace(/\s*\.\s*\./g, '.')  // 去除连续的句号
                                  .replace(/^\.\s*/, '');  // 去除开头的句号
                                // 确保每个段落都有内容
                                if (!cleaned || cleaned.length < 2) return null;
                                
                                return (
                                  <p key={idx} className="mb-2">
                                    <span style={{ color: '#0F1729', fontWeight: 400 }}>{idx + 1}、</span>{' '}
                                    {cleaned}
                                  </p>
                                );
                              }).filter(Boolean);
                            }
                            // 如果没有换行，作为单个段落显示
                            return <p>{text}</p>;
                          })()}
                        </div>
                      </div>
                      
                      <div className="p-3 rounded-[8px] bg-muted/30 border border-border">
                        <h5 className="text-sm font-semibold text-foreground mb-2">数据支撑</h5>
                        <div className="text-sm text-foreground leading-relaxed">
                          {/* 智能分段：按换行分割，使用"数字、"格式标号，颜色#0F1729，400字重，每个新标号前换行，高亮显示关键指标数值（使用主色蓝色） */}
                          {(() => {
                            const text = prd.background_structured.data.replace(/<[^>]*>/g, '');
                            // 按换行分割
                            const paragraphs = text.split(/\n+/).filter(p => p.trim());
                            
                            if (paragraphs.length > 0) {
                              return paragraphs.map((para, idx) => {
                                // 去除原有的列表标记（数字、符号等），包括"数字、"格式，以及冗余的标点和符号
                                let cleaned = para.trim()
                                  .replace(/^\d+[\.、•·▪▫]\s*/, '')  // 去除开头的数字+标点
                                  .replace(/^[•·▪▫]\s*/, '')  // 去除开头的符号
                                  .replace(/^[、，。]\s*/, '')  // 去除开头的标点
                                  .replace(/\s*[、，。]\s*$/, '')  // 去除结尾的标点
                                  .replace(/\s*\.\s*\./g, '.')  // 去除连续的句号
                                  .replace(/^\.\s*/, '');  // 去除开头的句号
                                // 确保每个段落都有内容
                                if (!cleaned || cleaned.length < 2) return null;
                                
                                // 高亮显示关键指标数值（使用主色蓝色），标号用#0F1729
                                const parts = cleaned.split(/(\d+[%\.]?\d*)/g);
                                
                                return (
                                  <p key={idx} className="mb-2">
                                    <span style={{ color: '#0F1729', fontWeight: 400 }}>{idx + 1}、</span>{' '}
                                    {parts.map((part, partIdx) => {
                                      // 匹配数字和百分比（关键指标数值用蓝色）
                                      if (/^\d+[%\.]?\d*$/.test(part)) {
                                        return (
                                          <span key={partIdx} style={{ color: '#007BFF', fontWeight: 'bold' }}>
                                            {part}
                                          </span>
                                        );
                                      }
                                      return <span key={partIdx}>{part}</span>;
                                    })}
                                  </p>
                                );
                              }).filter(Boolean);
                            }
                            // 否则作为单个段落显示，高亮数值
                            const parts = text.split(/(\d+[%\.]?\d*)/g);
                            return (
                              <p>
                                {parts.map((part, idx) => {
                                  if (/^\d+[%\.]?\d*$/.test(part)) {
                                    return (
                                      <span key={idx} style={{ color: '#007BFF', fontWeight: 'bold' }}>
                                        {part}
                                      </span>
                                    );
                                  }
                                  return <span key={idx}>{part}</span>;
                                })}
                              </p>
                            );
                          })()}
                        </div>
                        <div className="mt-2 text-xs text-muted-foreground">
                          数据来源: <span className="font-medium">{prd.background_structured.data_source}</span>
                        </div>
                      </div>
                    </>
                  ) : (
                    /* 向后兼容：显示原始背景文本 */
                    <div className="p-3 rounded-[8px] bg-muted/30 border border-border">
                      <div className="text-sm text-foreground leading-relaxed whitespace-pre-wrap">
                        {prd.background.split('\n').map((para, idx) => (
                          para.trim() && (
                            <p key={idx} className="mb-2">
                              {para.trim()}
                            </p>
                          )
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              </TabsContent>

              <TabsContent value="stories" className="mt-0">
                <div className="space-y-2">
                  <h4 className="text-base font-bold mb-2" style={{ color: '#0F1729' }}>用户故事</h4>
                  {/* 优先显示结构化用户故事 */}
                  {(prd.user_stories_structured && prd.user_stories_structured.length > 0
                    ? prd.user_stories_structured
                    : prd.user_stories.map((story, idx) => ({
                        id: idx,
                        story,
                        priority: "P2" as const,
                      }))
                  ).map((storyItem, index) => {
                    const story = typeof storyItem === 'string' ? storyItem : storyItem.story;
                    const priority = typeof storyItem === 'string' ? "P2" : storyItem.priority;
                    const relatedPainPoint = typeof storyItem === 'string' ? undefined : storyItem.related_pain_point_id;
                    
                    const priorityColors = {
                      P0: { badge: 'bg-red-500 text-white' },
                      P1: { badge: 'bg-orange-500 text-white' },
                      P2: { badge: 'bg-green-500 text-white' },
                    };
                    const colors = priorityColors[priority] || priorityColors.P2;
                    
                    return (
                    <div
                      key={index}
                      className={cn(
                          "p-3 rounded-[8px] border border-border bg-muted/30 opacity-0 animate-fade-in"
                      )}
                      style={{ animationDelay: `${index * 100}ms`, animationFillMode: "forwards" }}
                    >
                      <div className="flex items-start gap-2">
                          <span className="flex-shrink-0 w-5 h-5 rounded-full bg-muted text-foreground text-xs font-bold flex items-center justify-center">
                          {index + 1}
                        </span>
                          <div className="flex-1">
                            <div className="flex items-center gap-2 mb-1">
                              <span className={cn("px-2 py-0.5 rounded text-xs font-bold", colors.badge)}>
                                {priority}
                              </span>
                              {relatedPainPoint && (
                                <span className="text-xs text-muted-foreground">
                                  关联痛点: {relatedPainPoint}
                                  {/* 如果ID格式是pp-X，显示对应的痛点描述 */}
                                  {relatedPainPoint.startsWith('pp-') && analysisData?.analysis_summary && (() => {
                                    const painPointIndex = parseInt(relatedPainPoint.replace('pp-', '')) - 1;
                                    const relatedPainPointObj = analysisData.analysis_summary[painPointIndex];
                                    return relatedPainPointObj ? ` (${relatedPainPointObj.pain_point})` : '';
                                  })()}
                                </span>
                              )}
                            </div>
                            <div className="text-sm text-foreground">
                              {story.split('\n').map((para, idx) => (
                                para.trim() && (
                                  <p key={idx} className={idx > 0 ? "mt-2" : ""}>
                                    {para.trim()}
                                  </p>
                                )
                              ))}
                            </div>
                          </div>
                        </div>
                      </div>
                    );
                  })}
                </div>
              </TabsContent>

              <TabsContent value="requirements" className="mt-0">
                <div className="space-y-3">
                  <h4 className="text-base font-bold mb-2" style={{ color: '#0F1729' }}>
                    功能需求（层级视图）
                  </h4>
                  <p className="text-xs text-muted-foreground mb-4">
                    以痛点为组显示功能需求。可拖拽痛点调整顺序，使用勾选框筛选导出内容。
                  </p>
                  
                  {/* 🔴 层级视图：以痛点为组，支持拖拽排序和勾选联动 */}
                  {painPointsState.length > 0 ? (
                    <DndContext
                      sensors={sensors}
                      collisionDetection={closestCenter}
                      onDragEnd={handleDragEnd}
                    >
                      <SortableContext
                        items={painPointsState.map((pp) => pp.id)}
                        strategy={verticalListSortingStrategy}
                      >
                        <div className="space-y-3">
                          {painPointsState
                            .sort((a, b) => (a.display_order ?? 999) - (b.display_order ?? 999))
                            .map((painPoint) => (
                              <SortablePainPointGroup
                                key={painPoint.id}
                                painPoint={painPoint}
                                functionalRequirements={requirementsState}
                                index={painPointsState.indexOf(painPoint)}
                                onPainPointCheckChange={handlePainPointCheckChange}
                                onRequirementCheckChange={handleRequirementCheckChange}
                              />
                            ))}
                        </div>
                      </SortableContext>
                    </DndContext>
                  ) : (
                    <div className="text-sm text-muted-foreground text-center py-8">
                      暂无功能需求数据
                    </div>
                  )}
                </div>
              </TabsContent>

              <TabsContent value="criteria" className="mt-0">
                <div className="space-y-3">
                  <h4 className="text-base font-bold mb-2" style={{ color: '#0F1729' }}>验收标准</h4>
                  
                  {/* 显示总体验收标准 */}
                  {(prd.acceptance_criteria_structured && prd.acceptance_criteria_structured.length > 0
                    ? prd.acceptance_criteria_structured.filter(c => c.is_global)
                    : prd.acceptance_criteria.map((criterion) => ({
                        criterion,
                        priority: "P2" as const,
                        is_global: true,
                      }))
                  ).map((criterionItem, index) => {
                    const criterion = typeof criterionItem === 'string' 
                      ? criterionItem 
                      : criterionItem.criterion;
                    const priority = typeof criterionItem === 'string' 
                      ? "P2" 
                      : criterionItem.priority;
                    const isGlobal = typeof criterionItem === 'string' 
                      ? true 
                      : criterionItem.is_global;
                    
                    const priorityColors = {
                      P0: { badge: 'bg-red-500 text-white' },
                      P1: { badge: 'bg-orange-500 text-white' },
                      P2: { badge: 'bg-green-500 text-white' },
                    };
                    const colors = priorityColors[priority] || priorityColors.P2;
                    
                    return (
                    <div
                      key={index}
                      className={cn(
                          "p-2 rounded-[8px] border border-border bg-muted/30 opacity-0 animate-fade-in"
                      )}
                      style={{ animationDelay: `${index * 100}ms`, animationFillMode: "forwards" }}
                    >
                        <div className="flex items-start gap-2">
                          <CheckCircle2 className="w-4 h-4 text-muted-foreground flex-shrink-0 mt-0.5" />
                          <div className="flex-1">
                            <div className="flex items-center gap-2 mb-1">
                              <span className={cn("px-2 py-0.5 rounded text-xs font-bold", colors.badge)}>
                                {priority}
                              </span>
                              <span className="text-xs text-muted-foreground">
                                {isGlobal ? '总体验收标准' : '功能级验收标准'}
                              </span>
                            </div>
                            <div className="text-sm text-foreground">
                              {/* 去除HTML标签，高亮显示可测量指标（数字+单位） */}
                              {criterion.replace(/<[^>]*>/g, '').split(/(\d+[%\.]?\d*\s*(?:<|>|≤|≥|=)?\s*\d*[%\.]?\d*[a-zA-Z%]*)/g).map((part, idx) => {
                                // 匹配数字和比较符号
                                if (/^\d+[%\.]?\d*\s*(?:<|>|≤|≥|=)?\s*\d*[%\.]?\d*[a-zA-Z%]*$/.test(part.trim())) {
                                  return (
                                    <span key={idx} style={{ color: '#007BFF', fontWeight: 'bold' }}>
                                      {part}
                                    </span>
                                  );
                                }
                                return <span key={idx}>{part}</span>;
                              })}
                            </div>
                          </div>
                        </div>
                      </div>
                    );
                  })}
                  
                  {/* 显示功能级验收标准（从功能需求中汇总） */}
                  {prd.functional_requirements.length > 0 && (
                    <>
                      <div className="mt-4 pt-4 border-t border-border">
                        <h5 className="text-sm font-semibold text-foreground mb-2">功能级验收标准</h5>
                        {prd.functional_requirements.map((req) => {
                          if (!req.acceptance_criteria || req.acceptance_criteria.length === 0) {
                            return null;
                          }
                          return (
                            <div key={req.id} className="mb-3 p-2 rounded-[8px] border border-border bg-muted/20">
                              <div className="flex items-center gap-2 mb-2">
                                <span className="text-xs font-mono text-primary font-medium">{req.id}</span>
                                <span className="text-xs font-semibold text-foreground">{req.name}</span>
                              </div>
                              <div className="space-y-1">
                                {req.acceptance_criteria.map((criteria, idx) => (
                                  <div key={idx} className="flex items-start gap-2 text-xs text-muted-foreground">
                                    <CheckCircle2 className="w-3 h-3 text-muted-foreground flex-shrink-0 mt-0.5" />
                                    <span>
                                      {/* 去除HTML标签，高亮显示关键指标数值 */}
                                      {criteria.replace(/<[^>]*>/g, '').split(/(\d+[%\.]?\d*\s*(?:<|>|≤|≥|=)?\s*\d*[%\.]?\d*[a-zA-Z%]*)/g).map((part, partIdx) => {
                                        if (/^\d+[%\.]?\d*\s*(?:<|>|≤|≥|=)?\s*\d*[%\.]?\d*[a-zA-Z%]*$/.test(part.trim())) {
                                          return (
                                            <span key={partIdx} style={{ color: '#007BFF', fontWeight: 'bold' }}>
                                              {part}
                                            </span>
                                          );
                                        }
                                        return <span key={partIdx}>{part}</span>;
                                      })}
                                    </span>
                    </div>
                  ))}
                              </div>
                            </div>
                          );
                        })}
                      </div>
                    </>
                  )}
                </div>
              </TabsContent>
            </Tabs>
          </div>
        )}
      </div>
    </aside>
  );
}
