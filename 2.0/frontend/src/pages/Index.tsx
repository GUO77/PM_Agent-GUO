import { useState, useCallback, useEffect } from "react";
import { MenuBar } from "@/components/dashboard/MenuBar";
import { ChatArea } from "@/components/dashboard/ChatArea";
import { PRDPanel } from "@/components/dashboard/PRDPanel";
import { ConversationList } from "@/components/dashboard/ConversationList";
import { AnalysisResult } from "@/data/mockData";
import { toast } from "@/hooks/use-toast";
import {
  uploadAndProcess,
  processFeedback,
  AnalysisResult as APIAnalysisResult,
  APIError,
} from "@/lib/api";
import {
  Conversation,
  Message,
  createConversation,
  saveConversation,
  addMessageToConversation,
  updateConversationAnalysis,
  getConversation,
  getAllConversations,
} from "@/lib/conversationStorage";

type AnalysisState = "idle" | "thinking" | "complete";

// 思考步骤定义（不带emoji，会在时间轴中显示）
const thinkingSteps = [
  { id: 1, text: "正在解析反馈数据" },
  { id: 2, text: "识别用户反馈中的痛点" },
  { id: 3, text: "计算优先级评分" },
  { id: 4, text: "分析痛点根因和场景" },
  { id: 5, text: "生成 PRD 文档" },
];

const Index = () => {
  const [analysisState, setAnalysisState] = useState<AnalysisState>("idle");
  const [analysisData, setAnalysisData] = useState<AnalysisResult | null>(null);
  const [showPRDPanel, setShowPRDPanel] = useState(true);
  const [streamingThinking, setStreamingThinking] = useState<string[]>([]);
  const [streamingSummary, setStreamingSummary] = useState("");
  const [projectName, setProjectName] = useState("产品反馈分析");
  const [currentConversation, setCurrentConversation] = useState<Conversation | null>(null);
  const [showHistory, setShowHistory] = useState(false);
  const [currentMessage, setCurrentMessage] = useState<Message | null>(null);
  const [currentPreviewPrd, setCurrentPreviewPrd] = useState<AnalysisResult | null>(null); // 当前预览的PRD

  // 初始化：优先加载最近一次会话，若不存在才创建新会话
  useEffect(() => {
    if (currentConversation) return;

    const all = getAllConversations();
    if (all.length > 0) {
      // 使用最近更新的一条会话（getAllConversations 已按 updatedAt 排序）
      const latest = all[0];
      setCurrentConversation(latest);

      const existingAnalysis = latest.currentAnalysisData || null;
      let analysisWithMeta: AnalysisResult | null = existingAnalysis;

      if (existingAnalysis) {
        // 确保元数据完整（大模型 / 模式 / 分析模型）
        analysisWithMeta = {
          ...existingAnalysis,
          model: existingAnalysis.model || latest.model,
          mode: existingAnalysis.mode || latest.mode,
          priorityModel: existingAnalysis.priorityModel || latest.priorityModel,
        };
      }

      setAnalysisData(analysisWithMeta);
      setCurrentPreviewPrd(analysisWithMeta);
      setProjectName(latest.title);
      setAnalysisState(analysisWithMeta ? "complete" : "idle");

      if (analysisWithMeta) {
        const summary = `生成的 PRD 包含 ${analysisWithMeta.generated_prd?.functional_requirements?.length || 0} 个核心需求，识别了 ${analysisWithMeta.analysis_summary?.length || 0} 个用户痛点。`;
        setStreamingSummary(summary);
      }
    } else {
      const newConv = createConversation();
      setCurrentConversation(newConv);
      saveConversation(newConv);
    }
  }, [currentConversation]);

  const handleNewChat = () => {
    const newConv = createConversation();
    setCurrentConversation(newConv);
    saveConversation(newConv);
    setAnalysisState("idle");
    setAnalysisData(null);
    setCurrentPreviewPrd(null); // 重置当前预览的PRD
    setStreamingThinking([]);
    setStreamingSummary("");
    setCurrentMessage(null);
    setProjectName("产品反馈分析");
    toast({
      title: "新会话",
      description: "已创建新的分析会话",
    });
  };

  const handleToggleHistory = () => {
    setShowHistory(!showHistory);
  };

  const handleSelectConversation = (conversation: Conversation) => {
    setCurrentConversation(conversation);
    let analysisData = conversation.currentAnalysisData || null;
    
    // 🔴 核心Bug修复：确保analysisData包含完整的元数据
    // 如果analysisData缺少元数据，从conversation中补充
    if (analysisData) {
      analysisData = {
        ...analysisData,
        model: analysisData.model || conversation.model, // 从conversation补充大模型信息
        mode: analysisData.mode || conversation.mode, // 从conversation补充模式信息
        priorityModel: analysisData.priorityModel || conversation.priorityModel, // 从conversation补充分析模型信息
      };
    }
    
    setAnalysisData(analysisData);
    setCurrentPreviewPrd(analysisData); // 加载会话时，将其PRD设为当前预览
    setProjectName(conversation.title);
    setAnalysisState(analysisData ? "complete" : "idle");
    setStreamingThinking([]);
    setStreamingSummary("");
    setCurrentMessage(null);
    
    // 如果有分析数据，显示摘要
    if (analysisData) {
      const summary = `生成的 PRD 包含 ${analysisData.generated_prd?.functional_requirements?.length || 0} 个核心需求，识别了 ${analysisData.analysis_summary?.length || 0} 个用户痛点。`;
      setStreamingSummary(summary);
    }
  };

  const handleToggleLayout = () => {
    setShowPRDPanel(!showPRDPanel);
  };

  const handleStartAnalysis = useCallback(
    async (model: string, mode: string, content: string, file?: File, priorityModel: string = "ICE", systemContext?: { userScale?: string; devResources?: string; strategicFocus?: string }) => {
      if (!currentConversation) return;

      setAnalysisState("thinking");
      setAnalysisData(null);
      setStreamingThinking([]);
      setStreamingSummary("");

      // 构建用户消息内容（纯文本，配置信息通过config字段传递）
      const messageContent = content || (file ? `上传文件: ${file.name}` : '');
      
      // 保存用户消息（包含配置信息）
      const userMessage: Omit<Message, 'id' | 'timestamp'> = {
        role: 'user',
        content: messageContent,
        fileInfo: file ? { name: file.name, size: file.size } : undefined,
        config: {
          model: model,
          mode: mode === "toc" ? "ToC" : "ToB",
          priorityModel: priorityModel,
          systemContext: systemContext,
        },
      };
      addMessageToConversation(currentConversation.id, userMessage);

      // 🔴 立即刷新当前会话，确保用户消息显示在聊天窗口中
      const updatedConv = getConversation(currentConversation.id);
      if (updatedConv) {
        setCurrentConversation(updatedConv);
      }

      // 创建当前处理中的消息
      const processingMessage: Message = {
        id: `msg_${Date.now()}`,
        role: 'assistant',
        content: '正在分析中...',
        timestamp: Date.now(),
      };
      setCurrentMessage(processingMessage);

      // 步骤1: 解析反馈数据
      setStreamingThinking([thinkingSteps[0].text]);

      try {
        let response;
        
        // 步骤2: 识别痛点（在API调用前显示）
        // 优化：移除不必要的延迟，提升响应速度
        // await new Promise(resolve => setTimeout(resolve, 300));
        setStreamingThinking((prev) => {
          if (prev.length === 1) {
            return [...prev, thinkingSteps[1].text];
          }
          return prev;
        });
        
        if (file) {
          // 如果有文件，使用文件上传API
          console.log("📤 使用文件上传API", { fileName: file.name, mode, model });
          response = await uploadAndProcess(file, {
            name: "Product Analysis",
            description: content || "AI-powered product analysis from user feedback",
            mode: mode === "toc" ? "ToC" : "ToB",
            priority_model: priorityModel, // 传递优先级评估模型（默认ICE）
            model: model, // 传递用户选择的DeepSeek模型
            api_key: import.meta.env.VITE_DEEPSEEK_API_KEY || "", // 确保传递API密钥
            system_context: systemContext, // 传递全局参数校准配置
          });
        } else if (content.trim()) {
          // 如果只有文本内容，需要转换为FeedbackItem格式
          console.log("📤 使用文本处理API", { content, mode, model });
          
          // 将文本内容转换为反馈数据格式
          const feedbackData = [
            {
              id: "F001",
              source: "用户输入",
              user_level: "用户",
              content: content.trim(),
            },
          ];

          response = await processFeedback({
            product_name: "Product Analysis",
            product_description: "AI-powered product analysis from user feedback",
            product_mode: mode === "toc" ? "ToC" : "ToB",
            feedback_data: feedbackData,
            priority_model: priorityModel, // 传递优先级评估模型（默认ICE）
            model: model, // 传递用户选择的DeepSeek模型
            system_context: systemContext, // 传递全局参数校准配置
          });
        } else {
          throw new Error("请提供文件或文本内容");
        }

        // 步骤3: 计算优先级评分（API响应后显示）
        // 优化：移除不必要的延迟
        // await new Promise(resolve => setTimeout(resolve, 300));
        setStreamingThinking((prev) => {
          if (prev.length === 2) {
            return [...prev, thinkingSteps[2].text];
          }
          return prev;
        });

        console.log("📥 收到API响应:", response);

        if (!response.success || !response.data) {
          throw new Error(response.message || "分析失败");
        }

        // 步骤4: 分析痛点根因（收到响应后立即显示）
        // 优化：移除不必要的延迟
        // await new Promise(resolve => setTimeout(resolve, 300));
        setStreamingThinking((prev) => {
          if (prev.length === 3) {
            return [...prev, thinkingSteps[3].text];
          }
          return prev;
        });

        // 转换API响应格式到前端格式，按优先级排序
        const sortedAnalysis = response.data.analysis_summary.sort((a: any, b: any) => {
          const priorityOrder = { P0: 0, P1: 1, P2: 2 };
          return (priorityOrder[a.priority as keyof typeof priorityOrder] ?? 2) - 
                 (priorityOrder[b.priority as keyof typeof priorityOrder] ?? 2);
        });

        const convertedData: AnalysisResult = {
          status: "success",
          analysis_summary: sortedAnalysis.map((pp: any, index) => {
            // 处理ICE评分
            let iceScore: any = pp.ice_score_structured;
            if (!iceScore && pp.ice_score) {
              // 兼容旧格式
              const isc = pp.ice_score;
              iceScore = {
                impact: Math.max(1, Math.min(10, Math.round(isc.impact || 5))),
                confidence: Math.max(1, Math.min(10, Math.round(isc.confidence || 5))),
                ease: Math.max(1, Math.min(10, Math.round(isc.ease || 5))),
              };
              // 计算总分
              iceScore.score = iceScore.impact * iceScore.confidence * iceScore.ease;
            } else if (iceScore) {
              // 确保所有值都在1-10范围内
              iceScore.impact = Math.max(1, Math.min(10, Math.round(iceScore.impact || 5)));
              iceScore.confidence = Math.max(1, Math.min(10, Math.round(iceScore.confidence || 5)));
              iceScore.ease = Math.max(1, Math.min(10, Math.round(iceScore.ease || 5)));
              // 计算总分
              if (!iceScore.score) {
                iceScore.score = iceScore.impact * iceScore.confidence * iceScore.ease;
              }
            }
            
            // 处理RICE评分
            let riceScore: any = pp.rice_score_structured;
            if (!riceScore && pp.rice_score) {
              // 兼容旧格式
              const rs = pp.rice_score;
              // 确保impact在1-3范围内（如果后端返回了错误的值，需要修正）
              let impact = rs.impact || 1;
              if (impact > 3) {
                // 如果impact超过3，可能是百分比值，需要转换
                // 假设95表示95%，转换为1-3范围：95% -> 3, 50% -> 1.5 -> 2
                impact = Math.max(1, Math.min(3, Math.round((impact / 100) * 3)));
              }
              riceScore = {
                reach: Math.round(rs.reach || 0),
                impact: Math.round(impact),
                confidence: Math.round(rs.confidence || 0),
                effort: Math.round(rs.effort || 1),
              };
              // 计算总分（仅用于前端显示）
              riceScore.score = (riceScore.reach * riceScore.impact * riceScore.confidence) / (riceScore.effort * 100);
            } else if (riceScore) {
              // 如果已有结构化数据，确保impact在范围内
              if (riceScore.impact > 3) {
                riceScore.impact = Math.max(1, Math.min(3, Math.round((riceScore.impact / 100) * 3)));
              }
              // 确保所有值都是整数
              riceScore.reach = Math.round(riceScore.reach || 0);
              riceScore.impact = Math.round(riceScore.impact || 1);
              riceScore.confidence = Math.round(riceScore.confidence || 0);
              riceScore.effort = Math.round(riceScore.effort || 1);
              // 计算总分（仅用于前端显示）
              if (!riceScore.score) {
                riceScore.score = (riceScore.reach * riceScore.impact * riceScore.confidence) / (riceScore.effort * 100);
              }
            }
            
            return {
              id: pp.id || `pp-${index + 1}`,
              pain_point: pp.pain_point || "未提供",
              root_cause: pp.root_cause || "未提供",
              scenario: pp.scenario || "未提供",
              priority: (pp.priority as "P0" | "P1" | "P2") || "P2",
              ice_score: iceScore,
              rice_score: riceScore,
              rice_score_versions: pp.rice_score_versions || [],
            };
          }),
          generated_prd: {
            title: response.data.generated_prd.title || "未命名PRD",
            background: response.data.generated_prd.background || "未提供背景",
            background_structured: response.data.generated_prd.background_structured,
            user_stories: response.data.generated_prd.user_stories || [],
            user_stories_structured: response.data.generated_prd.user_stories_structured,
            functional_requirements: (response.data.generated_prd.functional_requirements || []).map(
              (req: any) => ({
                id: req.id || `FR-${Date.now()}`,
                name: req.name || "未命名需求",
                description: req.description || "未提供描述",
                acceptance_criteria: Array.isArray(req.acceptance_criteria) 
                  ? req.acceptance_criteria 
                  : req.acceptance_criteria 
                    ? [req.acceptance_criteria] 
                    : [],
                priority: (req.priority as "P0" | "P1" | "P2") || "P2",
                type: req.type || "功能性",  // 新增type字段，默认为"功能性"
                related_user_story_id: req.related_user_story_id,
                related_pain_point_id: req.related_pain_point_id,
                dependencies: req.dependencies || [],
              })
            ),
            acceptance_criteria: response.data.generated_prd.acceptance_criteria || [],
            acceptance_criteria_structured: response.data.generated_prd.acceptance_criteria_structured,
            data_metrics: response.data.generated_prd.data_metrics,
          },
        };

        // 步骤5: 生成PRD文档（数据转换完成后显示）
        // 优化：移除不必要的延迟
        // await new Promise(resolve => setTimeout(resolve, 300));
        setStreamingThinking((prev) => {
          if (prev.length === 4) {
            return [...prev, thinkingSteps[4].text];
          }
          return prev;
        });

        // 生成摘要
        const summary = `生成的 PRD 包含 ${convertedData.generated_prd.functional_requirements.length} 个核心需求，识别了 ${convertedData.analysis_summary.length} 个用户痛点。

优先级分布：
• P0 (紧急): ${convertedData.analysis_summary.filter((p) => p.priority === "P0").length} 个
• P1 (高): ${convertedData.analysis_summary.filter((p) => p.priority === "P1").length} 个
• P2 (中): ${convertedData.analysis_summary.filter((p) => p.priority === "P2").length} 个

模式：${mode === "toc" ? "To C (用户痛点导向)" : "To B (业务指标导向)"}
模型：${model}`;

        setStreamingSummary(summary);
        setAnalysisState("complete");

        // 更新convertedData，确保包含元数据（包括高级配置）
        const convertedDataWithMeta = {
          ...convertedData,
          model: model,
          mode: mode === "toc" ? "ToC" : "ToB",
          priorityModel: priorityModel,
          systemContext: systemContext, // 保存高级配置，用于PrdCard显示
        };
        setAnalysisData(convertedDataWithMeta);
        setCurrentPreviewPrd(convertedDataWithMeta);
        
        // 更新会话的分析数据（先更新，确保数据完整）
        updateConversationAnalysis(currentConversation.id, convertedDataWithMeta);
        
        // 更新会话的元数据
        if (currentConversation) {
          currentConversation.model = model;
          currentConversation.mode = mode === "toc" ? "ToC" : "ToB";
          currentConversation.priorityModel = priorityModel;
          saveConversation(currentConversation);
        }
        
        // 保存助手回复消息，包含完整的元数据（必须在更新会话后保存，确保消息包含完整的analysisData）
        const assistantMessage: Omit<Message, 'id' | 'timestamp'> = {
          role: 'assistant',
          content: summary,
          analysisData: convertedDataWithMeta, // 使用包含元数据的完整数据
        };
        addMessageToConversation(currentConversation.id, assistantMessage);
        setCurrentMessage(null);

        // 🔴 关键修复：立即刷新当前会话，确保ChatArea能收到包含analysisData的新消息
        // 优化：移除setTimeout，直接刷新（localStorage是同步的）
        const updatedConv = getConversation(currentConversation.id);
        if (updatedConv) {
          console.log("🔄 刷新会话，消息数量:", updatedConv.messages.length);
          const lastMessage = updatedConv.messages[updatedConv.messages.length - 1];
          console.log("📋 最后一条消息:", {
            role: lastMessage?.role,
            hasAnalysisData: !!lastMessage?.analysisData,
            analysisDataKeys: lastMessage?.analysisData ? Object.keys(lastMessage.analysisData) : []
          });
          setCurrentConversation(updatedConv); // 这会触发重新渲染，ChatArea会收到包含analysisData的新消息
          setProjectName(updatedConv.title);
        }

        toast({
          title: "✅ 分析完成",
          description: `识别了 ${convertedData.analysis_summary.length} 个痛点，已生成 PRD`,
        });
      } catch (error) {
        console.error("❌ 分析错误:", error);
        setAnalysisState("idle");
        setStreamingThinking([]);
        setStreamingSummary("");
        setCurrentMessage(null);

        let errorMessage = "分析失败，请检查配置后重试";
        if (error instanceof APIError) {
          errorMessage = error.message;
          if (error.status === 0) {
            errorMessage = "无法连接到后端服务器，请确保后端正在运行";
          }
        } else if (error instanceof Error) {
          errorMessage = error.message;
        }

        // 保存错误消息
        if (currentConversation) {
          const errorMessageObj: Omit<Message, 'id' | 'timestamp'> = {
            role: 'assistant',
            content: `❌ 分析失败: ${errorMessage}`,
          };
          addMessageToConversation(currentConversation.id, errorMessageObj);
        }

        toast({
          title: "❌ 分析失败",
          description: errorMessage,
          variant: "destructive",
        });
      }
    },
    [currentConversation]
  );

  return (
    <div className="flex flex-row h-screen bg-background overflow-hidden">
      {/* Left Menu Bar (48px) */}
      <MenuBar
        onNewChat={handleNewChat}
        onToggleHistory={handleToggleHistory}
        onToggleLayout={handleToggleLayout}
      />

      {/* History Panel - 挤压式布局 */}
      <ConversationList
        isOpen={showHistory}
        onClose={() => setShowHistory(false)}
        onSelectConversation={handleSelectConversation}
        currentConversationId={currentConversation?.id}
      />

      {/* Center Chat Area - 使用flex-1自动填充剩余空间 */}
      <div className="flex-1 flex flex-col min-w-0">
        <ChatArea
        projectName={projectName}
        onStartAnalysis={handleStartAnalysis}
        isAnalyzing={analysisState === "thinking"}
        streamingThinking={streamingThinking}
        streamingSummary={streamingSummary}
        isComplete={analysisState === "complete"}
        messages={(() => {
          const msgs = currentConversation?.messages || [];
          // 调试日志：检查消息中的analysisData
          const assistantMessagesWithData = msgs.filter(m => m.role === "assistant" && m.analysisData);
          console.log("📋 ChatArea接收到的消息:", {
            totalMessages: msgs.length,
            assistantMessages: msgs.filter(m => m.role === "assistant").length,
            assistantMessagesWithAnalysisData: assistantMessagesWithData.length,
            lastMessageHasData: msgs[msgs.length - 1]?.analysisData ? "是" : "否"
          });
          return msgs;
        })()}
        currentMessage={currentMessage || undefined}
        onPrdCardClick={(data) => {
          setAnalysisData(data);
          setCurrentPreviewPrd(data); // 点击PRD卡片时，更新当前预览的PRD
          setShowPRDPanel(true);
        }}
        />
      </div>

      {/* Right PRD Panel */}
      <PRDPanel
        prd={currentPreviewPrd?.generated_prd || null}
        analysisData={currentPreviewPrd}
        isVisible={showPRDPanel}
        onClose={() => setShowPRDPanel(false)}
      />
    </div>
  );
};

export default Index;
