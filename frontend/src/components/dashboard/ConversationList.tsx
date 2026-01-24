import { useState, useEffect } from "react";
import { MessageSquare, Trash2, X, Search } from "lucide-react";
import { cn } from "@/lib/utils";
import { Conversation, getAllConversations, deleteConversation } from "@/lib/conversationStorage";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";

interface ConversationListProps {
  isOpen: boolean;
  onClose: () => void;
  onSelectConversation: (conversation: Conversation) => void;
  currentConversationId?: string;
}

export function ConversationList({
  isOpen,
  onClose,
  onSelectConversation,
  currentConversationId,
}: ConversationListProps) {
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [searchQuery, setSearchQuery] = useState("");

  useEffect(() => {
    if (isOpen) {
      loadConversations();
    }
  }, [isOpen]);

  const loadConversations = () => {
    const all = getAllConversations();
    setConversations(all);
  };

  const handleDelete = (e: React.MouseEvent, id: string) => {
    e.stopPropagation();
    if (confirm("确定要删除这个会话吗？")) {
      deleteConversation(id);
      loadConversations();
    }
  };

  const filteredConversations = conversations.filter((conv) =>
    conv.title.toLowerCase().includes(searchQuery.toLowerCase())
  );

  // 从会话数据中提取统计信息
  const getConversationStats = (conv: Conversation) => {
    const analysisData = conv.currentAnalysisData;
    const painPointsCount = analysisData?.analysis_summary?.length || 0;
    const requirementsCount = analysisData?.generated_prd?.functional_requirements?.length || 0;
    const productName = analysisData?.generated_prd?.title || conv.title || "未命名产品";
    return { painPointsCount, requirementsCount, productName };
  };

  // 不再使用fixed覆盖式布局，而是由父组件控制宽度
  return (
    <div className={cn(
      "bg-sidebar border-r border-border flex flex-col h-screen transition-all duration-300 ease-in-out overflow-hidden",
      isOpen ? "w-[200px]" : "w-0"
    )}>
      {isOpen && (
        <>
          {/* 头部 */}
          <div className="p-3 border-b border-border flex items-center justify-between flex-shrink-0">
            <h2 className="text-sm font-semibold whitespace-nowrap">历史会话</h2>
            <Button
              variant="ghost"
              size="sm"
              onClick={onClose}
              className="h-7 w-7 p-0 flex-shrink-0"
            >
              <X className="w-3.5 h-3.5" />
            </Button>
          </div>

          {/* 搜索框 */}
          <div className="p-2 border-b border-border flex-shrink-0">
            <div className="relative">
              <Search className="absolute left-2 top-1/2 -translate-y-1/2 w-3.5 h-3.5 text-muted-foreground" />
              <Input
                placeholder="搜索..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="pl-8 h-8 text-xs"
              />
            </div>
          </div>

          {/* 会话列表 */}
          <div className="flex-1 overflow-y-auto">
          {filteredConversations.length === 0 ? (
            <div className="p-6 text-center text-muted-foreground">
              <MessageSquare className="w-8 h-8 mx-auto mb-2 opacity-50" />
              <p className="text-xs">
                {searchQuery ? "没有找到匹配的会话" : "还没有会话记录"}
              </p>
            </div>
          ) : (
            <div className="p-2">
              {filteredConversations.map((conv) => {
                const stats = getConversationStats(conv);
                return (
                  <div
                    key={conv.id}
                    onClick={() => {
                      onSelectConversation(conv);
                      onClose();
                    }}
                    className={cn(
                      "p-2.5 rounded-lg cursor-pointer transition-colors mb-1.5 group",
                      "hover:bg-muted border border-transparent",
                      currentConversationId === conv.id && "bg-muted border-primary/20"
                    )}
                  >
                    <div className="flex items-start justify-between gap-1.5">
                      <div className="flex-1 min-w-0 space-y-1.5">
                        {/* 产品名称 */}
                        <h3 className="text-xs font-semibold truncate text-foreground">
                          {stats.productName}
                        </h3>
                        
                        {/* 最后对话时间 */}
                        <div className="text-[10px] text-muted-foreground">
                          {new Date(conv.updatedAt).toLocaleString('zh-CN', {
                            month: 'short',
                            day: 'numeric',
                            hour: '2-digit',
                            minute: '2-digit',
                          })}
                        </div>
                        
                        {/* 统计信息 */}
                        <div className="flex items-center gap-2 text-[10px] text-muted-foreground">
                          <span>{stats.painPointsCount} 痛点</span>
                          <span>·</span>
                          <span>{stats.requirementsCount} 需求</span>
                        </div>
                      </div>
                      <Button
                        variant="ghost"
                        size="sm"
                        onClick={(e) => handleDelete(e, conv.id)}
                        className="h-6 w-6 p-0 opacity-0 group-hover:opacity-100 transition-opacity flex-shrink-0"
                      >
                        <Trash2 className="w-3 h-3 text-muted-foreground" />
                      </Button>
                    </div>
                  </div>
                );
              })}
            </div>
          )}
          </div>
        </>
      )}
    </div>
  );
}
