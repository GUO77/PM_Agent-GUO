import { useState, useRef, useEffect } from "react";
import { Upload, Send, ChevronDown, File, X, Paperclip, User, Bot, ChevronUp, Settings } from "lucide-react";
import { Button } from "@/components/ui/button";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Textarea } from "@/components/ui/textarea";
import { cn } from "@/lib/utils";
import { StreamingContent } from "./StreamingContent";
import { PrdCard } from "./PrdCard";
import { ConfigCard } from "./ConfigCard";
import { Message } from "@/lib/conversationStorage";
import { AnalysisResult } from "@/data/mockData";

// 全局参数校准配置类型
export interface SystemContextConfig {
  userScale?: string; // 目标用户规模
  devResources?: string; // 开发资源情况
  strategicFocus?: string; // 当前战略重点
}

interface ChatAreaProps {
  projectName: string;
  onStartAnalysis: (model: string, mode: string, content: string, file?: File, priorityModel?: string, systemContext?: SystemContextConfig) => void;
  isAnalyzing: boolean;
  streamingThinking: string[];
  streamingSummary: string;
  isComplete: boolean;
  messages?: Message[]; // 历史消息
  currentMessage?: Message; // 当前正在处理的消息
  onPrdCardClick?: (analysisData: AnalysisResult) => void; // PRD卡片点击回调
}

const models = [
  { value: "deepseek/deepseek-v3.2-think", label: "DeepSeek V3.2 Thinking" },
  { value: "deepseek-v3.2-speciale", label: "DeepSeek V3.2 Special-E" },
  { value: "deepseek-v3.2", label: "DeepSeek V3.2" },
  { value: "deepseek-ocr", label: "DeepSeek OCR" },
  { value: "deepseek-v3.1", label: "DeepSeek V3.1" },
  { value: "deepseek-v3.1-think", label: "DeepSeek V3.1 Think" },
  { value: "deepseek-r1-0528", label: "DeepSeek R1-0528" },
];

const modes = [
  { value: "toc", label: "To C" },
  { value: "tob", label: "To B" },
];

const priorityModels = [
  { value: "ICE", label: "ICE" },
  { value: "RICE", label: "RICE" },
];

const fileTypes = [".json", ".xlsx", ".pdf", ".docx"];

// 全局参数校准选项
const userScaleOptions = [
  { value: "<1k", label: "<1k (种子期)" },
  { value: "1k-10k", label: "1k-10k (初期)" },
  { value: "10k-100k", label: "10k-100k (成长期)" },
  { value: "100k+", label: "100k+ (成熟期)" },
];

const devResourcesOptions = [
  { value: "个人/兼职", label: "个人/兼职" },
  { value: "小团队", label: "小团队 (2-5人)" },
  { value: "完备团队", label: "完备团队" },
];

const strategicFocusOptions = [
  { value: "快速验证", label: "快速验证(MVP)" },
  { value: "用户增长", label: "用户增长" },
  { value: "系统稳定", label: "系统稳定" },
  { value: "商业变现", label: "商业变现" },
];

export function ChatArea({
  projectName,
  onStartAnalysis,
  isAnalyzing,
  streamingThinking,
  streamingSummary,
  isComplete,
  messages = [],
  currentMessage,
  onPrdCardClick,
}: ChatAreaProps) {
  const [inputText, setInputText] = useState("");
  const [selectedFile, setSelectedFile] = useState<string | null>(null);
  const [selectedFileObj, setSelectedFileObj] = useState<File | null>(null);
  const [model, setModel] = useState("deepseek/deepseek-v3.2-think");
  const [mode, setMode] = useState("toc");
  const [priorityModel, setPriorityModel] = useState("ICE"); // 默认值为ICE
  const [isDragging, setIsDragging] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);
  
  // 全局参数校准状态
  const [showAdvancedConfig, setShowAdvancedConfig] = useState(false);
  const [userScale, setUserScale] = useState<string>("");
  const [devResources, setDevResources] = useState<string>("");
  const [strategicFocus, setStrategicFocus] = useState<string>("");

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = () => {
    setIsDragging(false);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    const files = e.dataTransfer.files;
    if (files.length > 0) {
      const file = files[0];
      // 检查文件类型
      const fileExtension = file.name.toLowerCase().substring(file.name.lastIndexOf('.'));
      const allowedTypes = ['.json', '.xlsx', '.xls', '.pdf', '.docx', '.doc'];
      if (!allowedTypes.includes(fileExtension)) {
        alert(`不支持的文件类型: ${fileExtension}\n支持的类型: ${allowedTypes.join(', ')}`);
        return;
      }
      setSelectedFile(file.name);
      setSelectedFileObj(file);
    }
  };

  const handleFileClick = () => {
    fileInputRef.current?.click();
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files.length > 0) {
      const file = e.target.files[0];
      // 检查文件类型
      const fileExtension = file.name.toLowerCase().substring(file.name.lastIndexOf('.'));
      const allowedTypes = ['.json', '.xlsx', '.xls', '.pdf', '.docx', '.doc'];
      if (!allowedTypes.includes(fileExtension)) {
        alert(`不支持的文件类型: ${fileExtension}\n支持的类型: ${allowedTypes.join(', ')}`);
        return;
      }
      setSelectedFile(file.name);
      setSelectedFileObj(file);
      // 不自动填充内容，让用户可以选择是否添加描述
    }
  };

  const clearFile = () => {
    setSelectedFile(null);
    setSelectedFileObj(null);
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  const handleSubmit = () => {
    if (!inputText.trim() && !selectedFileObj) return;
    
    // 构建systemContext（仅当至少有一个参数被选择时）
    const systemContext: SystemContextConfig | undefined = 
      (userScale || devResources || strategicFocus) 
        ? {
            userScale: userScale || undefined,
            devResources: devResources || undefined,
            strategicFocus: strategicFocus || undefined,
          }
        : undefined;
    
    // 保存当前输入内容（用于显示在聊天窗口）
    const contentToSend = inputText.trim();
    const fileToSend = selectedFileObj || undefined;
    
    // 清空输入框
    setInputText("");
    
    // 清空文件选择
    setSelectedFile(null);
    setSelectedFileObj(null);
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
    
    // 收起高级参数配置下拉框
    setShowAdvancedConfig(false);
    
    // 调用分析函数
    onStartAnalysis(model, mode, contentToSend, fileToSend, priorityModel, systemContext);
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  };

  return (
    <div className="flex-1 flex flex-col h-full bg-background min-w-0">
      {/* Header - 去掉横线 */}
      <header className="h-14 flex items-center px-4">
        <div className="flex items-center gap-2">
          <h1 className="text-sm font-medium text-foreground">{projectName}</h1>
        </div>
      </header>

      {/* Chat Content */}
      <div className="flex-1 overflow-y-auto p-6">
        <div className="max-w-3xl mx-auto space-y-6">
          {/* 历史消息 */}
          {messages.map((message) => {
            // 如果是助手消息且包含PRD数据，显示PRD卡片
            if (message.role === "assistant" && message.analysisData) {
              // 调试日志：检查analysisData是否有效
              const hasValidData = message.analysisData && 
                                   message.analysisData.generated_prd && 
                                   message.analysisData.analysis_summary;
              if (!hasValidData) {
                console.warn("⚠️ PRD卡片数据不完整:", {
                  messageId: message.id,
                  hasGeneratedPrd: !!message.analysisData?.generated_prd,
                  hasAnalysisSummary: !!message.analysisData?.analysis_summary,
                  analysisDataKeys: message.analysisData ? Object.keys(message.analysisData) : []
                });
              }
              
              return (
                <div key={message.id} className="flex gap-4 justify-start">
                  <div className="w-8 h-8 rounded-full bg-white border border-gray-100 flex items-center justify-center flex-shrink-0">
                    <Bot className="w-4 h-4 text-slate-600" />
                  </div>
                  <div className="flex-1 max-w-[80%]">
                    <PrdCard
                      analysisData={message.analysisData}
                      createdAt={message.timestamp}
                      onClick={() => onPrdCardClick?.(message.analysisData)}
                    />
                  </div>
                </div>
              );
            }

            // 普通消息
            return (
              <div
                key={message.id}
                className={cn(
                  "flex gap-3",
                  message.role === "user" ? "justify-end" : "justify-start"
                )}
              >
                {/* 用户消息：头像在右侧 */}
                {message.role === "user" && (
                  <>
                    <div
                      className={cn(
                        "flex-1 max-w-[80%] flex justify-end",
                        "order-1"
                      )}
                    >
                      <ConfigCard
                        content={message.content}
                        fileInfo={message.fileInfo}
                        config={message.config}
                      />
                    </div>
                    <div className="w-8 h-8 rounded-full bg-white border border-gray-100 flex items-center justify-center flex-shrink-0 order-2">
                      <User className="w-4 h-4 text-slate-600" />
                    </div>
                  </>
                )}

                {/* 助手消息：头像在左侧 */}
                {message.role === "assistant" && (
                  <>
                    <div className="w-8 h-8 rounded-full bg-white border border-gray-100 flex items-center justify-center flex-shrink-0">
                      <Bot className="w-4 h-4 text-slate-600" />
                    </div>
                    <div className="flex-1 max-w-[80%]">
                      <div className="rounded-lg p-3 bg-white border border-gray-100 shadow-sm">
                        <p className="text-sm whitespace-pre-wrap text-slate-900">
                          {message.content}
                        </p>
                        <p className="text-xs mt-2 text-slate-500">
                          {new Date(message.timestamp).toLocaleString("zh-CN", {
                            hour: "2-digit",
                            minute: "2-digit",
                          })}
                        </p>
                      </div>
                    </div>
                  </>
                )}
              </div>
            );
          })}

          {/* 当前正在处理的消息 */}
          {currentMessage && (
            <div className="flex gap-3 justify-start">
              <div className="w-8 h-8 rounded-full bg-white border border-gray-100 flex items-center justify-center flex-shrink-0">
                <Bot className="w-4 h-4 text-slate-600" />
              </div>
              <div className="flex-1 max-w-[80%]">
                <div className="rounded-lg p-3 bg-white border border-gray-100 shadow-sm">
                  <p className="text-sm whitespace-pre-wrap text-slate-900">
                    {currentMessage.content}
                  </p>
                </div>
              </div>
            </div>
          )}

          {/* Streaming Content Display (仅在分析中显示) */}
          {(isAnalyzing || streamingThinking.length > 0 || streamingSummary) && (
            <div className="flex gap-3 justify-start">
              <div className="w-8 h-8 rounded-full bg-white border border-gray-100 flex items-center justify-center flex-shrink-0">
                <Bot className="w-4 h-4 text-slate-600" />
              </div>
              <div className="flex-1 max-w-[80%]">
                <div className="rounded-lg p-3 bg-white border border-gray-100 shadow-sm">
                  <StreamingContent
                    thinkingSteps={streamingThinking}
                    summary={streamingSummary}
                    isAnalyzing={isAnalyzing}
                    isComplete={isComplete}
                  />
                </div>
              </div>
            </div>
          )}

          {/* 空状态 */}
          {messages.length === 0 && !currentMessage && !isAnalyzing && !streamingThinking.length && !streamingSummary && (
            <div className="h-full flex items-center justify-center">
              <div className="text-center text-muted-foreground">
                <p className="text-lg mb-2">👋 欢迎使用 PM Agent</p>
                <p className="text-sm">
                  输入产品反馈数据或上传文件，开始智能分析
                </p>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Input Area - 去掉横线，调整间距 */}
      <div className="p-5">
        <div className="max-w-3xl mx-auto">
          {/* Textarea with drag-drop - 圆角8px，间距20px */}
          <div
            onDragOver={handleDragOver}
            onDragLeave={handleDragLeave}
            onDrop={handleDrop}
            className={cn(
              "relative rounded-lg border transition-all duration-200",
              isDragging
                ? "border-[#007BFF] bg-[#007BFF]/5"
                : "border-border bg-card",
              "focus-within:ring-0 focus-within:ring-offset-0"
            )}
          >
            {/* File Upload Indicator - 128px*64px，显示在输入框内 */}
            {selectedFile && selectedFileObj && (
              <div className="px-5 pt-5 pb-3 border-b border-border flex items-center gap-3">
                <div className="w-32 h-16 flex flex-col items-center justify-center bg-muted rounded-md border border-border overflow-hidden flex-shrink-0 p-2">
                  <File className="w-4 h-4 text-primary mb-1" />
                  <p className="text-[10px] font-medium text-foreground truncate w-full text-center">
                    {selectedFile.length > 15 ? selectedFile.substring(0, 12) + '...' : selectedFile}
                  </p>
                  <p className="text-[9px] text-muted-foreground">
                    {(selectedFileObj.size / 1024).toFixed(1)} KB
                  </p>
                </div>
                <button
                  onClick={clearFile}
                  className="p-1.5 rounded-md hover:bg-muted transition-colors flex-shrink-0"
                >
                  <X className="w-4 h-4 text-muted-foreground" />
                </button>
              </div>
            )}

            <Textarea
              value={inputText}
              onChange={(e) => setInputText(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="请描述您的产品需求。建议在下方设置项目背景以获得更准确的优先级排序（可选）..."
              className={cn(
                "min-h-[100px] max-h-[300px] resize-none border-0 focus-visible:ring-0 focus-visible:ring-offset-0 bg-transparent rounded-lg",
                selectedFile && selectedFileObj ? "p-5 pr-12 pt-3" : "p-5 pr-12"
              )}
              disabled={isAnalyzing}
            />

            {/* Drag overlay */}
            {isDragging && (
              <div className="absolute inset-0 rounded-lg bg-[#007BFF]/10 flex items-center justify-center pointer-events-none">
                <div className="flex items-center gap-2 text-[#007BFF]">
                  <Upload className="w-5 h-5" />
                  <span className="text-sm font-medium">拖拽至此上传</span>
                </div>
              </div>
            )}
          </div>

          {/* 全局参数校准模块 - 可折叠 */}
          <div className="mt-3 border border-border rounded-lg bg-card">
            <button
              type="button"
              onClick={() => setShowAdvancedConfig(!showAdvancedConfig)}
              className="w-full flex items-center justify-between p-3 hover:bg-muted/50 transition-colors rounded-lg"
            >
              <div className="flex items-center gap-2 text-sm text-muted-foreground">
                <Settings className="w-4 h-4" />
                <span>高级参数配置 (可选)</span>
              </div>
              {showAdvancedConfig ? (
                <ChevronDown className="w-4 h-4 text-muted-foreground" />
              ) : (
                <ChevronUp className="w-4 h-4 text-muted-foreground" />
              )}
            </button>
            
            {showAdvancedConfig && (
              <div className="px-3 pb-3 space-y-3 border-t border-border pt-3">
                {/* 目标用户规模 */}
                <div className="space-y-1.5">
                  <label className="text-xs font-medium text-foreground">目标用户规模</label>
                  <Select value={userScale} onValueChange={setUserScale}>
                    <SelectTrigger className="w-full h-8 text-xs">
                      <SelectValue placeholder="选择用户规模（校准RICE Reach基数）" />
                    </SelectTrigger>
                    <SelectContent>
                      {userScaleOptions.map((option) => (
                        <SelectItem key={option.value} value={option.value}>
                          {option.label}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>

                {/* 开发资源情况 */}
                <div className="space-y-1.5">
                  <label className="text-xs font-medium text-foreground">开发资源情况</label>
                  <Select value={devResources} onValueChange={setDevResources}>
                    <SelectTrigger className="w-full h-8 text-xs">
                      <SelectValue placeholder="选择开发资源（校准ICE/RICE Ease/Effort）" />
                    </SelectTrigger>
                    <SelectContent>
                      {devResourcesOptions.map((option) => (
                        <SelectItem key={option.value} value={option.value}>
                          {option.label}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>

                {/* 当前战略重点 */}
                <div className="space-y-1.5">
                  <label className="text-xs font-medium text-foreground">当前战略重点</label>
                  <Select value={strategicFocus} onValueChange={setStrategicFocus}>
                    <SelectTrigger className="w-full h-8 text-xs">
                      <SelectValue placeholder="选择战略重点（微调Impact权重）" />
                    </SelectTrigger>
                    <SelectContent>
                      {strategicFocusOptions.map((option) => (
                        <SelectItem key={option.value} value={option.value}>
                          {option.label}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>
              </div>
            )}
          </div>

          {/* Controls */}
          <div className="flex items-center justify-between mt-3">
            <div className="flex items-center gap-3">
              {/* File Upload Button */}
              <input
                ref={fileInputRef}
                type="file"
                accept=".json,.xlsx,.xls,.pdf,.docx,.doc"
                onChange={handleFileChange}
                className="hidden"
              />
              <Button
                variant="ghost"
                size="sm"
                onClick={handleFileClick}
                className="gap-1.5 text-muted-foreground hover:text-white hover:bg-primary rounded-md"
              >
                <Paperclip className="w-4 h-4" />
                <span className="text-xs">上传文件</span>
              </Button>

              {/* Model Selector */}
              <Select value={model} onValueChange={setModel}>
                <SelectTrigger className="w-[180px] h-8 text-xs rounded-md">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {models.map((m) => (
                    <SelectItem key={m.value} value={m.value}>
                      {m.label}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>

              {/* Mode Selector */}
              <Select value={mode} onValueChange={setMode}>
                <SelectTrigger className="w-[100px] h-8 text-xs rounded-md">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {modes.map((m) => (
                    <SelectItem key={m.value} value={m.value}>
                      {m.label}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>

              {/* Priority Model Selector - 评估模型选择（默认ICE） */}
              <Select value={priorityModel} onValueChange={setPriorityModel}>
                <SelectTrigger className="w-[100px] h-8 text-xs rounded-md">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {priorityModels.map((pm) => (
                    <SelectItem key={pm.value} value={pm.value}>
                      {pm.label}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            {/* Submit Button - 圆形 */}
            <Button
              onClick={handleSubmit}
              disabled={(!inputText.trim() && !selectedFileObj) || isAnalyzing}
              size="sm"
              className="h-9 w-9 p-0 rounded-full bg-[#007BFF] hover:bg-[#0056b3] text-white"
            >
              {isAnalyzing ? (
                <span className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
              ) : (
                <Send className="w-4 h-4" />
              )}
            </Button>
          </div>
        </div>
      </div>
    </div>
  );
}
