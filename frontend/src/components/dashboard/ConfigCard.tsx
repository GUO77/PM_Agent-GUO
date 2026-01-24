import { File, Settings, Cpu, Target, Users, Briefcase, TrendingUp } from "lucide-react";
import { cn } from "@/lib/utils";

interface ConfigCardProps {
  content: string;
  fileInfo?: {
    name: string;
    size: number;
  };
  config?: {
    model?: string;
    mode?: string;
    priorityModel?: string;
    systemContext?: {
      userScale?: string;
      devResources?: string;
      strategicFocus?: string;
    };
  };
}

export function ConfigCard({ content, fileInfo, config }: ConfigCardProps) {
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

  const hasSystemContext = config?.systemContext && (
    config.systemContext.userScale || 
    config.systemContext.devResources || 
    config.systemContext.strategicFocus
  );

  return (
    <div className="rounded-lg p-4 bg-white border border-gray-100 shadow-sm space-y-3">
      {/* 用户输入文本 */}
      {content && (
        <div>
          <p className="text-sm whitespace-pre-wrap text-slate-900">{content}</p>
        </div>
      )}

      {/* 上传文件 */}
      {fileInfo && (
        <div className="flex items-center gap-2 text-xs text-slate-600 p-2 bg-slate-50 rounded">
          <File className="w-3 h-3" />
          <span>{fileInfo.name}</span>
          <span className="opacity-70">
            ({(fileInfo.size / 1024).toFixed(1)} KB)
          </span>
        </div>
      )}

      {/* 模型配置 */}
      {(config?.model || config?.mode || config?.priorityModel || hasSystemContext) && (
        <div className="pt-2 border-t border-gray-100 space-y-2">
          <div className="flex items-center gap-1.5 text-xs font-semibold text-slate-700">
            <Settings className="w-3.5 h-3.5" />
            <span>配置信息</span>
          </div>
          
          <div className="flex flex-wrap gap-2">
            {/* LLM模型 */}
            {config?.model && (
              <div className="flex items-center gap-1.5 px-2 py-1 rounded bg-slate-200 text-slate-700">
                <Cpu className="w-3 h-3" />
                <span className="text-xs font-medium">{config.model}</span>
              </div>
            )}

            {/* 模式 */}
            {config?.mode && (
              <div className="flex items-center gap-1.5 px-2 py-1 rounded bg-blue-100 text-blue-700">
                <Target className="w-3 h-3" />
                <span className="text-xs font-medium">{config.mode}</span>
              </div>
            )}

            {/* 分析模型 */}
            {config?.priorityModel && (
              <div className="flex items-center gap-1.5 px-2 py-1 rounded bg-green-100 text-green-700">
                <TrendingUp className="w-3 h-3" />
                <span className="text-xs font-medium">{config.priorityModel}</span>
              </div>
            )}
          </div>

          {/* 高级配置 */}
          {hasSystemContext && (
            <div className="mt-2 pt-2 border-t border-gray-100 space-y-1.5">
              <div className="text-xs font-semibold text-slate-600">高级配置</div>
              <div className="space-y-1">
                {config.systemContext?.userScale && (
                  <div className="flex items-center gap-2 text-xs text-slate-600">
                    <Users className="w-3 h-3" />
                    <span>用户规模: {userScaleLabels[config.systemContext.userScale] || config.systemContext.userScale}</span>
                  </div>
                )}
                {config.systemContext?.devResources && (
                  <div className="flex items-center gap-2 text-xs text-slate-600">
                    <Briefcase className="w-3 h-3" />
                    <span>开发资源: {devResourcesLabels[config.systemContext.devResources] || config.systemContext.devResources}</span>
                  </div>
                )}
                {config.systemContext?.strategicFocus && (
                  <div className="flex items-center gap-2 text-xs text-slate-600">
                    <TrendingUp className="w-3 h-3" />
                    <span>战略重点: {strategicFocusLabels[config.systemContext.strategicFocus] || config.systemContext.strategicFocus}</span>
                  </div>
                )}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
