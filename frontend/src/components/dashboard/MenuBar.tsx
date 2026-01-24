import { Plus, History, LayoutGrid, User } from "lucide-react";
import { cn } from "@/lib/utils";
import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from "@/components/ui/tooltip";

interface MenuBarProps {
  onNewChat: () => void;
  onToggleHistory: () => void;
  onToggleLayout: () => void;
}

export function MenuBar({ onNewChat, onToggleHistory, onToggleLayout }: MenuBarProps) {
  return (
    <aside className="w-12 border-r border-border bg-sidebar flex flex-col h-screen sticky top-0">
      {/* Top Actions */}
      <div className="flex-1 flex flex-col items-center pt-3 gap-1">
        <Tooltip>
          <TooltipTrigger asChild>
            <button
              onClick={onNewChat}
              className={cn(
                "w-9 h-9 rounded-lg flex items-center justify-center",
                "text-muted-foreground hover:text-foreground hover:bg-muted",
                "transition-all duration-200"
              )}
            >
              <Plus className="w-5 h-5" />
            </button>
          </TooltipTrigger>
          <TooltipContent side="right">
            <p>新会话</p>
          </TooltipContent>
        </Tooltip>

        <Tooltip>
          <TooltipTrigger asChild>
            <button
              onClick={onToggleHistory}
              className={cn(
                "w-9 h-9 rounded-lg flex items-center justify-center",
                "text-muted-foreground hover:text-foreground hover:bg-muted",
                "transition-all duration-200"
              )}
            >
              <History className="w-5 h-5" />
            </button>
          </TooltipTrigger>
          <TooltipContent side="right">
            <p>历史会话</p>
          </TooltipContent>
        </Tooltip>

        <Tooltip>
          <TooltipTrigger asChild>
            <button
              onClick={onToggleLayout}
              className={cn(
                "w-9 h-9 rounded-lg flex items-center justify-center",
                "text-muted-foreground hover:text-foreground hover:bg-muted",
                "transition-all duration-200"
              )}
            >
              <LayoutGrid className="w-5 h-5" />
            </button>
          </TooltipTrigger>
          <TooltipContent side="right">
            <p>布局切换</p>
          </TooltipContent>
        </Tooltip>
      </div>

      {/* Bottom - Avatar */}
      <div className="pb-3 flex flex-col items-center">
        <Tooltip>
          <TooltipTrigger asChild>
            <button
              className={cn(
                "w-9 h-9 rounded-full flex items-center justify-center",
                "bg-primary/10 text-primary hover:bg-primary/20",
                "transition-all duration-200"
              )}
            >
              <User className="w-4 h-4" />
            </button>
          </TooltipTrigger>
          <TooltipContent side="right">
            <p>个人设置</p>
          </TooltipContent>
        </Tooltip>
      </div>
    </aside>
  );
}
